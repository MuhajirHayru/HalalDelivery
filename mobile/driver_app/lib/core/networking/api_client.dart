import 'package:dio/dio.dart';

import '../config/app_config.dart';
import '../errors/app_exceptions.dart';
import '../storage/token_storage.dart';

/// Typed response wrapper so callers can inspect list envelopes.
class ApiResponse {
  const ApiResponse({required this.data, this.count});

  final dynamic data;

  /// Pagination `count` when the payload is a `{results, count}` envelope.
  final int? count;
}

/// Thin wrapper around [Dio] that:
///  * injects the JWT access token,
///  * transparently refreshes it once on 401 and retries,
///  * normalises every failure into an [AppException].
class ApiClient {
  ApiClient({required this.dio, required this.storage, required this.onSessionExpired});

  final Dio dio;
  final TokenStorage storage;

  /// Called when the refresh token is no longer valid (forces logout).
  final Future<void> Function() onSessionExpired;

  bool _refreshing = false;
  String? _accessToken;
  String? _refreshToken;

  Future<void> bootstrap() async {
    final tokens = await storage.read();
    if (tokens != null) {
      _accessToken = tokens.$1;
      _refreshToken = tokens.$2;
      _attach(tokens.$1);
    }
  }

  String? get accessToken => _accessToken;

  String? get refreshToken => _refreshToken;

  Future<void> setTokens({required String access, required String refresh}) async {
    _accessToken = access;
    _refreshToken = refresh;
    _attach(access);
    await storage.save(accessToken: access, refreshToken: refresh);
  }

  void _attach(String token) {
    dio.options.headers['Authorization'] = 'Bearer $token';
  }

  Future<void> clearSession() async {
    _accessToken = null;
    _refreshToken = null;
    dio.options.headers.remove('Authorization');
    await storage.clear();
  }

  Future<ApiResponse> get(
    String path, {
    Map<String, dynamic>? query,
  }) async {
    final response = await _guard(() => dio.get<dynamic>(AppConfig.apiUrl(path), queryParameters: query));
    return _toApiResponse(response);
  }

  Future<ApiResponse> post(String path, {Object? body, bool isForm = false}) async {
    final response = await _guard(
      () => dio.post<dynamic>(AppConfig.apiUrl(path), data: body),
    );
    return _toApiResponse(response);
  }

  Future<ApiResponse> patch(String path, {Object? body}) async {
    final response = await _guard(
      () => dio.patch<dynamic>(AppConfig.apiUrl(path), data: body),
    );
    return _toApiResponse(response);
  }

  Future<ApiResponse> put(String path, {Object? body}) async {
    final response = await _guard(
      () => dio.put<dynamic>(AppConfig.apiUrl(path), data: body),
    );
    return _toApiResponse(response);
  }

  Future<ApiResponse> delete(String path, {Map<String, dynamic>? query}) async {
    final response = await _guard(
      () => dio.delete<dynamic>(AppConfig.apiUrl(path), queryParameters: query),
    );
    return _toApiResponse(response);
  }

  /// Multipart upload (e.g. delivery proof photo).
  Future<ApiResponse> postMultipart(String path, FormData form) async {
    final response = await _guard(() => dio.post<dynamic>(AppConfig.apiUrl(path), data: form));
    return _toApiResponse(response);
  }

  ApiResponse _toApiResponse(Response<dynamic> response) {
    final data = response.data;
    if (data is Map && data['results'] is List) {
      return ApiResponse(data: data['results'], count: data['count'] as int?);
    }
    return ApiResponse(data: data);
  }

  Future<Response<dynamic>> _guard(Future<Response<dynamic>> Function() request) async {
    try {
      return await request();
    } on DioException catch (e) {
      // Access token expired — try refreshing exactly once.
      if (e.response?.statusCode == 401 && !_refreshing) {
        final refreshed = await _tryRefresh();
        if (refreshed) {
          try {
            return await request();
          } on DioException catch (retry) {
            throw _map(retry);
          }
        }
        throw const UnauthorizedException();
      }
      throw _map(e);
    }
  }

  Future<bool> _tryRefresh() async {
    _refreshing = true;
    try {
      final tokens = await storage.read();
      if (tokens == null) return false;
      final response = await dio.post<dynamic>(
        AppConfig.apiUrl('/accounts/token/refresh/'),
        data: {'refresh': tokens.$2},
      );
      final data = response.data as Map<String, dynamic>;
      final access = data['access'] as String?;
      final refresh = data['refresh'] as String? ?? tokens.$2;
      if (access == null) return false;
      await setTokens(access: access, refresh: refresh);
      return true;
    } on DioException {
      return false;
    } finally {
      _refreshing = false;
    }
  }

  AppException _map(DioException e) {
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.transformTimeout:
        return const TimeoutException();
      case DioExceptionType.connectionError:
      case DioExceptionType.unknown:
        if (!AppConfig.isConfigured) {
          return const AppException(
            'Backend address is not configured. Set API_BASE_URL in .env and rebuild with --dart-define-from-file=.env.',
          );
        }
        if (e.error is String && (e.error as String).contains('SocketException')) {
          return const NetworkException();
        }
        return const NetworkException();
      case DioExceptionType.badResponse:
        break;
      case DioExceptionType.badCertificate:
      case DioExceptionType.cancel:
        return const AppException('Request cancelled.');
    }

    final status = e.response?.statusCode;
    final body = e.response?.data;
    String message = e.response?.statusMessage ?? 'Request failed ($status)';

    Map<String, dynamic>? errors;
    if (body is Map) {
      final detail = body['detail'] ?? body['error'] ?? body['message'];
      if (detail is String && detail.isNotEmpty) {
        message = detail;
      } else if (body['error'] is Map && body['error']['message'] is String) {
        // Backend envelope: {"success": false, "error": {"code": 403, "message": "..."}}.
        message = (body['error']['message'] as String).replaceFirst(RegExp(r'^detail: '), '');
      } else if (body['errors'] is Map) {
        errors = Map<String, dynamic>.from(body['errors'] as Map);
        message = (body['errors'] as Map).values.map((v) => v.toString()).join('\n');
      } else if (body.containsKey('non_field_errors')) {
        message = (body['non_field_errors'] as List).join('\n');
      }
    }

    switch (status) {
      case 401:
        return UnauthorizedException(message);
      case 403:
        return ForbiddenException(message);
      case 404:
        return NotFoundException(message);
      case 400:
      case 422:
        return ValidationException(message, errors: errors, statusCode: status);
      default:
        if (status != null && status >= 500) {
          return ServerException(message);
        }
        return AppException(message, statusCode: status);
    }
  }
}
