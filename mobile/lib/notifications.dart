import 'package:flutter_local_notifications/flutter_local_notifications.dart';

final _plugin = FlutterLocalNotificationsPlugin();

// Prépare les notifications et demande l'autorisation
Future<void> preparerNotifications() async {
  await _plugin.initialize(
      settings: const InitializationSettings(android: AndroidInitializationSettings('@mipmap/ic_launcher')));
  await _plugin
      .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
      ?.requestNotificationsPermission();
}

// Affiche la notification d'arrivée
Future<void> notifierArrivee() => _plugin.show(
      id: 1,
      title: 'Votre livraison est arrivée',
      body: "L'agent vous attend au point de dépôt.",
      notificationDetails: const NotificationDetails(
        android: AndroidNotificationDetails('livraison', 'Livraisons', importance: Importance.high, priority: Priority.high),
      ),
    );