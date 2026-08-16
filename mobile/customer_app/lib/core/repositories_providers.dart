import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'providers.dart';
import 'repositories/orders_repository.dart';
import 'repositories/restaurants_repository.dart';

final restaurantsRepositoryProvider = Provider<RestaurantsRepository>((ref) {
  return RestaurantsRepository(ref.watch(apiClientProvider));
});

final ordersRepositoryProvider = Provider<OrdersRepository>((ref) {
  return OrdersRepository(ref.watch(apiClientProvider));
});
