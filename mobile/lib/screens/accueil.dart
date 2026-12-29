import 'package:material_ui/material_ui.dart';
import '../api.dart';
import '../theme.dart';
import 'connexion.dart';
import 'espace_agent.dart';
import 'suivi_client.dart';

// Choix du profil
class Accueil extends StatelessWidget {
  const Accueil({super.key});

  // Grande carte cliquable avec icône
  Widget choix(BuildContext context, IconData icone, String titre, String texte, WidgetBuilder page) => Card(
        margin: const EdgeInsets.only(bottom: 16),
        child: ListTile(
          contentPadding: const EdgeInsets.all(18),
          leading: CircleAvatar(radius: 28, backgroundColor: vert, child: Icon(icone, color: Colors.white)),
          title: Text(titre, style: Theme.of(context).textTheme.titleLarge),
          subtitle: Text(texte),
          trailing: const Icon(Icons.chevron_right),
          // Ouvre l'écran choisi
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: page)),
        ),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('ESSIVIVI')),
        body: ListView(padding: const EdgeInsets.all(20), children: [
          // Connexion demandée si aucune session
          choix(context, Icons.local_shipping, 'Agent commercial', 'Mon stock et ma position',
              (_) => jeton == null ? const Connexion() : const EspaceAgent()),
          choix(context, Icons.storefront, 'Client', 'Suivre ma livraison', (_) => const SuiviClient()),
        ]),
      );
}