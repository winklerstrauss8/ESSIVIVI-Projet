import 'dart:convert';
import 'package:http/http.dart' as http;

// Adresse de l'API, modifiable au lancement
const adresse = String.fromEnvironment('API', defaultValue: 'http://127.0.0.1:8000');

// Session de l'agent, gardée tant que l'application est ouverte
String? jeton;
String? idAgent;

// Refus du serveur avec un message lisible
class ErreurApi implements Exception {
  ErreurApi(this.message);
  final String message;
  @override
  String toString() => message;
}

// Envoie une requête avec le jeton
Future<dynamic> _appel(String methode, String chemin, [Map<String, dynamic>? corps]) async {
  final requete = http.Request(methode, Uri.parse('$adresse/api/v1$chemin'));
  if (jeton != null) requete.headers['Authorization'] = 'Bearer $jeton';
  if (corps != null) {
    requete.headers['Content-Type'] = 'application/json';
    requete.body = jsonEncode(corps);
  }
  final reponse = await http.Response.fromStream(await requete.send().timeout(const Duration(seconds: 15)));
  final donnees = jsonDecode(utf8.decode(reponse.bodyBytes));
  if (reponse.statusCode >= 300) {
    final detail = donnees is Map ? donnees['detail'] : null;
    if (reponse.statusCode == 401 && jeton != null) throw ErreurApi('Session expirée, reconnectez-vous.');
    throw ErreurApi(detail is String ? detail : 'Erreur ${reponse.statusCode}');
  }
  return donnees;
}

// Étape 1 : le serveur envoie le code par e-mail
Future<void> demanderCode(String email, String motDePasse) async {
  await _appel('POST', '/auth/login', {'email': email, 'password': motDePasse});
}

// Étape 2 : le code donne le jeton
Future<void> verifierCode(String email, String code) async {
  final reponse = await _appel('POST', '/auth/verify-otp', {'email': email, 'code': code});
  jeton = reponse['access_token'];
  final profil = await _appel('GET', '/auth/me');
  if (profil['role'] != 'agent') {
    deconnecter();
    throw ErreurApi('Ce compte n\'est pas un compte agent.');
  }
  idAgent = profil['user_id'];
}

// Oublie la session
void deconnecter() {
  jeton = null;
  idAgent = null;
}

// Stock de l'agent, avec le nom des produits
Future<List<dynamic>> stockAgent() async {
  final stocks = await _appel('GET', '/stocks/agents/$idAgent') as List<dynamic>;
  final produits = await _appel('GET', '/produits/') as List<dynamic>;
  final noms = {for (final p in produits) p['id_produit']: p['libelle']};
  for (final s in stocks) {
    s['nom'] = noms[s['id_produit']] ?? 'Produit inconnu';
  }
  return stocks;
}

// Envoie la position de l'agent
Future<void> envoyerPosition(double latitude, double longitude) async {
  await _appel('PUT', '/gps/agents/$idAgent/position', {'latitude': latitude, 'longitude': longitude});
}

// Signale l'arrivée pour une commande
Future<void> signalerArrivee(String idCommande) async {
  await _appel('POST', '/gps/commandes/$idCommande/arrivee');
}