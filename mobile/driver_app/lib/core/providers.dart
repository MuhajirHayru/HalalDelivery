import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'auth/auth_controller.dart';
import 'auth/auth_repository.dart';
import 'config/app_config.dart';
import 'networking/api_client.dart';
import 'repositories/rider_repository.dart';
import 'storage/token_storage.dart';

/// Token storage. Override with [InMemoryTokenStorage] in tests.
final tokenStorageProvider = Provider<TokenStorage>((_) => SecureTokenStorage());

final dioProvider = Provider<Dio>(
  (_) => Dio(
    BaseOptions(
      baseUrl: AppConfig.apiUrl(''),
      connectTimeout: const Duration(seconds: 15),
      receiveTimeout: const Duration(seconds: 25),
      sendTimeout: const Duration(seconds: 15),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ),
  ),
);

final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient(
    dio: ref.watch(dioProvider),
    storage: ref.watch(tokenStorageProvider),
    onSessionExpired: () async {
      await ref.read(authControllerProvider.notifier).forceLogout();
    },
  );
});

final authRepositoryProvider = Provider<AuthRepository>((ref) => AuthRepository(ref.watch(apiClientProvider)));

final authControllerProvider = NotifierProvider<AuthController, AuthState>(
  () => AuthController(expectedRole: 'DELIVERY_RIDER'),
);

final riderRepositoryProvider = Provider<RiderRepository>((ref) => RiderRepository(ref.watch(apiClientProvider)));
