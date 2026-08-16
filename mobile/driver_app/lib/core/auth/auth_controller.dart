import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../errors/app_exceptions.dart';
import '../models/user.dart';
import '../providers.dart';

enum AuthStatus { unknown, authenticated, unauthenticated }

class AuthState {
  const AuthState({this.status = AuthStatus.unknown, this.user, this.error});

  final AuthStatus status;
  final User? user;
  final AppException? error;

  bool get isAuthenticated => status == AuthStatus.authenticated;
  bool get isLoading => status == AuthStatus.unknown;

  AuthState copyWith({AuthStatus? status, User? user, AppException? error, bool clearError = false}) {
    return AuthState(
      status: status ?? this.status,
      user: user ?? this.user,
      error: clearError ? null : (error ?? this.error),
    );
  }
}

/// Authenticates the current app user and enforces the app's expected role.
///
/// The customer app passes `expectedRole = CUSTOMER`; the driver app uses
/// `DELIVERY_RIDER`. The backend remains authoritative, but the app refuses to
/// open for the wrong role instead of silently exposing the wrong surface.
class AuthController extends Notifier<AuthState> {
  AuthController({this.expectedRole});

  final String? expectedRole;

  bool _bootstrapped = false;

  @override
  AuthState build() {
    if (!_bootstrapped) {
      _bootstrapped = true;
      Future.microtask(init);
    }
    return const AuthState();
  }

  Future<void> init() async {
    final api = ref.read(authRepositoryProvider);
    try {
      await ref.read(apiClientProvider).bootstrap();
      final user = await api.me();
      _accept(user);
    } on AppException {
      await ref.read(apiClientProvider).clearSession();
      state = const AuthState(status: AuthStatus.unauthenticated);
    } catch (_) {
      await ref.read(apiClientProvider).clearSession();
      state = const AuthState(status: AuthStatus.unauthenticated);
    }
  }

  Future<String?> login({required String email, required String password}) async {
    try {
      final result = await ref.read(authRepositoryProvider).login(email: email, password: password);
      _accept(result.user);
      return null;
    } on AppException catch (e) {
      state = state.copyWith(error: e);
      return e.message;
    }
  }

  Future<String?> register({
    required String email,
    required String password,
    required String fullName,
    String phone = '',
  }) async {
    try {
      await ref.read(authRepositoryProvider).register(
            email: email,
            password: password,
            fullName: fullName,
            phone: phone,
            role: expectedRole ?? 'CUSTOMER',
          );
      return null;
    } on AppException catch (e) {
      state = state.copyWith(error: e);
      return e.message;
    }
  }

  Future<String?> changePassword({required String currentPassword, required String newPassword}) async {
    try {
      await ref.read(authRepositoryProvider).changePassword(
            oldPassword: currentPassword,
            newPassword: newPassword,
          );
      return null;
    } on AppException catch (e) {
      state = state.copyWith(error: e);
      return e.message;
    }
  }

  Future<void> refreshProfile() async {
    try {
      final user = await ref.read(authRepositoryProvider).me();
      state = state.copyWith(user: user);
    } on AppException {
      // Keep last known profile.
    }
  }

  Future<void> logout() async {
    await ref.read(authRepositoryProvider).logout();
    state = const AuthState(status: AuthStatus.unauthenticated);
  }

  /// Invoked when the refresh token can no longer obtain a new access token.
  Future<void> forceLogout() async {
    await ref.read(apiClientProvider).clearSession();
    state = const AuthState(status: AuthStatus.unauthenticated);
  }

  void _accept(User user) {
    if (expectedRole != null && user.role != null && user.role != expectedRole) {
      final message = expectedRole == 'DELIVERY_RIDER'
          ? 'This account is not a delivery rider. Please use the HalalDelivery customer app.'
          : 'This account is not a customer account. Please use the appropriate app.';
      state = AuthState(status: AuthStatus.unauthenticated, error: AppException(message));
      return;
    }
    state = AuthState(status: AuthStatus.authenticated, user: user);
  }
}
