import 'json_helpers.dart';

/// The rider's own profile + availability state (`/riders/me/`).
class RiderProfile {
  const RiderProfile({
    required this.id,
    this.email,
    this.fullName,
    this.phone,
    this.avatar,
    this.status = 'offline',
    this.isAvailable = false,
    this.isVerified = false,
    this.vehicleType = '',
    this.licenseNumber = '',
    this.currentLocation = const {},
    this.lastLocationUpdatedAt,
    this.ratingAvg = 0,
    this.totalDeliveries = 0,
  });

  final int id;
  final String? email;
  final String? fullName;
  final String? phone;
  final String? avatar;
  final String status;
  final bool isAvailable;
  final bool isVerified;
  final String vehicleType;
  final String licenseNumber;
  final Map<String, dynamic> currentLocation;
  final DateTime? lastLocationUpdatedAt;
  final double ratingAvg;
  final int totalDeliveries;

  bool get isOnline => status == 'online' || status == 'on_delivery';

  factory RiderProfile.fromJson(Map<String, dynamic> json) {
    return RiderProfile(
      id: toInt(json['id']),
      email: json['email'] as String?,
      fullName: json['full_name'] as String?,
      phone: json['phone'] as String?,
      avatar: json['avatar'] as String?,
      status: (json['status'] as String?) ?? 'offline',
      isAvailable: toBool(json['is_available']),
      isVerified: toBool(json['is_verified']),
      vehicleType: (json['vehicle_type'] as String?) ?? '',
      licenseNumber: (json['license_number'] as String?) ?? '',
      currentLocation: json['current_location'] is Map
          ? Map<String, dynamic>.from(json['current_location'] as Map)
          : const {},
      lastLocationUpdatedAt: DateTime.tryParse(
        (json['last_location_updated_at'] as String?) ?? '',
      ),
      ratingAvg: toDouble(json['rating_avg']),
      totalDeliveries: toInt(json['total_deliveries']),
    );
  }
}

/// Contact/address bundle for a pickup or dropoff side of a delivery.
class DeliveryEndpoint {
  const DeliveryEndpoint({
    this.name,
    this.address,
    this.phone,
    this.latitude,
    this.longitude,
    this.notes,
  });

  final String? name;
  final String? address;
  final String? phone;
  final double? latitude;
  final double? longitude;
  final String? notes;

  bool get hasCoordinates =>
      latitude != null &&
      longitude != null &&
      latitude! >= -90 &&
      latitude! <= 90 &&
      longitude! >= -180 &&
      longitude! <= 180;

  factory DeliveryEndpoint.fromJson(dynamic json) {
    if (json is! Map) return const DeliveryEndpoint();
    return DeliveryEndpoint(
      name: json['name'] as String?,
      address: json['address'] as String?,
      phone: json['phone'] as String?,
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
      notes: json['notes'] as String?,
    );
  }
}

/// A delivery assignment or dispatch offer (`/riders/delivery-requests/`).
class DeliveryRequest {
  const DeliveryRequest({
    required this.id,
    this.orderId,
    this.orderNumber,
    this.orderType,
    this.restaurant = const DeliveryEndpoint(),
    this.customer = const DeliveryEndpoint(),
    this.pickupLocation = const DeliveryEndpoint(),
    this.dropoffLocation = const DeliveryEndpoint(),
    this.distanceKm,
    this.earnings = 0,
    this.tip = 0,
    this.status,
    this.createdAt,
    this.deliveryNotes = '',
    this.pickupInstructions = '',
    this.dropoffInstructions = '',
  });

  final int id;
  final int? orderId;
  final String? orderNumber;
  final String? orderType;
  final DeliveryEndpoint restaurant;
  final DeliveryEndpoint customer;
  final DeliveryEndpoint pickupLocation;
  final DeliveryEndpoint dropoffLocation;
  final double? distanceKm;
  final double earnings;
  final double tip;
  final String? status;
  final DateTime? createdAt;
  final String deliveryNotes;
  final String pickupInstructions;
  final String dropoffInstructions;

  bool get isGoingToPickup =>
      status == null ||
      status == DeliveryStatus.assigned ||
      status == DeliveryStatus.accepted ||
      status == DeliveryStatus.pickingUp;

  DeliveryEndpoint get destination {
    if (isGoingToPickup) {
      final coordinates = restaurant.hasCoordinates
          ? restaurant
          : pickupLocation;
      return DeliveryEndpoint(
        name: restaurant.name,
        address: restaurant.address ?? pickupLocation.address,
        phone: restaurant.phone,
        latitude: coordinates.latitude,
        longitude: coordinates.longitude,
        notes: pickupInstructions,
      );
    }
    final coordinates = customer.hasCoordinates ? customer : dropoffLocation;
    return DeliveryEndpoint(
      name: customer.name,
      address: customer.address ?? dropoffLocation.address,
      phone: customer.phone,
      latitude: coordinates.latitude,
      longitude: coordinates.longitude,
      notes: [
        deliveryNotes,
        dropoffInstructions,
      ].where((note) => note.trim().isNotEmpty).join('\n'),
    );
  }

  DeliveryRequest copyWithStatus(String status) => DeliveryRequest(
    id: id,
    orderId: orderId,
    orderNumber: orderNumber,
    orderType: orderType,
    restaurant: restaurant,
    customer: customer,
    pickupLocation: pickupLocation,
    dropoffLocation: dropoffLocation,
    distanceKm: distanceKm,
    earnings: earnings,
    tip: tip,
    status: status,
    createdAt: createdAt,
    deliveryNotes: deliveryNotes,
    pickupInstructions: pickupInstructions,
    dropoffInstructions: dropoffInstructions,
  );

  factory DeliveryRequest.fromJson(Map<String, dynamic> json) {
    return DeliveryRequest(
      id: toInt(json['id']),
      orderId: ((json['orderId'] ?? json['order']) as num?)?.toInt(),
      orderNumber: json['order_number'] as String?,
      orderType: json['order_type'] as String?,
      restaurant: DeliveryEndpoint.fromJson(json['restaurant']),
      customer: DeliveryEndpoint.fromJson(json['customer']),
      pickupLocation: DeliveryEndpoint.fromJson(json['pickup_location']),
      dropoffLocation: DeliveryEndpoint.fromJson(json['dropoff_location']),
      distanceKm: (json['distance'] ?? json['distance_km']) is num
          ? (json['distance'] ?? json['distance_km']).toDouble()
          : null,
      earnings: toDouble(json['earnings']),
      tip: toDouble(json['tip'] ?? json['tip_amount']),
      status: json['status'] as String?,
      createdAt: DateTime.tryParse(
        (json['createdAt'] ?? json['created_at'] as String?) ?? '',
      ),
      deliveryNotes: (json['delivery_notes'] as String?) ?? '',
      pickupInstructions: (json['pickup_instructions'] as String?) ?? '',
      dropoffInstructions: (json['dropoff_instructions'] as String?) ?? '',
    );
  }
}

/// Earnings/performance snapshot (`/riders/stats/`).
class DeliveryStats {
  const DeliveryStats({
    this.activeDeliveries = 0,
    this.deliveriesToday = 0,
    this.earningsToday = 0,
    this.earningsThisWeek = 0,
    this.totalEarnings = 0,
    this.rating = 0,
    this.totalDeliveries = 0,
  });

  final int activeDeliveries;
  final int deliveriesToday;
  final double earningsToday;
  final double earningsThisWeek;
  final double totalEarnings;
  final double rating;
  final int totalDeliveries;

  factory DeliveryStats.fromJson(Map<String, dynamic> json) {
    return DeliveryStats(
      activeDeliveries: toInt(json['active_deliveries']),
      deliveriesToday: toInt(json['deliveries_today']),
      earningsToday: toDouble(json['earnings_today']),
      earningsThisWeek: toDouble(
        json['earnings_this_week'] ?? json['weekly_earnings'],
      ),
      totalEarnings: toDouble(json['total_earnings']),
      rating: toDouble(json['rating']),
      totalDeliveries: toInt(json['total_deliveries']),
    );
  }
}

/// Driver-side status constants (mirror of `DeliveryStatus`).
abstract final class DeliveryStatus {
  static const assigned = 'ASSIGNED';
  static const accepted = 'ACCEPTED';
  static const pickingUp = 'PICKING_UP';
  static const pickedUp = 'PICKED_UP';
  static const onTheWay = 'ON_THE_WAY';
  static const arrived = 'ARRIVED';
  static const delivered = 'DELIVERED';

  static String label(String? status) => switch (status) {
    assigned => 'Assigned',
    accepted => 'Accepted',
    pickingUp => 'Going to restaurant',
    pickedUp => 'Picked up',
    onTheWay => 'On the way',
    arrived => 'Arrived',
    delivered => 'Delivered',
    _ => status ?? 'Unknown',
  };
}
