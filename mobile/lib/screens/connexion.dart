import 'package:material_ui/material_ui.dart';
import '../api.dart';
import '../theme.dart';
import 'espace_agent.dart';

// Connexion de l'agent en deux étapes
class Connexion extends StatefulWidget {
  const Connexion({super.key});
  @override
  State<Connexion> createState() => _ConnexionState();
}

class _ConnexionState extends State<Connexion> {
  final email = TextEditingController();
  final motDePasse = TextEditingController();
  final code = TextEditingController();
  bool codeDemande = false;
  bool attente = false;
  String message = '';

  // Demande le code, puis le vérifie
  Future<void> valider() async {
    setState(() {
      attente = true;
      message = '';
    });
    try {
      if (!codeDemande) {
        await demanderCode(email.text.trim(), motDePasse.text);
        codeDemande = true;
        message = 'Code envoyé par e-mail.';
      } else {
        await verifierCode(email.text.trim(), code.text.trim());
        if (!mounted) return;
        Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const EspaceAgent()));
        return;
      }
    } on ErreurApi catch (e) {
      message = e.message;
    } catch (_) {
      message = 'Serveur injoignable.';
    }
    if (mounted) setState(() => attente = false);
  }

  @override
  void dispose() {
    email.dispose();
    motDePasse.dispose();
    code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Connexion agent')),
        body: ListView(padding: const EdgeInsets.all(24), children: [
          const CircleAvatar(radius: 40, backgroundColor: vert, child: Icon(Icons.local_drink, size: 40, color: Colors.white)),
          const SizedBox(height: 24),
          if (!codeDemande) ...[
            TextField(controller: email, keyboardType: TextInputType.emailAddress, decoration: const InputDecoration(labelText: 'E-mail')),
            TextField(controller: motDePasse, obscureText: true, decoration: const InputDecoration(labelText: 'Mot de passe')),
          ] else
            TextField(controller: code, keyboardType: TextInputType.number, maxLength: 6, decoration: const InputDecoration(labelText: 'Code à 6 chiffres')),
          const SizedBox(height: 20),
          FilledButton.icon(
            onPressed: attente ? null : valider,
            icon: Icon(codeDemande ? Icons.check : Icons.login),
            label: Text(codeDemande ? 'Valider le code' : 'Se connecter'),
          ),
          Padding(padding: const EdgeInsets.all(16), child: Text(message, textAlign: TextAlign.center)),
        ]),
      );
}