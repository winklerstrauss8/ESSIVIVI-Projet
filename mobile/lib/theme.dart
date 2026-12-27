import 'package:material_ui/material_ui.dart';
import 'package:google_fonts/google_fonts.dart';

// Couleurs de l'identité, identiques au web
const vert = Color(0xFF0F4C3A);
const menthe = Color(0xFF2F9E74);
const ambre = Color(0xFFE8A317);
const fond = Color(0xFFF3F6F5);

// Thème commun à tous les écrans
ThemeData themeEssivivi() {
  final base = ThemeData(
    colorScheme: ColorScheme.fromSeed(seedColor: vert, primary: vert),
    scaffoldBackgroundColor: fond,
  );
  return base.copyWith(
    textTheme: GoogleFonts.figtreeTextTheme(base.textTheme),
    appBarTheme: AppBarTheme(
      backgroundColor: vert,
      foregroundColor: Colors.white,
      titleTextStyle: GoogleFonts.bricolageGrotesque(fontSize: 22, fontWeight: FontWeight.w700),
    ),
    // Cartes blanches à bords arrondis
    cardTheme: const CardThemeData(color: Colors.white, elevation: 1),
  );
}