import 'dart:convert';
import 'package:http/http.dart' as http;

// Adresse de l'API, modifiable au lancement
const adresse = String.fromEnvironment('API', defaultValue: 'http://127.0.0.1:8000');

// Lit le stock d'un agent
Future<List<dynamic>> stockAgent(int id) async {
  final reponse = await http
      .get(Uri.parse('$adresse/stocks/agents/$id'))
      .timeout(const Duration(seconds: 8));
  if (reponse.statusCode != 200) throw Exception('Erreur ${reponse.statusCode}');
  return jsonDecode(reponse.body) as List<dynamic>;
}


// Envoie la position de l'agent
Future<void> envoyerPosition(int id, double latitude, double longitude) async {
  final reponse = await http
      .put(Uri.parse('$adresse/gps/agents/$id/position'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'latitude': latitude, 'longitude': longitude}))
      .timeout(const Duration(seconds: 8));
  if (reponse.statusCode != 200) throw Exception('Erreur ${reponse.statusCode}');
}


// Signale l'arrivée ; faux si aucune livraison
Future<bool> signalerArrivee(int idCommande) async {
  final reponse = await http
      .post(Uri.parse('$adresse/gps/commandes/$idCommande/arrivee'))
      .timeout(const Duration(seconds: 8));
  return reponse.statusCode == 200;
}