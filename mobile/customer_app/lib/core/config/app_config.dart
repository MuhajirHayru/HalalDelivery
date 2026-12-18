/// Central application configuration.
///
/// The API base URL is read from the app's `.env` file and injected at
/// build/run time with `--dart-define-from-file`:
///
///     flutter run --dart-define-from-file=.env
///     flutter build apk --debug --dart-define-from-file=.env
///
/// To point the app at another backend (for example after your PC's LAN IP
/// changes) edit `API_BASE_URL` in `.env` and rebuild. A single run can also
/// override it with `--dart-define=API_BASE_URL=...`.
/// Never hardcode a backend URL here.
class AppConfig {
  AppConfig._();

  /// True when `API_BASE_URL` was provided by the build (`.env` file).
  static const bool isConfigured = bool.hasEnvironment('API_BASE_URL');

  /// Base URL of the backend, e.g. `http://192.168.1.10:8000` (no trailing slash).
  ///
  /// It always comes from `API_BASE_URL`; no address is hardcoded. A build made
  /// without `.env` gets a non-routable placeholder, so every request fails with
  /// a clear message (see [ApiClient]) instead of silently using a stale address.
  static String get apiBaseUrl {
    const defined = String.fromEnvironment('API_BASE_URL');
    if (defined.isNotEmpty) return defined.replaceAll(RegExp(r'/+$'), '');
    return 'http://api-base-url-not-configured.invalid';
  }

  /// True when the backend runs on this device or on the local network.
  static bool get isLocal {
    final host = apiBaseUrl
        .replaceFirst(RegExp(r'^[a-z]+://'), '')
        .split('/')
        .first
        .split(':')
        .first;
    if (host == 'localhost' || host == '127.0.0.1' || host == '10.0.2.2') {
      return true;
    }
    final octets = host.split('.').map(int.tryParse).toList();
    if (octets.length != 4 || octets.any((o) => o == null || o < 0 || o > 255)) {
      return false;
    }
    // Private IPv4 ranges: 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.
    return octets[0] == 10 ||
        (octets[0] == 172 && octets[1]! >= 16 && octets[1]! <= 31) ||
        (octets[0] == 192 && octets[1] == 168);
  }

  /// Builds a full `/api/v1` REST URL for a path like `/restaurants/`.
  static String apiUrl(String path) {
    final normalized = path.startsWith('/') ? path : '/$path';
    return '$apiBaseUrl/api/v1$normalized';
  }

  static String get mapTileUrl => apiUrl('/locations/tiles/{z}/{x}/{y}.png');

  /// WebSocket URL for the authenticated notification channel.
  static String notificationSocketUrl({required String accessToken}) {
    final host = apiBaseUrl.replaceFirst('http://', '').replaceFirst('https://', '');
    final scheme = apiBaseUrl.startsWith('https://') ? 'wss' : 'ws';
    return '$scheme://$host/ws/notifications/?token=$accessToken';
  }

  /// Resolves a relative media URL (e.g. `/media/foo.jpg`) against the API host.
  static String resolveMedia(String? path) {
    if (path == null || path.isEmpty) return '';
    if (path.startsWith('http://') || path.startsWith('https://')) return path;
    return '$apiBaseUrl$path';
  }
}
