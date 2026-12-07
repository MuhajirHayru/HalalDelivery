import 'package:dio/dio.dart';

import '../models/json_helpers.dart';
import '../models/misc_models.dart';
import '../models/navigation_route.dart';
import '../models/rider.dart';
import '../networking/api_client.dart';

class RiderRepository {
  RiderRepository(this._api);

  final ApiClient _api;

  // ---- Profile & availability ----

  Future<RiderProfile> rider() async {
    final response = await _api.get('/riders/me/');
    return RiderProfile.fromJson(response.data as Map<String, dynamic>);
  }

  Future<String> setStatus({required String status}) async {
    final response = await _api.patch('/riders/me/', body: {'status': status});
    final data = response.data as Map<String, dynamic>;
    return (data['profile_status'] as String?) ?? status;
  }

  Future<void> setAvailable(bool available) async {
    await _api.patch('/riders/me/', body: {'is_available': available});
  }

  Future<void> updateProfile({
    String? vehicleType,
    String? licenseNumber,
    bool? isAvailable,
  }) async {
    await _api.patch(
      '/riders/me/',
      body: {
        'vehicle_type': ?vehicleType,
        'license_number': ?licenseNumber,
        'is_available': ?isAvailable,
      },
    );
  }

  /// GPS heartbeat — also records a tracking point while on an active delivery.
  Future<DateTime?> sendLocation({
    required double latitude,
    required double longitude,
    double? accuracy,
    double? speed,
    double? heading,
  }) async {
    final response = await _api.post(
      '/riders/location/',
      body: {
        'latitude': latitude,
        'longitude': longitude,
        'accuracy': ?accuracy,
        'speed': ?speed,
        'heading': ?heading,
      },
    );
    final data = response.data as Map<String, dynamic>;
    return DateTime.tryParse(
      (data['last_location_updated_at'] as String?) ?? '',
    );
  }

  Future<NavigationRoute> directions({
    required double originLatitude,
    required double originLongitude,
    required double destinationLatitude,
    required double destinationLongitude,
  }) async {
    final response = await _api.get(
      '/locations/directions/',
      query: {
        'origin': '$originLatitude,$originLongitude',
        'destination': '$destinationLatitude,$destinationLongitude',
      },
    );
    final data = response.data as Map<String, dynamic>;
    return NavigationRoute.fromJson(data);
  }

  // ---- Dispatch ----

  /// Offers currently assigned to this rider (poll every few seconds while online).
  Future<List<DeliveryRequest>> deliveryRequests() async {
    final response = await _api.get('/riders/delivery-requests/');
    final raw = response.data is Map
        ? (response.data as Map)['results']
        : response.data;
    final list = raw is List ? raw : <dynamic>[];
    return [
      for (final item in list)
        DeliveryRequest.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<List<DeliveryRequest>> deliveries({String? status}) async {
    final response = await _api.get(
      '/riders/deliveries/',
      query: {if (status != null && status.isNotEmpty) 'status': status},
    );
    final raw = response.data is Map
        ? (response.data as Map)['results']
        : response.data;
    final list = raw is List ? raw : <dynamic>[];
    return [
      for (final item in list)
        DeliveryRequest.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<void> accept(int deliveryId) async {
    await _api.post('/riders/deliveries/$deliveryId/accept/');
  }

  Future<void> reject(int deliveryId) async {
    await _api.post('/riders/deliveries/$deliveryId/reject/');
  }

  /// Advance a delivery: PICKING_UP, PICKED_UP, ON_THE_WAY, ARRIVED, DELIVERED.
  Future<String> updateStatus(int deliveryId, String status) async {
    final response = await _api.post(
      '/riders/deliveries/$deliveryId/status/',
      body: {'status': status},
    );
    final data = response.data as Map<String, dynamic>;
    return (data['status'] as String?) ?? status;
  }

  Future<dynamic> submitProof({
    required int deliveryId,
    String? photoPath,
    String? signaturePath,
    String? notes,
  }) async {
    final form = FormData.fromMap({
      if (photoPath != null && photoPath.isNotEmpty)
        'photo': await MultipartFile.fromFile(photoPath),
      if (signaturePath != null && signaturePath.isNotEmpty)
        'signature': await MultipartFile.fromFile(signaturePath),
      if (notes != null && notes.isNotEmpty) 'notes': notes,
    });
    final response = await _api.post(
      '/riders/deliveries/$deliveryId/proof/',
      isForm: true,
      body: form,
    );
    return response.data;
  }

  // ---- Earnings ----

  Future<DeliveryStats> stats() async {
    final response = await _api.get('/riders/stats/');
    return DeliveryStats.fromJson(response.data as Map<String, dynamic>);
  }

  Future<double> walletBalance() async {
    final response = await _api.get('/wallets/');
    final data = response.data;
    if (data is Map &&
        data['results'] is List &&
        (data['results'] as List).isNotEmpty) {
      return toDouble(
        Map<String, dynamic>.from((data['results'] as List).first)['balance'],
      );
    }
    if (data is List && data.isNotEmpty) {
      return toDouble(Map<String, dynamic>.from(data.first)['balance']);
    }
    return 0;
  }

  // ---- Notifications ----

  Future<List<AppNotification>> notifications() async {
    final response = await _api.get('/notifications/');
    final raw = response.data is List
        ? response.data
        : (response.data as Map)['results'];
    return [
      for (final item in (raw ?? const []) as List)
        AppNotification.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<void> markNotificationRead(int id) async {
    await _api.post('/notifications/$id/mark_read/');
  }

  Future<void> markAllNotificationsRead() async {
    await _api.post('/notifications/mark_all_read/');
  }

  // ---- Support ----

  Future<List<SupportTicket>> tickets() async {
    final response = await _api.get('/support/tickets/');
    final raw = response.data is List
        ? response.data
        : (response.data as Map)['results'];
    return [
      for (final item in (raw ?? const []) as List)
        SupportTicket.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<SupportTicket> createTicket({
    required String subject,
    required String message,
    String category = 'GENERAL',
    int? orderId,
  }) async {
    final response = await _api.post(
      '/support/tickets/',
      body: {
        'subject': subject,
        'message': message,
        'category': category,
        'order': ?orderId,
      },
    );
    return SupportTicket.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SupportTicket> ticket(int id) async {
    final response = await _api.get('/support/tickets/$id/');
    return SupportTicket.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SupportMessage> sendTicketMessage(int ticketId, String body) async {
    final response = await _api.post(
      '/support/tickets/$ticketId/messages/',
      body: {'body': body},
    );
    return SupportMessage.fromJson(response.data as Map<String, dynamic>);
  }
}
