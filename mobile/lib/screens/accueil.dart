import 'package:material_ui/material_ui.dart';
import '../theme.dart';
import 'espace_agent.dart';

// Choix du profil, en attendant la connexion
class Accueil extends StatelessWidget {
  const Accueil({super.key});

  // Grande carte cliquable avec icône
  Widget choix(BuildContext context, IconData icone, String titre, String texte, Widget? page) => Card(
        margin: const EdgeInsets.only(bottom: 16),
        child: ListTile(
          contentPadding: const EdgeInsets.all(18),
          leading: CircleAvatar(radius: 28, backgroundColor: vert, child: Icon(icone, color: Colors.white)),
          title: Text(titre, style: Theme.of(context).textTheme.titleLarge),
          subtitle: Text(texte),
          trailing: const Icon(Icons.chevron_right),
          // Écran absent : annonce qu'il arrive
          onTap: () => page == null
              ? ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Bientôt disponible')))
              : Navigator.push(context, MaterialPageRoute(builder: (_) => page)),
        ),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('ESSIVIVI')),
        body: ListView(padding: const EdgeInsets.all(20), children: [
          choix(context, Icons.local_shipping, 'Agent commercial', 'Mon stock et ma position', const EspaceAgent()),
          choix(context, Icons.storefront, 'Client', 'Suivre ma livraison', null),
        ]),
      );
}