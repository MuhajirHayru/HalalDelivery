import '../models/json_helpers.dart';
import '../models/restaurant.dart';
import '../models/food.dart';
import '../networking/api_client.dart';

class RestaurantMenu {
  const RestaurantMenu({required this.restaurant, required this.foods, required this.categories});

  final Restaurant restaurant;
  final List<Food> foods;

  /// Categories from `/restaurants/{id}/menu/`.
  final List<({int id, String name})> categories;
}

class RestaurantsRepository {
  RestaurantsRepository(this._api);

  final ApiClient _api;

  /// Public list of approved, order-accepting restaurants.
  Future<List<Restaurant>> restaurants({
    String? cityId,
    String? search,
    String? cuisine,
    double? minRating,
  }) async {
    final response = await _api.get('/restaurants/', query: {
      if (cityId != null && cityId.isNotEmpty) 'city_id': cityId,
      if (search != null && search.isNotEmpty) 'search': search,
      if (cuisine != null && cuisine.isNotEmpty) 'cuisine': cuisine,
      if (minRating != null) 'rating': minRating.toString(),
    });
    final raw = response.data as List?;
    return [
      for (final item in raw ?? const []) Restaurant.fromJson(Map<String, dynamic>.from(item as Map)),
    ];
  }

  Future<Restaurant> restaurant(int id) async {
    final response = await _api.get('/restaurants/$id/');
    return Restaurant.fromJson(response.data as Map<String, dynamic>);
  }

  Future<RestaurantMenu> menu(int restaurantId) async {
    final response = await _api.get('/restaurants/$restaurantId/menu/');
    final data = response.data as Map<String, dynamic>;
    final categoriesRaw = data['categories'] as List? ?? const [];
    final restaurantJson = data['restaurant'];
    // The menu names its restaurant once at the top; hand it to every item so
    // the cart knows which restaurant is being ordered from.
    final menuRestaurantId = restaurantJson is Map ? toInt(restaurantJson['id'], restaurantId) : restaurantId;
    return RestaurantMenu(
      restaurant: Restaurant.fromJson(Map<String, dynamic>.from(restaurantJson as Map)),
      foods: [
        for (final item in asListOfMaps(data['foods'])) Food.fromJson(item, menuRestaurantId: menuRestaurantId),
      ],
      categories: [
        for (final c in categoriesRaw)
          (id: toInt((c as Map)['id']), name: (c['name'] as String?) ?? ''),
      ],
    );
  }

  Future<List<Favorite>> favorites() async {
    final response = await _api.get('/favorites/');
    final raw = response.data as List?;
    return [for (final item in raw ?? const []) Favorite.fromJson(Map<String, dynamic>.from(item as Map))];
  }

  Future<void> addFavorite(int restaurantId) async {
    await _api.post('/favorites/add/', body: {'restaurant_id': restaurantId});
  }

  Future<void> removeFavorite(int restaurantId) async {
    await _api.delete('/favorites/$restaurantId/remove/');
  }
}
