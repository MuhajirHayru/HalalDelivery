import 'package:flutter_test/flutter_test.dart';
import 'package:halal_driver/core/models/navigation_route.dart';
import 'package:halal_driver/core/models/rider.dart';
import 'package:halal_driver/features/dispatch/rider_controller.dart';

void main() {
  group('NavigationRoute', () {
    test('parses normalized geometry, guidance and metrics', () {
      final route = NavigationRoute.fromJson({
        'coordinates': [
          [9.0, 38.7],
          [9.01, 38.71],
          [100, 38.72],
        ],
        'distance_meters': 1500,
        'duration_seconds': 240,
        'source': 'gebeta',
        'instructions': [
          {
            'instruction': 'Head east',
            'distance_meters': 100,
            'duration_seconds': 30,
            'shape_index': 0,
          },
          {
            'instruction': 'Turn right',
            'distance_meters': 200,
            'duration_seconds': 60,
            'shape_index': 50,
          },
        ],
      });

      expect(route.coordinates.length, 2);
      expect(route.distanceMeters, 1500);
      expect(route.durationSeconds, 240);
      expect(route.source, 'gebeta');
      expect(route.instructions.last.instruction, 'Turn right');
      expect(route.instructions.last.shapeIndex, 1);
    });

    test('accepts legacy metric units when normalized fields are absent', () {
      final route = NavigationRoute.fromJson({
        'coordinates': [
          [9.0, 38.7],
          [9.01, 38.71],
        ],
        'distance': 1.25,
        'duration': 3,
        'source': 'osrm',
      });

      expect(route.distanceMeters, 1250);
      expect(route.durationSeconds, 180);
      expect(route.instructions, isEmpty);
    });
  });

  test('delivery destination switches to the customer after pickup', () {
    final delivery = DeliveryRequest.fromJson({
      'id': 42,
      'status': DeliveryStatus.accepted,
      'restaurant': {
        'name': 'Restaurant',
        'address': 'Bole',
        'latitude': 9.0,
        'longitude': 38.7,
      },
      'customer': {
        'name': 'Customer',
        'address': 'Kirkos',
        'latitude': 9.1,
        'longitude': 38.8,
      },
      'delivery_notes': 'Call on arrival',
      'dropoff_instructions': 'Use the side entrance',
    });

    expect(delivery.destination.name, 'Restaurant');
    final customerDestination = delivery
        .copyWithStatus(DeliveryStatus.pickedUp)
        .destination;
    expect(customerDestination.name, 'Customer');
    expect(customerDestination.latitude, 9.1);
    expect(customerDestination.notes, 'Call on arrival\nUse the side entrance');
  });

  test('missing destination coordinates are not replaced with defaults', () {
    final delivery = DeliveryRequest.fromJson({
      'id': 7,
      'status': DeliveryStatus.pickedUp,
      'customer': {'name': 'Customer', 'address': 'Unmapped street'},
    });

    expect(delivery.destination.hasCoordinates, isFalse);
    expect(delivery.destination.address, 'Unmapped street');
  });

  test('old server location timestamps are marked stale', () {
    final stale = RiderStatusState(
      status: 'online',
      lastLocationUpdatedAt: DateTime.now().subtract(
        const Duration(minutes: 2),
      ),
    );
    final fresh = RiderStatusState(
      status: 'online',
      lastLocationUpdatedAt: DateTime.now(),
    );

    expect(stale.isLocationStale, isTrue);
    expect(fresh.isLocationStale, isFalse);
  });
}
