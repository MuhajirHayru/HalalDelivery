import 'json_helpers.dart';

class Restaurant {
  const Restaurant({
    required this.id,
    required this.name,
    this.slug,
    this.brandName,
    this.description,
    this.logo,
    this.coverImage,
    this.cuisineTypes = const [],
    this.phone,
    this.email,
    this.rating = 0,
    this.reviewCount = 0,
    this.isVerified = false,
    this.halalCertified = false,
    this.street,
    this.city,
    this.zone,
    this.latitude,
    this.longitude,
    this.deliveryRadiusKm,
    this.deliveryFee,
    this.minimumOrder,
    this.estimatedPrepTime,
    this.isOpenNow = false,
    this.acceptsOrders = false,
    this.status,
    this.isActive = false,
  });

  final int id;
  final String name;
  final String? slug;
  final String? brandName;
  final String? description;
  final String? logo;
  final String? coverImage;
  final List<String> cuisineTypes;
  final String? phone;
  final String? email;
  final double rating;
  final int reviewCount;
  final bool isVerified;
  final bool halalCertified;
  final String? street;
  final String? city;
  final String? zone;
  final double? latitude;
  final double? longitude;
  final double? deliveryRadiusKm;
  final double? deliveryFee;
  final double? minimumOrder;
  final int? estimatedPrepTime;
  final bool isOpenNow;
  final bool acceptsOrders;
  final String? status;
  final bool isActive;

  String get cuisineLabel => cuisineTypes.isNotEmpty ? cuisineTypes.join(', ') : (brandName ?? '');

  /// Backend may return a list, a single string, or nothing.
  static List<String> parseCuisineTypes(dynamic value) {
    if (value is List) return value.whereType<String>().toList();
    if (value is String && value.trim().isNotEmpty) return [value.trim()];
    return const [];
  }

  factory Restaurant.fromJson(Map<String, dynamic> json) {
    return Restaurant(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
      slug: json['slug'] as String?,
      brandName: json['brand_name'] as String?,
      description: json['description'] as String?,
      logo: json['logo'] as String?,
      coverImage: json['cover_image'] as String?,
      cuisineTypes: parseCuisineTypes(json['cuisine_types']),
      phone: json['phone'] as String?,
      email: json['email'] as String?,
      rating: toDouble(json['rating']),
      reviewCount: toInt(json['review_count']),
      isVerified: toBool(json['is_verified']),
      halalCertified: toBool(json['halal_certified']),
      street: json['street'] as String?,
      city: json['city'] as String?,
      zone: json['zone'] as String?,
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
      deliveryRadiusKm: toDouble(json['delivery_radius_km']),
      deliveryFee: toDouble(json['delivery_fee']),
      minimumOrder: toDouble(json['minimum_order']),
      estimatedPrepTime: toInt(json['estimated_prep_time'], 30),
      isOpenNow: toBool(json['is_open_now']),
      acceptsOrders: toBool(json['accepts_orders']),
      status: json['status'] as String?,
      isActive: toBool(json['is_active']),
    );
  }
}

/// A favorite-restaurant entry returned by `/favorites/`.
class Favorite {
  const Favorite({
    required this.id,
    required this.name,
    this.image,
    this.cuisine,
    this.rating = 0,
    this.deliveryTime,
    this.isOpen = false,
  });

  final int id;
  final String name;
  final String? image;
  final String? cuisine;
  final double rating;
  final int? deliveryTime;
  final bool isOpen;

  factory Favorite.fromJson(Map<String, dynamic> json) {
    return Favorite(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
      image: json['image'] as String?,
      cuisine: json['cuisine'] as String?,
      rating: toDouble(json['rating']),
      deliveryTime: (json['deliveryTime'] as num?)?.toInt(),
      isOpen: toBool(json['is_open']),
    );
  }
}
