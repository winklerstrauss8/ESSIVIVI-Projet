import 'package:material_ui/material_ui.dart';
import 'position.dart';
import 'stock_agent.dart';

// Espace de l'agent avec navigation en bas
class EspaceAgent extends StatefulWidget {
  const EspaceAgent({super.key});
  @override
  State<EspaceAgent> createState() => _EspaceAgentState();
}

class _EspaceAgentState extends State<EspaceAgent> {
  int onglet = 0;

  @override
  Widget build(BuildContext context) => Scaffold(
        // Garde le GPS actif en changeant d'onglet
        body: IndexedStack(index: onglet, children: const [StockAgent(), EcranPosition()]),
        bottomNavigationBar: NavigationBar(
          selectedIndex: onglet,
          onDestinationSelected: (i) => setState(() => onglet = i),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.inventory_2), label: 'Stock'),
            NavigationDestination(icon: Icon(Icons.my_location), label: 'Position'),
          ],
        ),
      );
}