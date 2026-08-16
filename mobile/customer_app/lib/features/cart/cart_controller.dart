import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/models/food.dart';

class CartState {
  const CartState({this.lines = const [], this.restaurantId, this.restaurantName});

  final List<CartLine> lines;
  final int? restaurantId;
  final String? restaurantName;

  int get count => lines.fold<int>(0, (s, l) => s + l.quantity);
  double get subtotal => lines.fold<double>(0, (s, l) => s + l.lineTotal);
  bool get isEmpty => lines.isEmpty;

  CartState copyWith({List<CartLine>? lines, int? restaurantId, String? restaurantName}) {
    return CartState(
      lines: lines ?? this.lines,
      restaurantId: restaurantId ?? this.restaurantId,
      restaurantName: restaurantName ?? this.restaurantName,
    );
  }
}

/// Local cart state. Prices shown are a *preview* — the backend recomputes the
/// authoritative totals when the order is placed.
class CartController extends Notifier<CartState> {
  @override
  CartState build() => const CartState();

  void _ensureRestaurant(CartLine line) {
    final current = state;
    if (current.restaurantId != null && current.restaurantId != line.food.restaurantId) {
      throw StateError('Cart already contains items from another restaurant.');
    }
    if (current.restaurantId == null) {
      state = current.copyWith(restaurantId: line.food.restaurantId);
    }
  }

  void add(Food food, {FoodSize? size, List<FoodAddon> addons = const [], int quantity = 1}) {
    final line = CartLine(food: food, quantity: quantity, size: size, addons: addons);
    _ensureRestaurant(line);

    final lines = [...state.lines];
    final index = lines.indexWhere((l) => l.key == line.key);
    if (index >= 0) {
      final existing = lines[index];
      final capped = (existing.quantity + quantity).clamp(1, food.maxOrderQuantity);
      lines[index] = existing.copyWith(quantity: capped);
    } else {
      lines.add(line);
    }
    state = state.copyWith(lines: lines);
  }

  void setQuantity(String key, int quantity) {
    final lines = [...state.lines];
    final index = lines.indexWhere((l) => l.key == key);
    if (index < 0) return;
    final line = lines[index];
    if (quantity <= 0) {
      lines.removeAt(index);
    } else {
      lines[index] = line.copyWith(quantity: quantity.clamp(1, line.food.maxOrderQuantity));
    }
    state = state.copyWith(lines: lines);
  }

  void remove(String key) {
    state = state.copyWith(lines: state.lines.where((l) => l.key != key).toList());
  }

  void clear() => state = const CartState();
}
