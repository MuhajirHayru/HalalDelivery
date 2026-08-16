import 'json_helpers.dart';

class Address {
  const Address({
    required this.id,
    this.label,
    this.address,
    this.street,
    this.city,
    this.cityId,
    this.zone,
    this.postalCode,
    this.latitude,
    this.longitude,
    this.isDefault = false,
  });

  final int id;
  final String? label;
  final String? address;
  final String? street;
  final String? city;
  final int? cityId;
  final String? zone;
  final String? postalCode;
  final double? latitude;
  final double? longitude;
  final bool isDefault;

  String get displayAddress {
    final parts = [
      address,
      street,
      city,
    ].where((p) => p != null && p.isNotEmpty);
    return parts.join(', ');
  }

  factory Address.fromJson(Map<String, dynamic> json) {
    return Address(
      id: toInt(json['id']),
      label: json['label'] as String?,
      address: json['address'] as String?,
      street: json['street'] as String?,
      city: json['city'] as String?,
      cityId: (json['city_id'] as num?)?.toInt(),
      zone: json['zone'] as String?,
      postalCode: json['postal_code'] as String?,
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
      isDefault: toBool(json['is_default']),
    );
  }
}

class AppNotification {
  const AppNotification({
    required this.id,
    required this.title,
    this.body,
    this.notificationType,
    this.data = const {},
    this.isRead = false,
    this.channel,
    this.createdAt,
  });

  final int id;
  final String title;
  final String? body;
  final String? notificationType;
  final Map<String, dynamic> data;
  final bool isRead;
  final String? channel;
  final DateTime? createdAt;

  factory AppNotification.fromJson(Map<String, dynamic> json) {
    return AppNotification(
      id: toInt(json['id']),
      title: (json['title'] as String?) ?? '',
      body: json['body'] as String?,
      notificationType: json['notification_type'] as String?,
      data: json['data'] is Map ? Map<String, dynamic>.from(json['data'] as Map) : const {},
      isRead: toBool(json['is_read']),
      channel: json['channel'] as String?,
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
    );
  }
}

class Review {
  const Review({
    required this.id,
    this.restaurant,
    this.order,
    this.rating = 0,
    this.comment,
    this.createdAt,
  });

  final int id;
  final int? restaurant;
  final int? order;
  final double rating;
  final String? comment;
  final DateTime? createdAt;

  factory Review.fromJson(Map<String, dynamic> json) {
    return Review(
      id: toInt(json['id']),
      restaurant: (json['restaurant'] as num?)?.toInt(),
      order: (json['order'] as num?)?.toInt(),
      rating: toDouble(json['rating']),
      comment: json['comment'] as String?,
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
    );
  }
}

class SupportMessage {
  const SupportMessage({
    required this.id,
    this.senderName,
    this.senderRole,
    this.body,
    this.createdAt,
  });

  final int id;
  final String? senderName;
  final String? senderRole;
  final String? body;
  final DateTime? createdAt;

  factory SupportMessage.fromJson(Map<String, dynamic> json) {
    return SupportMessage(
      id: toInt(json['id']),
      senderName: json['sender_name'] as String?,
      senderRole: json['sender_role'] as String?,
      body: json['body'] as String?,
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
    );
  }
}

class SupportTicket {
  const SupportTicket({
    required this.id,
    this.subject,
    this.message,
    this.category,
    this.status,
    this.priority,
    this.order,
    this.createdAt,
    this.messages = const [],
  });

  final int id;
  final String? subject;
  final String? message;
  final String? category;
  final String? status;
  final String? priority;
  final int? order;
  final DateTime? createdAt;
  final List<SupportMessage> messages;

  factory SupportTicket.fromJson(Map<String, dynamic> json) {
    return SupportTicket(
      id: toInt(json['id']),
      subject: json['subject'] as String?,
      message: json['message'] as String?,
      category: json['category'] as String?,
      status: json['status'] as String?,
      priority: json['priority'] as String?,
      order: (json['order'] as num?)?.toInt(),
      createdAt: DateTime.tryParse((json['created_at'] as String?) ?? ''),
      messages: asListOfMaps(json['messages']).map(SupportMessage.fromJson).toList(),
    );
  }
}
