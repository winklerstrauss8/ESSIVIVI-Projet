import 'package:material_ui/material_ui.dart';
import 'screens/accueil.dart';
import 'theme.dart';

// Démarrage de l'application
void main() {
  // Initialise Flutter avant de charger les polices
  WidgetsFlutterBinding.ensureInitialized();
  runApp(MaterialApp(
    title: 'ESSIVIVI',
    debugShowCheckedModeBanner: false,
    theme: themeEssivivi(),
    home: const Accueil(),
  ));
}