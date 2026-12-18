import 'package:flutter_test/flutter_test.dart';

import 'package:halal_customer/core/models/food.dart';

void main() {
  group('Food restaurant id', () {
    test('falls back to the restaurant of the menu (the menu has none per item)', () {
      final food = Food.fromJson({'id': 5, 'name': 'Shiro'}, menuRestaurantId: 8);
      expect(food.restaurantId, 8);
    });

    test('reads a nested restaurant object', () {
      final food = Food.fromJson({'id': 5, 'name': 'Shiro', 'restaurant': {'id': 3, 'name': 'Kitchen'}});
      expect(food.restaurantId, 3);
    });

    test('reads a plain restaurant id', () {
      final food = Food.fromJson({'id': 5, 'name': 'Shiro', 'restaurant': 12});
      expect(food.restaurantId, 12);
    });

    test('an item on its own has no restaurant', () {
      final food = Food.fromJson({'id': 5, 'name': 'Shiro'});
      expect(food.restaurantId, 0);
    });
  });
}
