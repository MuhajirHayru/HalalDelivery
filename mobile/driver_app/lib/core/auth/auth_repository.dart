import '../errors/app_exceptions.dart';
import '../models/json_helpers.dart';
import '../models/user.dart';
import '../networking/api_client.dart';

/// Result of a successful login (token + profile claims returned by backend).
class LoginResult {
  const LoginResult({required this.user});

  final User user;
}

class AuthRepository {
  AuthRepository(this._api);

  final ApiClient _api;

  Future<LoginResult> login({required String email, required String password}) async {
    final response = await _api.post('/accounts/login/', body: {
      'email': email,
      'password': password,
    });
    final data = response.data as Map<String, dynamic>;
    final access = (data['access'] ?? data['tokens']?['access']) as String?;
    final refresh = (data['refresh'] ?? data['tokens']?['refresh']) as String?;
    if (access == null || refresh == null) {
      throw const AppException('Login response did not include tokens.');
    }
    await _api.setTokens(access: access, refresh: refresh);

    final user = User(
      id: toInt(data['id'] ?? 0),
      email: (data['email'] as String?) ?? email,
      fullName: data['full_name'] as String?,
      role: data['role'] as String?,
    );
    return LoginResult(user: user);
  }

  Future<User> register({
    required String email,
    required String password,
    required String fullName,
    String phone = '',
    String role = 'CUSTOMER',
  }) async {
    final response = await _api.post('/accounts/register/', body: {
      'email': email,
      'phone': phone,
      'full_name': fullName,
      'password': password,
      'password_confirm': password,
      'role': role,
    });
    return User.fromJson(response.data as Map<String, dynamic>);
  }

  /// Fetches the current profile from `/accounts/users/me/`.
  Future<User> me() async {
    final response = await _api.get('/accounts/users/me/');
    return User.fromJson(response.data as Map<String, dynamic>);
  }

  Future<User> updateProfile({String? fullName, String? phone}) async {
    final response = await _api.patch('/accounts/users/me/', body: {
      'full_name': ?fullName,
      'phone': ?phone,
    });
    return User.fromJson(response.data as Map<String, dynamic>);
  }

  Future<void> changePassword({required String oldPassword, required String newPassword}) async {
    await _api.post('/accounts/users/change-password/', body: {
      'old_password': oldPassword,
      'new_password': newPassword,
    });
  }

  /// Blacklists the refresh token and wipes local credentials.
  Future<void> logout() async {
    try {
      await _api.post('/accounts/logout/', body: {'refresh': _refreshToken});
    } catch (_) {
      // Best-effort — local session is cleared regardless.
    }
    await _api.clearSession();
  }

  String? get _refreshToken => _api.refreshToken;
}
