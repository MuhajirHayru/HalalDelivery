import '../models/json_helpers.dart';
import '../models/misc_models.dart';
import '../models/order.dart';
import '../networking/api_client.dart';

class PlaceOrderRequest {
  const PlaceOrderRequest({
    required this.restaurantId,
    required this.items,
    this.orderType = 'DELIVERY',
    this.deliveryLocation = const {},
    this.address,
    this.notes,
    this.paymentMethod = 'CASH',
    this.deliveryType = 'standard',
  });

  final int restaurantId;
  final List<Map<String, dynamic>> items;
  final String orderType;
  final Map<String, dynamic> deliveryLocation;
  final String? address;
  final String? notes;
  final String paymentMethod;
  final String deliveryType;

  Map<String, dynamic> toJson() => {
        'restaurant': restaurantId,
        'order_type': orderType,
        'items': items,
        'delivery_location': deliveryLocation,
        if (address != null && address!.isNotEmpty) 'address': address,
        if (notes != null && notes!.isNotEmpty) 'notes': notes,
        'payment_method': paymentMethod,
        'delivery_type': deliveryType,
      };
}

class OrdersRepository {
  OrdersRepository(this._api);

  final ApiClient _api;

  Future<List<Order>> orders() async {
    final response = await _api.get('/orders/');
    final raw = response.data as List?;
    return [for (final item in raw ?? const []) Order.fromJson(Map<String, dynamic>.from(item as Map))];
  }

  Future<Order> order(int id) async {
    final response = await _api.get('/orders/$id/');
    return Order.fromJson(response.data as Map<String, dynamic>);
  }

  Future<Order> placeOrder(PlaceOrderRequest request) async {
    final response = await _api.post('/orders/', body: request.toJson());
    return Order.fromJson(response.data as Map<String, dynamic>);
  }

  Future<void> cancelOrder(int id, {String reason = ''}) async {
    await _api.post('/orders/$id/cancel/', body: {'reason': reason});
  }

  Future<OrderTracking> tracking(int id) async {
    final response = await _api.get('/orders/$id/tracking/');
    return OrderTracking.fromJson(response.data as Map<String, dynamic>);
  }

  // ---- Addresses ----

  Future<List<Address>> addresses() async {
    final response = await _api.get('/locations/addresses/');
    final raw = response.data as List?;
    return [for (final item in raw ?? const []) Address.fromJson(Map<String, dynamic>.from(item as Map))];
  }

  Future<Address> createAddress({
    String label = '',
    String? street,
    int? cityId,
    String? city,
    String? postalCode,
    double? latitude,
    double? longitude,
    bool isDefault = false,
  }) async {
    final response = await _api.post('/locations/addresses/create/', body: {
      'label': label,
      if (street != null && street.isNotEmpty) 'street': street,
      if (city != null && city.isNotEmpty) 'city': city,
      'city_id': ?cityId,
      if (postalCode != null && postalCode.isNotEmpty) 'postal_code': postalCode,
      'latitude': ?latitude,
      'longitude': ?longitude,
      'is_default': isDefault,
    });
    return Address.fromJson(response.data as Map<String, dynamic>);
  }

  Future<Address> updateAddress(int id, {String? label, String? street, double? latitude, double? longitude, bool? isDefault}) async {
    final response = await _api.patch('/locations/addresses/$id/', body: {
      'label': ?label,
      'street': ?street,
      'latitude': ?latitude,
      'longitude': ?longitude,
      'is_default': ?isDefault,
    });
    return Address.fromJson(response.data as Map<String, dynamic>);
  }

  Future<void> deleteAddress(int id) async {
    await _api.delete('/locations/addresses/$id/');
  }

  /// Human-readable address of a point, looked up through the backend's map
  /// provider. Returns null when no address is found.
  Future<String?> describeLocation(double latitude, double longitude) async {
    final response = await _api.get('/locations/reverse-geocode/', query: {'lat': latitude, 'lng': longitude});
    // The client already unwraps the server's {results: [...]} envelope.
    final results = response.data;
    if (results is! List || results.isEmpty || results.first is! Map) return null;
    final name = (results.first as Map)['display_name'] ?? (results.first as Map)['name'];
    return name is String && name.isNotEmpty ? name : null;
  }

  // ---- Notifications ----

  Future<List<AppNotification>> notifications() async {
    final response = await _api.get('/notifications/');
    final raw = response.data as List?;
    return [
      for (final item in raw ?? const []) AppNotification.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<void> markNotificationRead(int id) async {
    await _api.post('/notifications/$id/mark_read/');
  }

  Future<void> markAllNotificationsRead() async {
    await _api.post('/notifications/mark_all_read/');
  }

  // ---- Reviews ----

  Future<void> submitReview({
    required int restaurantId,
    required int orderId,
    required double rating,
    String? comment,
  }) async {
    await _api.post('/reviews/', body: {
      'restaurant': restaurantId,
      'order': orderId,
      'rating': rating,
      'comment': comment ?? '',
      'is_anonymous': false,
    });
  }

  // ---- Support ----

  Future<List<SupportTicket>> tickets() async {
    final response = await _api.get('/support/tickets/');
    final raw = response.data as List?;
    return [
      for (final item in raw ?? const []) SupportTicket.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<SupportTicket> createTicket({
    required String subject,
    required String message,
    String category = 'GENERAL',
    int? orderId,
  }) async {
    final response = await _api.post('/support/tickets/', body: {
      'subject': subject,
      'message': message,
      'category': category,
      'order': ?orderId,
    });
    return SupportTicket.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SupportTicket> ticket(int id) async {
    final response = await _api.get('/support/tickets/$id/');
    return SupportTicket.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SupportMessage> sendTicketMessage(int ticketId, String body) async {
    final response = await _api.post('/support/tickets/$ticketId/messages/', body: {'body': body});
    return SupportMessage.fromJson(response.data as Map<String, dynamic>);
  }

  // ---- Chapa ----

  Future<ChapaInitResult> initializeChapa({int? orderId, double? amount}) async {
    final response = await _api.post('/payments/chapa/initialize/', body: {
      'order_id': ?orderId,
      if (orderId == null && amount != null) 'amount': amount,
    });
    final data = response.data as Map<String, dynamic>;
    return ChapaInitResult(
      checkoutUrl: data['checkout_url'] as String? ?? '',
      txRef: data['tx_ref'] as String? ?? '',
      transactionId: toInt(data['transaction_id']),
    );
  }

  Future<ChapaVerifyResult> verifyChapa({required String txRef}) async {
    final response = await _api.post('/payments/chapa/verify/', body: {'tx_ref': txRef});
    final data = response.data as Map<String, dynamic>;
    return ChapaVerifyResult(
      status: data['status'] as String? ?? '',
      verification: data['verification'] is Map
          ? Map<String, dynamic>.from(data['verification'] as Map)
          : const {},
    );
  }
}

class ChapaInitResult {
  const ChapaInitResult({required this.checkoutUrl, required this.txRef, required this.transactionId});

  final String checkoutUrl;
  final String txRef;
  final int transactionId;
}

class ChapaVerifyResult {
  const ChapaVerifyResult({required this.status, this.verification = const {}});

  final String status;
  final Map<String, dynamic> verification;

  bool get isSuccess => status == 'success';
}
