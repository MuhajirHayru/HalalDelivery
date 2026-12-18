import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:halal_customer/core/networking/api_client.dart';
import 'package:halal_customer/core/repositories/orders_repository.dart';
import 'package:halal_customer/core/repositories/restaurants_repository.dart';
import 'package:halal_customer/core/storage/token_storage.dart';
import 'package:halal_customer/features/feature_providers.dart';

/// Answers with canned JSON and records the requests, like a tiny server.
class _FakeServer implements HttpClientAdapter {
  _FakeServer(this.reply);
  final Map<String, dynamic> Function(RequestOptions options) reply;
  final requests = <RequestOptions>[];

  @override
  Future<ResponseBody> fetch(RequestOptions options, Stream<Uint8List>? requestStream, Future<void>? cancelFuture) async {
    requests.add(options);
    return ResponseBody.fromString(jsonEncode(reply(options)), 200, headers: {
      Headers.contentTypeHeader: [Headers.jsonContentType],
    });
  }

  @override
  void close({bool force = false}) {}
}

ApiClient _client(_FakeServer server) => ApiClient(
      dio: Dio()..httpClientAdapter = server,
      storage: InMemoryTokenStorage(),
      onSessionExpired: () async {},
    );

void main() {
  test('foods from a menu know their restaurant, so the cart can place an order', () async {
    // Shape of /restaurants/{id}/menu/: the restaurant is given once at the top.
    final server = _FakeServer((_) => {
          'restaurant': {'id': 8, 'name': 'Sample Halal Kitchen'},
          'categories': [],
          'foods': [
            {'id': 1, 'name': 'Beef Tibs', 'base_price': 250, 'effective_price': 250},
            {'id': 2, 'name': 'Shiro', 'base_price': 120, 'effective_price': 120},
          ],
        });
    final menu = await RestaurantsRepository(_client(server)).menu(8);

    expect(server.requests.single.path, endsWith('/api/v1/restaurants/8/menu/'));
    expect(menu.foods.map((f) => f.restaurantId), [8, 8]);

    final container = ProviderContainer();
    container.read(cartControllerProvider.notifier).add(menu.foods.first);
    expect(container.read(cartControllerProvider).restaurantId, 8);
  });

  test('describeLocation returns the address the map service finds', () async {
    final server = _FakeServer((_) => {
          'results': [
            {'display_name': 'Giga Construction PLC, Abiy, Addis Ababa, Ethiopia'},
          ],
        });
    final address = await OrdersRepository(_client(server)).describeLocation(9.0192, 38.7525);

    expect(address, 'Giga Construction PLC, Abiy, Addis Ababa, Ethiopia');
    final query = server.requests.single.queryParameters;
    expect(query['lat'].toString(), '9.0192');
    expect(query['lng'].toString(), '38.7525');
  });

  test('describeLocation is null when nothing is found', () async {
    final server = _FakeServer((_) => {'results': []});
    expect(await OrdersRepository(_client(server)).describeLocation(9.0, 38.7), isNull);
  });
}
