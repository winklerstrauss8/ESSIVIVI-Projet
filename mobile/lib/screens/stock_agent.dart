import 'package:material_ui/material_ui.dart';
import '../api.dart';
import '../theme.dart';

// Écran du stock de l'agent
class StockAgent extends StatefulWidget {
  const StockAgent({super.key});
  @override
  State<StockAgent> createState() => _StockAgentState();
}

class _StockAgentState extends State<StockAgent> {
  // Requête en cours
  Future<List<dynamic>> stocks = stockAgent();

  // Recharge la liste
  Future<void> actualiser() async {
    setState(() => stocks = stockAgent());
    await stocks.catchError((_) => <dynamic>[]);
  }

  // Ferme la session et revient à l'accueil
  void sortir() {
    deconnecter();
    Navigator.pop(context);
  }

  // Carte d'un produit avec sa jauge
  Widget produit(dynamic s) {
    final int total = s['quantite_totale'];
    final int libre = s['quantite_disponible'];
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            const Icon(Icons.local_drink, color: vert),
            const SizedBox(width: 8),
            Text(s['nom']),
          ]),
          Text('$libre', style: Theme.of(context).textTheme.displaySmall),
          Text('disponibles sur $total'),
          const SizedBox(height: 10),
          // Vert : disponible, ambre : réservé
          LinearProgressIndicator(
            value: total == 0 ? 0 : libre / total,
            minHeight: 10,
            color: menthe,
            backgroundColor: total == 0 ? Colors.black12 : ambre,
            borderRadius: BorderRadius.circular(8),
          ),
          const SizedBox(height: 6),
          Text('${s['quantite_reservee']} réservés'),
        ]),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Mon stock'), actions: [
          IconButton(onPressed: sortir, icon: const Icon(Icons.logout), tooltip: 'Déconnexion'),
        ]),
        // Tirer vers le bas pour actualiser
        body: RefreshIndicator(
          onRefresh: actualiser,
          child: FutureBuilder<List<dynamic>>(
            future: stocks,
            builder: (context, etat) {
              if (etat.connectionState != ConnectionState.done) {
                return const Center(child: CircularProgressIndicator());
              }
              final liste = etat.data ?? [];
              return ListView(padding: const EdgeInsets.all(16), children: [
                if (etat.hasError)
                  Text(etat.error is ErreurApi ? '${etat.error}' : 'Serveur injoignable. Tirez pour réessayer.')
                else if (liste.isEmpty)
                  const Text('Aucun produit dans votre stock.'),
                ...liste.map(produit),
              ]);
            },
          ),
        ),
      );
}