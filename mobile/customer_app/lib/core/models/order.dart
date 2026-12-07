import 'food.dart';
import 'json_helpers.dart';

/// Backend `OrderStatus` values (single source of truth for display logic).
abstract final class OrderStatus {
  static const pending = 'PENDING';
  static const confirmed = 'CONFIRMED';
  static const preparing = 'PREPARING';
  static const readyForPickup = 'READY_FOR_PICKUP';
  static const assigned = 'ASSIGNED';
  static const pickedUp = 'PICKED_UP';
  static const onTheWay = 'ON_THE_WAY';
  static const delivered = 'DELIVERED';
  static const cancelled = 'CANCELLED';
  static const refunded = 'REFUNDED';

  static const List<String> all = [
    pending,
    confirmed,
    preparing,
    readyForPickup,
    assigned,
    pickedUp,
    onTheWay,
    delivered,
    cancelled,
    refunded,
  ];

  static String label(String? status) => switch (status) {
        pending => 'Pending',
        confirmed => 'Confirmed',
        preparing => 'Preparing',
        readyForPickup => 'Ready for pickup',
        assigned => 'Rider assigned',
        pickedUp => 'Picked up',
        onTheWay => 'On the way',
        delivered => 'Delivered',
        cancelled => 'Cancelled',
        refunded => 'Refunded',
        _ => status ?? 'Unknown',
      };

  /// Whether the order is still open (cancellation/retry UI applies).
  static bool isActive(String? status) =>
      status == null ||
      const [pending, confirmed, preparing, readyForPickup, assigned, pickedUp, onTheWay].contains(status);
}

/// Backend `DeliveryStatus` values.
abstract final class DeliveryStatus {
  static const pending = 'PENDING';
  static const assigned = 'ASSIGNED';
  static const accepted = 'ACCEPTED';
  static const rejected = 'REJECTED';
  static const pickingUp = 'PICKING_UP';
  static const pickedUp = 'PICKED_UP';
  static const onTheWay = 'ON_THE_WAY';
  static const arrived = 'ARRIVED';
  static const delivered = 'DELIVERED';
  static const failed = 'FAILED';
  static const cancelled = 'CANCELLED';

  static String label(String? status) => switch (status) {
        pending => 'Looking for a rider',
        assigned => 'Waiting for rider',
        accepted => 'Rider accepted',
        pickingUp => 'Rider heading to restaurant',
        pickedUp => 'Order picked up',
        onTheWay => 'On the way',
        arrived => 'Rider arrived',
        delivered => 'Delivered',
        failed => 'Failed',
        cancelled => 'Cancelled',
        _ => status ?? 'Unknown',
      };
}

class OrderItem {
  const OrderItem({
    required this.id,
    this.name,
    this.food,
    this.quantity = 1,
    this.unitPrice = 0,
    this.totalPrice = 0,
    this.size,
    this.addons = const [],
    this.notes,
  });

  final int id;
  final String? name;
  final Food? food;
  final int quantity;
  final double unitPrice;
  final double totalPrice;
  final String? size;
  final List<String> addons;
  final String? notes;

  String get label => name ?? food?.name ?? 'Item';

  factory OrderItem.fromJson(Map<String, dynamic> json) {
    return OrderItem(
      id: toInt(json['id']),
      name: json['name'] as String?,
      food: json['food'] is Map ? Food.fromJson(Map<String, dynamic>.from(json['food'] as Map)) : null,
      quantity: toInt(json['quantity'], 1),
      unitPrice: toDouble(json['unit_price']),
      totalPrice: toDouble(json['total_price']),
      size: json['size'] as String?,
      addons: (json['addons'] as List?)?.cast<String>() ?? const [],
      notes: json['notes'] as String?,
    );
  }
}

class OrderStatusHistory {
  const OrderStatusHistory({required this.status, this.notes, this.createdAt});

  final String status;
  final String? notes;
  final DateTime? createdAt;

  factory OrderStatusHistory.fromJson(Map<String, dynamic> json) {
    return OrderStatusHistory(
      status: (json['status'] as String?) ?? '',
      notes: json['notes'] as String?,
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
    );
  }
}

class Order {
  const Order({
    required this.id,
    this.orderNumber,
    this.restaurant,
    this.restaurantName,
    this.orderType,
    this.status = OrderStatus.pending,
    this.paymentStatus,
    this.itemsCount = 0,
    this.subtotal = 0,
    this.discount = 0,
    this.deliveryFee = 0,
    this.taxAmount = 0,
    this.total = 0,
    this.currency = 'ETB',
    this.notes,
    this.address,
    this.deliveryLocation = const {},
    this.restaurantLatitude,
    this.restaurantLongitude,
    this.riderLatitude,
    this.riderLongitude,
    this.estimatedArrival,
    this.distanceRemaining,
    this.items = const [],
    this.statusHistory = const [],
    this.createdAt,
  });

  final int id;
  final String? orderNumber;
  final int? restaurant;
  final String? restaurantName;
  final String? orderType;
  final String status;
  final String? paymentStatus;
  final int itemsCount;
  final double subtotal;
  final double discount;
  final double deliveryFee;
  final double taxAmount;
  final double total;
  final String currency;
  final String? notes;
  final int? address;
  final Map<String, dynamic> deliveryLocation;
  final double? restaurantLatitude;
  final double? restaurantLongitude;
  final double? riderLatitude;
  final double? riderLongitude;
  final DateTime? estimatedArrival;
  final String? distanceRemaining;
  final List<OrderItem> items;
  final List<OrderStatusHistory> statusHistory;
  final DateTime? createdAt;

  String get statusLabel => OrderStatus.label(status);
  bool get isPaid => paymentStatus == 'PAID';
  bool get isActive => OrderStatus.isActive(status);

  double get estimatedTotal => subtotal + deliveryFee + taxAmount - discount;

  factory Order.fromJson(Map<String, dynamic> json) {
    return Order(
      id: toInt(json['id']),
      orderNumber: json['order_number'] as String?,
      restaurant: (json['restaurant'] as num?)?.toInt(),
      restaurantName: json['restaurant_name'] as String?,
      orderType: json['order_type'] as String?,
      status: (json['status'] as String?) ?? OrderStatus.pending,
      paymentStatus: json['payment_status'] as String?,
      itemsCount: toInt(json['items_count']),
      subtotal: toDouble(json['subtotal']),
      discount: toDouble(json['discount']),
      deliveryFee: toDouble(json['delivery_fee']),
      taxAmount: toDouble(json['tax_amount']),
      total: toDouble(json['total']),
      currency: (json['currency'] as String?) ?? 'ETB',
      notes: json['notes'] as String?,
      address: (json['address'] as num?)?.toInt(),
      deliveryLocation: json['delivery_location'] is Map
          ? Map<String, dynamic>.from(json['delivery_location'] as Map)
          : const {},
      restaurantLatitude: (json['restaurant_latitude'] as num?)?.toDouble(),
      restaurantLongitude: (json['restaurant_longitude'] as num?)?.toDouble(),
      riderLatitude: (json['rider_latitude'] as num?)?.toDouble(),
      riderLongitude: (json['rider_longitude'] as num?)?.toDouble(),
      estimatedArrival: DateTime.tryParse((json['estimated_arrival'] as String?) ?? ''),
      distanceRemaining: json['distance_remaining'] as String?,
      items: asListOfMaps(json['items']).map(OrderItem.fromJson).toList(),
      statusHistory: asListOfMaps(json['status_history']).map(OrderStatusHistory.fromJson).toList(),
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
    );
  }
}

/// A tracking point returned by `/orders/{id}/tracking/`.
class TrackingPoint {
  const TrackingPoint({
    required this.latitude,
    required this.longitude,
    this.recordedAt,
    this.speed,
  });

  final double latitude;
  final double longitude;
  final DateTime? recordedAt;
  final double? speed;

  factory TrackingPoint.fromJson(Map<String, dynamic> json) {
    return TrackingPoint(
      latitude: toDouble(json['latitude']),
      longitude: toDouble(json['longitude']),
      recordedAt: DateTime.tryParse((json['recorded_at'] as String?) ?? ''),
      speed: (json['speed'] as num?)?.toDouble(),
    );
  }
}

/// Aggregated tracking payload for the customer tracking screen.
class OrderTracking {
  const OrderTracking({
    required this.orderStatus,
    this.deliveryStatus,
    this.points = const [],
    this.riderLatitude,
    this.riderLongitude,
    this.riderLocationUpdatedAt,
    this.riderLocationIsStale = true,
    this.restaurantLatitude,
    this.restaurantLongitude,
    this.dropoffLatitude,
    this.dropoffLongitude,
    this.route = const [],
    this.estimatedArrival,
    this.distanceRemaining,
  });

  final String orderStatus;
  final String? deliveryStatus;
  final List<TrackingPoint> points;
  final double? riderLatitude;
  final double? riderLongitude;
  final DateTime? riderLocationUpdatedAt;
  final bool riderLocationIsStale;
  final double? restaurantLatitude;
  final double? restaurantLongitude;
  final double? dropoffLatitude;
  final double? dropoffLongitude;
  final List<TrackingPoint> route;
  final DateTime? estimatedArrival;
  final String? distanceRemaining;

  factory OrderTracking.fromJson(Map<String, dynamic> json) {
    return OrderTracking(
      orderStatus: (json['status'] as String?) ?? OrderStatus.pending,
      deliveryStatus: json['delivery_status'] as String?,
      points: asListOfMaps(json['tracking']).map(TrackingPoint.fromJson).toList(),
      riderLatitude: (json['rider_latitude'] as num?)?.toDouble(),
      riderLongitude: (json['rider_longitude'] as num?)?.toDouble(),
      riderLocationUpdatedAt: DateTime.tryParse((json['rider_location_updated_at'] as String?) ?? ''),
      riderLocationIsStale: json['rider_location_is_stale'] as bool? ?? true,
      restaurantLatitude: (json['restaurant_latitude'] as num?)?.toDouble(),
      restaurantLongitude: (json['restaurant_longitude'] as num?)?.toDouble(),
      dropoffLatitude: (json['dropoff_latitude'] as num?)?.toDouble(),
      dropoffLongitude: (json['dropoff_longitude'] as num?)?.toDouble(),
      route: (json['route'] as List?)
              ?.whereType<List>()
              .where((point) => point.length >= 2)
              .map((point) => TrackingPoint(
                    latitude: toDouble(point[0]),
                    longitude: toDouble(point[1]),
                  ))
              .toList() ??
          const [],
      estimatedArrival: DateTime.tryParse((json['estimated_arrival'] as String?) ?? ''),
      distanceRemaining: json['distance_remaining'] as String?,
    );
  }
}
