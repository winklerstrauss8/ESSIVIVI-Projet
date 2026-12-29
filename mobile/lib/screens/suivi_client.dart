import 'dart:async';
import 'dart:convert';
import 'package:flutter_map/flutter_map.dart';
import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';
import 'package:material_ui/material_ui.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../api.dart';
import '../notifications.dart';
import '../theme.dart';

// Suivi de l'agent avec itinéraire, temps estimé et arrivée
class SuiviClient extends StatefulWidget {
  const SuiviClient({super.key});
  @override
  State<SuiviClient> createState() => _SuiviClientState();
}

class _SuiviClientState extends State<SuiviClient> {
  // TODO : agent, jeton et destination viendront de la commande
  final agent = TextEditingController(text: '1');
  final jeton = TextEditingController();
  final carte = MapController();
  WebSocketChannel? canal;
  StreamSubscription? ecoute;
  LatLng destination = const LatLng(6.1700, 1.2123);
  LatLng? lieu;
  List<LatLng> trajet = [];
  int? minutes;
  double? km;
  DateTime? dernierCalcul;
  bool arrive = false;
  String etat = 'Jeton requis. Appui long : destination';

  // Demande l'autorisation de notifier à l'ouverture
  @override
  void initState() {
    super.initState();
    preparerNotifications();
  }

  // Affiche un message d'état
  void noter(String texte) {
    if (mounted) setState(() => etat = texte);
  }

  // Demande l'itinéraire routier à OSRM
  Future<void> calculer({bool forcer = false}) async {
    final depart = lieu;
    final maintenant = DateTime.now();
    if (depart == null || arrive) return;
    // Pas plus d'un calcul toutes les 15 secondes
    if (!forcer && dernierCalcul != null && maintenant.difference(dernierCalcul!).inSeconds < 15) return;
    final premier = trajet.isEmpty;
    dernierCalcul = maintenant;
    // OSRM attend longitude puis latitude
    final url = Uri.parse('https://router.project-osrm.org/route/v1/driving/'
        '${depart.longitude},${depart.latitude};${destination.longitude},${destination.latitude}'
        '?overview=full&geometries=geojson');
    try {
      final reponse = await http.get(url, headers: {'User-Agent': 'essivivi-projet-etudiant'})
          .timeout(const Duration(seconds: 8));
      final route = jsonDecode(reponse.body)['routes'][0];
      final points = [
        for (final c in route['geometry']['coordinates'])
          LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble())
      ];
      if (!mounted || arrive) return;
      setState(() {
        trajet = points;
        minutes = ((route['duration'] as num) / 60).ceil();
        km = (route['distance'] as num) / 1000;
      });
      // Cadre tout le trajet la première fois
      if (premier) {
        carte.fitCamera(CameraFit.coordinates(coordinates: points, padding: const EdgeInsets.all(48)));
      }
    } catch (e) {
      debugPrint('Itinéraire indisponible : $e');
    }
  }

  // Ferme la connexion
  void couper() {
    ecoute?.cancel();
    canal?.sink.close();
  }

  // Termine le trajet et notifie le client
  void arriver() {
    if (!mounted) return;
    setState(() {
      arrive = true;
      etat = 'Votre agent est arrivé';
      trajet = [];
      minutes = null;
      km = null;
    });
    notifierArrivee();
  }

  // Traite un message du serveur
  void recevoir(dynamic message) {
    final p = jsonDecode(message as String);
    if (p['type'] == 'arrivee') return arriver();
    if (arrive || !mounted) return;
    setState(() {
      lieu = LatLng((p['latitude'] as num).toDouble(), (p['longitude'] as num).toDouble());
      etat = 'Votre agent est en route';
    });
    calculer();
  }

  // Ouvre le suivi en temps réel
  Future<void> suivre() async {
    couper();
    arrive = false;
    FocusScope.of(context).unfocus();
    final uri = Uri.parse('${adresse.replaceFirst('http', 'ws')}/api/v1/gps/agents/${agent.text.trim()}/suivi')
        .replace(queryParameters: {'jeton': jeton.text.trim()});
    final nouveau = WebSocketChannel.connect(uri);
    canal = nouveau;
    try {
      await nouveau.ready;
    } catch (_) {
      return noter('Suivi refusé ou serveur injoignable.');
    }
    noter('En attente de la position...');
    ecoute = nouveau.stream.listen(
      recevoir,
      onDone: () => noter(arrive ? 'Votre agent est arrivé' : 'Suivi terminé.'),
      onError: (_) => noter('Connexion perdue.'),
    );
  }

  @override
  void dispose() {
    couper();
    agent.dispose();
    jeton.dispose();
    super.dispose();
  }

  // Repère rond sur la carte
  Marker repere(LatLng point, IconData icone, Color couleur) => Marker(
        point: point,
        width: 44,
        height: 44,
        child: CircleAvatar(backgroundColor: couleur, child: Icon(icone, color: Colors.white)),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Ma livraison')),
        body: Column(children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(children: [
              SizedBox(width: 60, child: TextField(controller: agent, decoration: const InputDecoration(labelText: 'Agent'))),
              const SizedBox(width: 10),
              Expanded(child: TextField(controller: jeton, decoration: const InputDecoration(labelText: 'Jeton'))),
              IconButton.filled(onPressed: suivre, icon: const Icon(Icons.near_me)),
            ]),
          ),
          Expanded(
            child: Stack(children: [
              FlutterMap(
                mapController: carte,
                options: MapOptions(
                  initialCenter: const LatLng(6.1500, 1.2180),
                  initialZoom: 13,
                  // Choix de la destination
                  onLongPress: (_, point) {
                    setState(() => destination = point);
                    calculer(forcer: true);
                  },
                ),
                children: [
                  TileLayer(urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', userAgentPackageName: 'tg.essivivi.essivivi_mobile'),
                  // Ligne verte de l'itinéraire
                  if (trajet.isNotEmpty)
                    PolylineLayer(polylines: [Polyline(points: trajet, strokeWidth: 6, color: const Color(0xFF12A150))]),
                  MarkerLayer(markers: [
                    repere(destination, Icons.flag, const Color(0xFFB3372F)),
                    if (lieu != null) repere(lieu!, Icons.local_shipping, vert),
                  ]),
                  const SimpleAttributionWidget(source: Text('OpenStreetMap, OSRM')),
                ],
              ),
              // Bulle du temps d'arrivée
              Positioned(
                top: 12,
                left: 12,
                right: 12,
                child: Card(
                  child: ListTile(
                    leading: arrive
                        ? const Icon(Icons.check_circle, color: vert)
                        : minutes == null
                            ? const Icon(Icons.schedule, color: vert)
                            : Text('$minutes min', style: Theme.of(context).textTheme.titleLarge?.copyWith(color: vert)),
                    title: Text(etat),
                    subtitle: km == null ? null : Text('${km!.toStringAsFixed(1)} km restants'),
                  ),
                ),
              ),
            ]),
          ),
        ]),
      );
}