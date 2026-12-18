import 'json_helpers.dart';

/// A selectable size variant of a food item (e.g. "large").
class FoodSize {
  const FoodSize({
    required this.id,
    required this.name,
    this.description,
    this.priceAdjustment = 0,
    this.isDefault = false,
  });

  final int id;
  final String name;
  final String? description;
  final double priceAdjustment;
  final bool isDefault;

  factory FoodSize.fromJson(Map<String, dynamic> json) {
    return FoodSize(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
      description: json['description'] as String?,
      priceAdjustment: toDouble(json['price_adjustment']),
      isDefault: toBool(json['is_default']),
    );
  }
}

/// A purchasable add-on (sauce, extra, topping...).
class FoodAddon {
  const FoodAddon({
    required this.id,
    required this.name,
    this.description,
    this.price = 0,
  });

  final int id;
  final String name;
  final String? description;
  final double price;

  factory FoodAddon.fromJson(Map<String, dynamic> json) {
    return FoodAddon(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
      description: json['description'] as String?,
      price: toDouble(json['price']),
    );
  }
}

class FoodCategoryRef {
  const FoodCategoryRef({required this.id, required this.name});

  final int id;
  final String name;

  factory FoodCategoryRef.fromJson(dynamic json) {
    if (json is! Map) return const FoodCategoryRef(id: 0, name: '');
    return FoodCategoryRef(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
    );
  }
}

/// A food product as returned by the public menu endpoints.
class Food {
  const Food({
    required this.id,
    required this.name,
    required this.restaurantId,
    this.slug,
    this.shortDescription,
    this.fullDescription,
    this.category,
    this.image,
    this.basePrice = 0,
    this.discountPrice,
    this.effectivePrice = 0,
    this.isHalal = true,
    this.isVegetarian = false,
    this.isVegan = false,
    this.isSpicy = false,
    this.spiceLevel,
    this.prepTimeMinutes,
    this.calories,
    this.status = 'AVAILABLE',
    this.isFeatured = false,
    this.maxOrderQuantity = 99,
    this.sizes = const [],
    this.addons = const [],
  });

  final int id;
  final String name;
  final int restaurantId;
  final String? slug;
  final String? shortDescription;
  final String? fullDescription;
  final FoodCategoryRef? category;
  final String? image;
  final double basePrice;
  final double? discountPrice;
  final double effectivePrice;
  final bool isHalal;
  final bool isVegetarian;
  final bool isVegan;
  final bool isSpicy;
  final int? spiceLevel;
  final int? prepTimeMinutes;
  final int? calories;
  final String status;
  final bool isFeatured;
  final int maxOrderQuantity;
  final List<FoodSize> sizes;
  final List<FoodAddon> addons;

  bool get isAvailable => status == 'AVAILABLE';

  /// The unit price the customer sees before size/add-on adjustments.
  double get displayPrice => discountPrice ?? effectivePrice;

  /// [menuRestaurantId] is the restaurant the menu belongs to. The menu
  /// endpoint names the restaurant once at the top of its response, not inside
  /// every item, so without it the cart would carry restaurant 0.
  factory Food.fromJson(Map<String, dynamic> json, {int? menuRestaurantId}) {
    return Food(
      id: toInt(json['id']),
      name: (json['name'] as String?) ?? '',
      restaurantId: _restaurantId(json, menuRestaurantId),
      slug: json['slug'] as String?,
      shortDescription: json['short_description'] as String?,
      fullDescription: json['full_description'] as String?,
      category: json['category'] == null ? null : FoodCategoryRef.fromJson(json['category']),
      image: json['image'] as String?,
      basePrice: toDouble(json['base_price']),
      discountPrice: json['discount_price'] == null ? null : toDouble(json['discount_price']),
      effectivePrice: toDouble(json['effective_price']),
      isHalal: toBool(json['is_halal'], true),
      isVegetarian: toBool(json['is_vegetarian']),
      isVegan: toBool(json['is_vegan']),
      isSpicy: toBool(json['is_spicy']),
      spiceLevel: (json['spice_level'] as num?)?.toInt(),
      prepTimeMinutes: (json['prep_time_minutes'] as num?)?.toInt(),
      calories: (json['calories'] as num?)?.toInt(),
      status: (json['status'] as String?) ?? 'AVAILABLE',
      isFeatured: toBool(json['is_featured']),
      maxOrderQuantity: toInt(json['max_order_quantity'], 99),
      sizes: asListOfMaps(json['sizes']).map(FoodSize.fromJson).toList(),
      addons: asListOfMaps(json['addons']).map(FoodAddon.fromJson).toList(),
    );
  }

  /// The restaurant can arrive as an id, a nested object, `restaurant_id`,
  /// or only through the menu it belongs to.
  static int _restaurantId(Map<String, dynamic> json, int? menuRestaurantId) {
    final restaurant = json['restaurant'];
    if (restaurant is Map) return toInt(restaurant['id'], menuRestaurantId ?? 0);
    if (toInt(restaurant) > 0) return toInt(restaurant);
    return toInt(json['restaurant_id'], menuRestaurantId ?? 0);
  }
}

/// A single line in the customer's cart (local, pre-checkout state).
class CartLine {
  const CartLine({
    required this.food,
    this.quantity = 1,
    this.size,
    this.addons = const [],
    this.notes = '',
  });

  final Food food;
  final int quantity;
  final FoodSize? size;
  final List<FoodAddon> addons;
  final String notes;

  double get unitPrice =>
      food.displayPrice + (size?.priceAdjustment ?? 0) + addons.fold<double>(0, (s, a) => s + a.price);

  double get lineTotal => unitPrice * quantity;

  CartLine copyWith({int? quantity, FoodSize? size, List<FoodAddon>? addons, String? notes}) {
    return CartLine(
      food: food,
      quantity: quantity ?? this.quantity,
      size: size ?? this.size,
      addons: addons ?? this.addons,
      notes: notes ?? this.notes,
    );
  }

  /// The payload shape consumed by the backend order serializer. The backend
  /// ignores client-supplied prices and recomputes the authoritative total.
  Map<String, dynamic> toOrderItemJson() => {
        'food': food.id,
        'quantity': quantity,
        'size': size?.name ?? '',
        'addons': [for (final a in addons) a.id],
        'notes': notes,
      };

  String get key => '${food.id}:${size?.id ?? ''}:${addons.map((a) => a.id).join(',')}';
}
