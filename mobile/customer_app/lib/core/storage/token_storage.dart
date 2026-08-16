/// Secure token persistence.
///
/// `flutter_secure_storage` is used on real devices (Keychain / Keystore /
/// encrypted storage). Tests inject the in-memory implementation so repository
/// logic stays platform-independent.
library;

import 'package:flutter_secure_storage/flutter_secure_storage.dart';

abstract interface class TokenStorage {
  Future<void> save({required String accessToken, required String refreshToken});
  Future<(String, String)?> read();
  Future<void> clear();
}

class SecureTokenStorage implements TokenStorage {
  SecureTokenStorage();

  static const _accessKey = 'access_token';
  static const _refreshKey = 'refresh_token';

  @override
  Future<void> save({required String accessToken, required String refreshToken}) async {
    await _storage.write(key: _accessKey, value: accessToken);
    await _storage.write(key: _refreshKey, value: refreshToken);
  }

  @override
  Future<(String, String)?> read() async {
    final access = await _storage.read(key: _accessKey);
    final refresh = await _storage.read(key: _refreshKey);
    if (access == null || refresh == null) return null;
    return (access, refresh);
  }

  @override
  Future<void> clear() async {
    await _storage.delete(key: _accessKey);
    await _storage.delete(key: _refreshKey);
  }

  FlutterSecureStorage get _storage => const FlutterSecureStorage(
        aOptions: AndroidOptions(encryptedSharedPreferences: true),
      );
}

/// Non-persistent storage used by tests.
class InMemoryTokenStorage implements TokenStorage {
  (String, String)? _tokens;

  @override
  Future<void> save({required String accessToken, required String refreshToken}) async {
    _tokens = (accessToken, refreshToken);
  }

  @override
  Future<(String, String)?> read() async => _tokens;

  @override
  Future<void> clear() async => _tokens = null;
}
