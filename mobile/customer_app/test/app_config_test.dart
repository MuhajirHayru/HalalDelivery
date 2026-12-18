import 'package:flutter_test/flutter_test.dart';

import 'package:halal_customer/core/config/app_config.dart';

void main() {
  group('AppConfig', () {
    test('never falls back to a hardcoded backend address', () {
      // `flutter test` runs without --dart-define-from-file, i.e. no .env file.
      expect(AppConfig.isConfigured, isFalse);
      expect(AppConfig.apiBaseUrl, endsWith('.invalid'));
      expect(AppConfig.isLocal, isFalse);
      expect(AppConfig.mapTileUrl, '${AppConfig.apiBaseUrl}/api/v1/locations/tiles/{z}/{x}/{y}.png');
    });
  });
}
