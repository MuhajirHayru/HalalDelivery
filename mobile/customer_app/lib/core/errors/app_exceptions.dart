/// Typed errors surfaced by the API layer to the UI.
library;

/// Base class for every failure the app knows how to present to the user.
class AppException implements Exception {
  const AppException(this.message, {this.statusCode});

  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

/// The request failed because there is no connectivity.
class NetworkException extends AppException {
  const NetworkException([super.message = 'No internet connection. Please check your network and try again.']);
}

/// The request timed out.
class TimeoutException extends AppException {
  const TimeoutException([super.message = 'The request timed out. Please try again.']);
}

/// HTTP 401 — the access token is missing, expired or invalid.
class UnauthorizedException extends AppException {
  const UnauthorizedException([super.message = 'Your session has expired. Please log in again.'])
      : super(statusCode: 401);
}

/// HTTP 403 — the user is not allowed to perform this action.
class ForbiddenException extends AppException {
  const ForbiddenException([super.message = 'You do not have permission to perform this action.'])
      : super(statusCode: 403);
}

/// HTTP 404 — the resource does not exist or is not owned by the user.
class NotFoundException extends AppException {
  const NotFoundException([super.message = 'Not found.']) : super(statusCode: 404);
}

/// HTTP 4xx validation error, carrying optional per-field details.
class ValidationException extends AppException {
  const ValidationException(super.message, {super.statusCode = 400, this.errors});

  final Map<String, dynamic>? errors;
}

/// HTTP 5xx.
class ServerException extends AppException {
  const ServerException([super.message = 'Something went wrong on our side. Please try again later.']);
}

/// Converts an arbitrary thrown value into a user-presentable [AppException].
AppException toAppException(Object error) {
  if (error is AppException) return error;
  return AppException(error.toString());
}
