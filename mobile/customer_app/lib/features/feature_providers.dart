import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/models/misc_models.dart';
import '../core/models/order.dart';
import '../core/models/restaurant.dart';
import '../core/repositories/restaurants_repository.dart';
import '../core/repositories_providers.dart';
import 'cart/cart_controller.dart';

final cartControllerProvider = NotifierProvider<CartController, CartState>(CartController.new);

/// Searchable list of restaurants on the home feed.
final restaurantsProvider = FutureProvider.autoDispose.family<List<Restaurant>, String>((ref, search) async {
  final query = search.trim();
  return ref.watch(restaurantsRepositoryProvider).restaurants(search: query.isEmpty ? null : query);
});

/// Menu bundle (restaurant + foods + categories) for a single restaurant.
final restaurantMenuProvider = FutureProvider.autoDispose.family<RestaurantMenu, int>((ref, id) async {
  return ref.watch(restaurantsRepositoryProvider).menu(id);
});

/// The customer's saved favorite restaurants.
final favoritesProvider = FutureProvider.autoDispose<List<Favorite>>((ref) async {
  return ref.watch(restaurantsRepositoryProvider).favorites();
});

/// The customer's orders, newest first.
final ordersProvider = FutureProvider.autoDispose<List<Order>>((ref) async {
  return ref.watch(ordersRepositoryProvider).orders();
});

/// Detail of a single order (used by details + tracking pages).
final orderProvider = FutureProvider.autoDispose.family<Order, int>((ref, id) async {
  return ref.watch(ordersRepositoryProvider).order(id);
});

/// The customer's saved delivery addresses.
final addressesProvider = FutureProvider.autoDispose<List<Address>>((ref) async {
  return ref.watch(ordersRepositoryProvider).addresses();
});

/// The customer's notifications.
final notificationsProvider = FutureProvider.autoDispose<List<AppNotification>>((ref) async {
  return ref.watch(ordersRepositoryProvider).notifications();
});

/// The customer's support tickets.
final ticketsProvider = FutureProvider.autoDispose<List<SupportTicket>>((ref) async {
  return ref.watch(ordersRepositoryProvider).tickets();
});

/// A single support ticket with its conversation.
final ticketProvider = FutureProvider.autoDispose.family<SupportTicket, int>((ref, id) async {
  return ref.watch(ordersRepositoryProvider).ticket(id);
});
