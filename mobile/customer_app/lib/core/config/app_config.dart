import 'package:flutter/foundation.dart';

/// Central application configuration.
///
/// The API base URL is injected at build/run time with `--dart-define`:
///
///     flutter run --dart-define=API_BASE_URL=https://api.halaldelivery.example
///
/// When no value is provided the platform default is used:
/// - Android emulator: `10.0.2.2` (maps to the host's localhost)
/// - Web/Chrome: `127.0.0.1` (IPv4 loopback; `10.0.2.2` does not resolve on web)
/// Never hardcode a production URL here.
class AppConfig {
  AppConfig._();

  static String get apiBaseUrl {
    const defined = String.fromEnvironment('API_BASE_URL');
    if (defined.isNotEmpty) return defined;
    if (kIsWeb) return 'http://127.0.0.1:8000';
    return 'http://10.242.182.92:8000';
  }

  /// True when running against a locally hosted backend.
  static bool get isLocal =>
      apiBaseUrl.contains('10.0.2.2') ||
      apiBaseUrl.contains('10.242.182.92') ||
      apiBaseUrl.contains('localhost') ||
      apiBaseUrl.contains('127.0.0.1');

  /// Builds a full `/api/v1` REST URL for a path like `/restaurants/`.
  static String apiUrl(String path) {
    final normalized = path.startsWith('/') ? path : '/$path';
    return '$apiBaseUrl/api/v1$normalized';
  }

  static String get mapTileUrl => apiUrl('/locations/tiles/{z}/{x}/{y}.png');

  /// WebSocket URL for the authenticated notification channel.
  static String notificationSocketUrl({required String accessToken}) {
    final host = apiBaseUrl.replaceFirst('http://', '').replaceFirst('https://', '');
    return 'ws://$host/ws/notifications/?token=$accessToken';
  }

  /// Resolves a relative media URL (e.g. `/media/foo.jpg`) against the API host.
  static String resolveMedia(String? path) {
    if (path == null || path.isEmpty) return '';
    if (path.startsWith('http://') || path.startsWith('https://')) return path;
    return '$apiBaseUrl$path';
  }
}
