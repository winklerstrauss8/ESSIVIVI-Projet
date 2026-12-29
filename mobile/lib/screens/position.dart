import 'dart:async';
import 'package:geolocator/geolocator.dart';
import 'package:material_ui/material_ui.dart';
import '../api.dart';
import '../theme.dart';

// Écran de partage de la position
class EcranPosition extends StatefulWidget {
  const EcranPosition({super.key});
  @override
  State<EcranPosition> createState() => _EcranPositionState();
}

class _EcranPositionState extends State<EcranPosition> {
  // Écoute du GPS, nulle quand le partage est arrêté
  StreamSubscription<Position>? ecoute;
  // TODO : la commande viendra du module des commandes
  final commande = TextEditingController();
  String etat = 'Partage arrêté';

  // Affiche un message d'état
  void noter(String texte) {
    if (mounted) setState(() => etat = texte);
  }

  // Démarre ou arrête le partage
  Future<void> basculer() async {
    if (ecoute != null) {
      await ecoute!.cancel();
      ecoute = null;
      return noter('Partage arrêté');
    }
    if (!await Geolocator.isLocationServiceEnabled()) return noter('Activez la localisation du téléphone.');
    var droit = await Geolocator.checkPermission();
    if (droit == LocationPermission.denied) droit = await Geolocator.requestPermission();
    if (droit == LocationPermission.denied || droit == LocationPermission.deniedForever) {
      return noter('Autorisation de localisation refusée.');
    }
    // Une position environ toutes les 10 secondes
    ecoute = Geolocator.getPositionStream(
      locationSettings: AndroidSettings(accuracy: LocationAccuracy.high, intervalDuration: const Duration(seconds: 10)),
    ).listen(envoyer, onError: (_) => noter('Position indisponible.'));
    noter('Recherche de la position...');
  }

  // Envoie chaque position au serveur
  Future<void> envoyer(Position p) async {
    try {
      await envoyerPosition(p.latitude, p.longitude);
      final h = DateTime.now();
      if (ecoute != null) noter('Position envoyée à ${h.hour}:${h.minute.toString().padLeft(2, '0')}');
    } on ErreurApi catch (e) {
      noter(e.message);
    } catch (_) {
      noter('Envoi impossible. Nouvel essai bientôt.');
    }
  }

  // Prévient le client de l'arrivée
  Future<void> arrivee() async {
    final id = commande.text.trim();
    if (id.isEmpty) return noter('Saisissez la commande.');
    try {
      await signalerArrivee(id);
      noter('Client prévenu de votre arrivée');
    } on ErreurApi catch (e) {
      noter(e.message);
    } catch (_) {
      noter('Serveur injoignable.');
    }
  }

  // Arrête le GPS en quittant
  @override
  void dispose() {
    ecoute?.cancel();
    commande.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Ma position')),
        body: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(20),
            child: Column(children: [
              Icon(ecoute == null ? Icons.location_off : Icons.my_location, size: 96, color: vert),
              Padding(padding: const EdgeInsets.all(20), child: Text(etat, textAlign: TextAlign.center)),
              FilledButton.icon(
                onPressed: basculer,
                icon: Icon(ecoute == null ? Icons.play_arrow : Icons.stop),
                label: Text(ecoute == null ? 'Partager ma position' : 'Arrêter le partage'),
              ),
              const SizedBox(height: 24),
              TextField(controller: commande, decoration: const InputDecoration(labelText: 'Commande (provisoire)')),
              const SizedBox(height: 12),
              // Signale l'arrivée à destination
              OutlinedButton.icon(onPressed: arrivee, icon: const Icon(Icons.flag), label: const Text('Je suis arrivé')),
            ]),
          ),
        ),
      );
}