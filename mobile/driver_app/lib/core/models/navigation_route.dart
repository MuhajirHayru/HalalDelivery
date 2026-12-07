import 'package:latlong2/latlong.dart';

import 'json_helpers.dart';

class NavigationInstruction {
  const NavigationInstruction({
    required this.instruction,
    required this.distanceMeters,
    required this.durationSeconds,
    required this.shapeIndex,
  });

  final String instruction;
  final double distanceMeters;
  final double durationSeconds;
  final int shapeIndex;

  factory NavigationInstruction.fromJson(
    Map<String, dynamic> json,
    int routeLength,
  ) {
    return NavigationInstruction(
      instruction: (json['instruction'] as String?) ?? '',
      distanceMeters: toDouble(json['distance_meters']),
      durationSeconds: toDouble(json['duration_seconds']),
      shapeIndex: toInt(json['shape_index']).clamp(0, routeLength - 1).toInt(),
    );
  }
}

class NavigationRoute {
  const NavigationRoute({
    required this.coordinates,
    required this.instructions,
    required this.distanceMeters,
    required this.durationSeconds,
    required this.source,
  });

  final List<LatLng> coordinates;
  final List<NavigationInstruction> instructions;
  final double distanceMeters;
  final double durationSeconds;
  final String source;

  factory NavigationRoute.fromJson(Map<String, dynamic> json) {
    final coordinates = <LatLng>[];
    final rawCoordinates = json['coordinates'];
    if (rawCoordinates is List) {
      for (final point in rawCoordinates.whereType<List>()) {
        if (point.length < 2 || point[0] is! num || point[1] is! num) continue;
        final latitude = (point[0] as num).toDouble();
        final longitude = (point[1] as num).toDouble();
        if (latitude >= -90 &&
            latitude <= 90 &&
            longitude >= -180 &&
            longitude <= 180) {
          coordinates.add(LatLng(latitude, longitude));
        }
      }
    }

    final rawInstructions = json['instructions'];
    final instructions = <NavigationInstruction>[];
    if (rawInstructions is List && coordinates.isNotEmpty) {
      for (final item in rawInstructions.whereType<Map>()) {
        final instruction = NavigationInstruction.fromJson(
          Map<String, dynamic>.from(item),
          coordinates.length,
        );
        if (instruction.instruction.isNotEmpty) instructions.add(instruction);
      }
    }

    final distanceMeters = json['distance_meters'] is num
        ? toDouble(json['distance_meters'])
        : toDouble(json['distance']) * 1000;
    final durationSeconds = json['duration_seconds'] is num
        ? toDouble(json['duration_seconds'])
        : toDouble(json['duration']) * 60;
    return NavigationRoute(
      coordinates: List.unmodifiable(coordinates),
      instructions: List.unmodifiable(instructions),
      distanceMeters: distanceMeters,
      durationSeconds: durationSeconds,
      source: (json['source'] as String?) ?? 'unknown',
    );
  }
}
