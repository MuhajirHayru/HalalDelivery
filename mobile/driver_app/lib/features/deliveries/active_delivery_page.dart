import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:intl/intl.dart';
import 'package:image_picker/image_picker.dart';
import 'package:latlong2/latlong.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/config/app_config.dart';
import '../../core/models/navigation_route.dart';
import '../../core/models/rider.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../dispatch/rider_controller.dart';
import '../feature_providers.dart';

class ActiveDeliveryPage extends ConsumerStatefulWidget {
  const ActiveDeliveryPage({super.key, required this.deliveryId, this.initial});

  final int deliveryId;
  final DeliveryRequest? initial;

  @override
  ConsumerState<ActiveDeliveryPage> createState() => _ActiveDeliveryPageState();
}

class _ActiveDeliveryPageState extends ConsumerState<ActiveDeliveryPage> {
  late DeliveryRequest _delivery;
  bool _busy = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _delivery = widget.initial ?? const DeliveryRequest(id: 0);
  }

  Future<void> _advance(String nextStatus) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final repo = ref.read(riderRepositoryProvider);
      final updated = await repo.updateStatus(_delivery.id, nextStatus);
      setState(
        () => _delivery = _delivery.copyWithStatus(
          updated.isEmpty ? nextStatus : updated,
        ),
      );
      ref.invalidate(deliveriesProvider);
    } catch (e) {
      setState(() => _error = '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _accept() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ref.read(riderRepositoryProvider).accept(_delivery.id);
      setState(
        () => _delivery = _delivery.copyWithStatus(DeliveryStatus.accepted),
      );
      ref.invalidate(deliveryRequestsProvider);
    } catch (e) {
      setState(() => _error = '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _markDelivered() async {
    String? photoPath;
    String? notes;
    final result = await showModalBottomSheet<({String? photo, String notes})>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (_) => _ProofSheet(
        onPhotoPicked: (p) => photoPath = p,
        onNotes: (n) => notes = n,
      ),
    );
    if (result == null) return;
    photoPath = result.photo;
    notes = result.notes;
    if ((photoPath?.isEmpty ?? true) && (notes?.isEmpty ?? true)) {
      notes = 'Delivered to customer.';
    }

    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ref
          .read(riderRepositoryProvider)
          .submitProof(
            deliveryId: _delivery.id,
            photoPath: photoPath,
            notes: notes,
          );
      setState(
        () => _delivery = _delivery.copyWithStatus(DeliveryStatus.delivered),
      );
      ref.invalidate(deliveriesProvider);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Delivery completed. Payment will be credited.'),
          ),
        );
      }
    } catch (e) {
      setState(() => _error = 'Could not mark delivered: $e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final status = _delivery.status ?? DeliveryStatus.assigned;

    return Scaffold(
      appBar: AppBar(
        title: Text('Delivery #${_delivery.orderNumber ?? _delivery.id}'),
      ),
      body: _delivery.id == 0 && widget.initial == null
          ? const Center(
              child: Text(
                'Delivery not found.',
                style: TextStyle(color: Colors.grey),
              ),
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                _DeliveryMap(delivery: _delivery),
                const SizedBox(height: 16),
                _StatusStepper(status: status),
                if (_error != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 12),
                    child: Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: const Color(0xFFFDE7E7),
                        borderRadius: BorderRadius.circular(10),
                      ),
                      child: Text(
                        _error!,
                        style: const TextStyle(
                          color: Color(0xFFC62828),
                          fontSize: 13,
                        ),
                      ),
                    ),
                  ),
                const SizedBox(height: 16),
                _EarningsCard(delivery: _delivery),
                const SizedBox(height: 16),
                _EndpointCard(
                  title: 'PICKUP',
                  icon: Icons.storefront,
                  color: const Color(0xFF2E5E9E),
                  name: _delivery.restaurant.name,
                  address:
                      _delivery.restaurant.address ??
                      _delivery.pickupLocation.address,
                  phone: _delivery.restaurant.phone,
                  latitude: _delivery.restaurant.hasCoordinates
                      ? _delivery.restaurant.latitude
                      : _delivery.pickupLocation.latitude,
                  longitude: _delivery.restaurant.hasCoordinates
                      ? _delivery.restaurant.longitude
                      : _delivery.pickupLocation.longitude,
                  notes: _delivery.pickupInstructions,
                ),
                const SizedBox(height: 12),
                _EndpointCard(
                  title: 'DROPOFF',
                  icon: Icons.home,
                  color: const Color(0xFFC9A227),
                  name: _delivery.customer.name,
                  address:
                      _delivery.customer.address ??
                      _delivery.dropoffLocation.address,
                  phone: _delivery.customer.phone,
                  latitude: _delivery.customer.hasCoordinates
                      ? _delivery.customer.latitude
                      : _delivery.dropoffLocation.latitude,
                  longitude: _delivery.customer.hasCoordinates
                      ? _delivery.customer.longitude
                      : _delivery.dropoffLocation.longitude,
                  notes: [
                    _delivery.deliveryNotes,
                    _delivery.dropoffInstructions,
                  ].where((note) => note.trim().isNotEmpty).join('\n'),
                ),
                const SizedBox(height: 20),
                _ActionButtons(
                  status: status,
                  busy: _busy,
                  onAccept: _accept,
                  onAdvance: _advance,
                  onDeliver: _markDelivered,
                ),
                const SizedBox(height: 24),
              ],
            ),
    );
  }
}

class _DeliveryMap extends ConsumerStatefulWidget {
  const _DeliveryMap({required this.delivery});
  final DeliveryRequest delivery;

  @override
  ConsumerState<_DeliveryMap> createState() => _DeliveryMapState();
}

class _DeliveryMapState extends ConsumerState<_DeliveryMap> {
  final MapController _mapController = MapController();
  final FlutterTts _tts = FlutterTts();
  final Distance _distance = const Distance();
  Timer? _freshnessTimer;
  LatLng? _driver;
  NavigationRoute? _route;
  LatLng? _routeOrigin;
  double? _accuracy;
  String? _directionsError;
  String? _voiceError;
  bool _loadingDirections = false;
  bool _mapReady = false;
  bool _navigationActive = false;
  bool _voiceEnabled = true;
  bool _voiceReady = false;
  bool _gpsWasStale = true;
  bool _serverLocationWasStale = true;
  String? _announcedCurrentInstruction;
  String? _announcedApproachInstruction;

  @override
  void initState() {
    super.initState();
    unawaited(_configureVoice());
    _freshnessTimer = Timer.periodic(const Duration(seconds: 10), (_) {
      if (!mounted) return;
      final status = ref.read(riderStatusControllerProvider);
      final stale = status.isGpsFixStale;
      final serverStale = status.isLocationStale;
      if (stale == _gpsWasStale && serverStale == _serverLocationWasStale) {
        return;
      }
      _gpsWasStale = stale;
      _serverLocationWasStale = serverStale;
      setState(() {
        if (stale) {
          _route = null;
          _routeOrigin = null;
          _directionsError =
              'GPS signal is stale. Directions are paused until a fresh fix arrives.';
        }
      });
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final status = ref.read(riderStatusControllerProvider);
      if (status.position != null) _onPositionUpdate(status);
    });
  }

  @override
  void didUpdateWidget(covariant _DeliveryMap oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.delivery.status != widget.delivery.status) {
      _route = null;
      _routeOrigin = null;
      _announcedCurrentInstruction = null;
      _announcedApproachInstruction = null;
      final status = ref.read(riderStatusControllerProvider);
      if (status.position != null && !status.isGpsFixStale) {
        unawaited(
          _loadRoute(
            LatLng(status.position!.latitude, status.position!.longitude),
          ),
        );
      } else {
        setState(
          () => _directionsError =
              'Waiting for a fresh GPS fix to route to the next destination.',
        );
      }
    }
  }

  @override
  void dispose() {
    _freshnessTimer?.cancel();
    unawaited(_tts.stop());
    super.dispose();
  }

  Future<void> _configureVoice() async {
    try {
      await _tts.setLanguage('en-US');
      await _tts.setSpeechRate(0.48);
      if (mounted) {
        setState(() => _voiceReady = true);
        unawaited(_announceCurrentInstruction());
      }
    } catch (e) {
      if (mounted) {
        setState(() => _voiceError = 'Voice guidance is unavailable: $e');
      }
    }
  }

  void _onPositionUpdate(RiderStatusState status) {
    final position = status.position;
    if (position == null) return;
    final driverPosition = LatLng(position.latitude, position.longitude);
    setState(() {
      _driver = driverPosition;
      _accuracy = position.accuracy;
    });
    if (_navigationActive && _mapReady) {
      _mapController.move(driverPosition, _mapController.camera.zoom);
    }
    if (status.isGpsFixStale) {
      _gpsWasStale = true;
      setState(() {
        _route = null;
        _routeOrigin = null;
        _directionsError =
            'GPS signal is stale. Directions are paused until a fresh fix arrives.';
      });
      return;
    }
    _gpsWasStale = false;
    if (_route == null) {
      unawaited(_loadRoute(driverPosition));
      return;
    }
    if (_distanceFromRoute(driverPosition) > 60) {
      unawaited(_loadRoute(driverPosition));
      return;
    }
    unawaited(_announceCurrentInstruction());
  }

  Future<void> _loadRoute(LatLng origin) async {
    if (_loadingDirections) return;
    final destination = widget.delivery.destination;
    if (!destination.hasCoordinates) {
      setState(() {
        _route = null;
        _routeOrigin = null;
        _directionsError =
            'The destination has no valid coordinates. Check the address or open it in Maps.';
      });
      return;
    }

    setState(() {
      _loadingDirections = true;
      _directionsError = null;
      _route = null;
      _routeOrigin = null;
      _announcedCurrentInstruction = null;
      _announcedApproachInstruction = null;
    });
    try {
      final route = await ref
          .read(riderRepositoryProvider)
          .directions(
            originLatitude: origin.latitude,
            originLongitude: origin.longitude,
            destinationLatitude: destination.latitude!,
            destinationLongitude: destination.longitude!,
          );
      if (route.coordinates.length < 2) {
        throw StateError('The provider returned no usable route geometry.');
      }
      if (!mounted) return;
      setState(() {
        _route = route;
        _routeOrigin = origin;
      });
      if (_mapReady && !_navigationActive) _mapController.move(origin, 15);
      unawaited(_announceCurrentInstruction());
    } catch (e) {
      if (mounted) {
        setState(() {
          _route = null;
          _routeOrigin = null;
          _directionsError = 'Could not update directions: $e';
        });
      }
    } finally {
      if (mounted) setState(() => _loadingDirections = false);
    }
  }

  double _distanceFromRoute(LatLng point) {
    return _nearestRouteProgress(point).$1;
  }

  int _nearestRouteIndex() {
    return _nearestRouteProgress(_driver).$2;
  }

  (double, int) _nearestRouteProgress(LatLng? point) {
    final points = _route?.coordinates;
    if (points == null || points.isEmpty || point == null) {
      return (double.infinity, 0);
    }
    var closestIndex = 0;
    var closestDistance = double.infinity;
    for (var index = 0; index < points.length - 1; index++) {
      final start = points[index];
      final end = points[index + 1];
      final latitudeScale = 110540.0;
      final longitudeScale = math
          .max(1.0, 111320.0 * math.cos(point.latitude * math.pi / 180))
          .toDouble();
      final segmentX = (end.longitude - start.longitude) * longitudeScale;
      final segmentY = (end.latitude - start.latitude) * latitudeScale;
      final pointX = (point.longitude - start.longitude) * longitudeScale;
      final pointY = (point.latitude - start.latitude) * latitudeScale;
      final segmentLengthSquared = segmentX * segmentX + segmentY * segmentY;
      final fraction = segmentLengthSquared == 0
          ? 0.0
          : ((pointX * segmentX + pointY * segmentY) / segmentLengthSquared)
                .clamp(0.0, 1.0)
                .toDouble();
      final nearest = LatLng(
        start.latitude + (end.latitude - start.latitude) * fraction,
        start.longitude + (end.longitude - start.longitude) * fraction,
      );
      final distance = _distance.as(LengthUnit.Meter, point, nearest);
      if (distance < closestDistance) {
        closestIndex = fraction < 0.5 ? index : index + 1;
        closestDistance = distance;
      }
    }
    return (closestDistance, closestIndex);
  }

  int _currentInstructionIndex() {
    final instructions =
        _route?.instructions ?? const <NavigationInstruction>[];
    if (instructions.isEmpty) return -1;
    final routeIndex = _nearestRouteIndex();
    var current = 0;
    for (var index = 0; index < instructions.length; index++) {
      if (instructions[index].shapeIndex <= routeIndex) {
        current = index;
      } else {
        break;
      }
    }
    return current;
  }

  double _distanceToInstruction(NavigationInstruction instruction) {
    final points = _route?.coordinates;
    if (points == null || points.isEmpty || _driver == null) return 0;
    final start = _nearestRouteIndex();
    final end = instruction.shapeIndex.clamp(start, points.length - 1).toInt();
    var meters = _distance.as(LengthUnit.Meter, _driver!, points[start]);
    for (var index = start; index < end; index++) {
      meters += _distance.as(
        LengthUnit.Meter,
        points[index],
        points[index + 1],
      );
    }
    return meters;
  }

  double _remainingDistance() {
    final points = _route?.coordinates;
    if (points == null || points.isEmpty || _driver == null) return 0;
    final start = _nearestRouteIndex();
    var meters = _distance.as(LengthUnit.Meter, _driver!, points[start]);
    for (var index = start; index < points.length - 1; index++) {
      meters += _distance.as(
        LengthUnit.Meter,
        points[index],
        points[index + 1],
      );
    }
    return meters;
  }

  Future<void> _announceCurrentInstruction() async {
    if (!_navigationActive || !_voiceEnabled || !_voiceReady) return;
    final instructions =
        _route?.instructions ?? const <NavigationInstruction>[];
    final currentIndex = _currentInstructionIndex();
    if (currentIndex < 0 || currentIndex >= instructions.length) return;
    final instruction = instructions[currentIndex];
    final routeKey = '${_routeOrigin?.latitude}:${_routeOrigin?.longitude}';
    final currentKey =
        '$routeKey:${instruction.shapeIndex}:${instruction.instruction}';
    if (_announcedCurrentInstruction != currentKey) {
      _announcedCurrentInstruction = currentKey;
      await _speak(instruction.instruction);
      return;
    }
    if (currentIndex + 1 >= instructions.length) return;
    final nextInstruction = instructions[currentIndex + 1];
    final metersToNext = _distanceToInstruction(nextInstruction);
    final approachKey = '$routeKey:${nextInstruction.shapeIndex}:approach';
    if (metersToNext > 300 || _announcedApproachInstruction == approachKey) {
      return;
    }
    _announcedApproachInstruction = approachKey;
    final announcement = ((metersToNext / 50).round() * 50)
        .clamp(50, 300)
        .toInt();
    await _speak('In $announcement meters, ${nextInstruction.instruction}');
  }

  Future<void> _speak(String text) async {
    try {
      await _tts.speak(text);
    } catch (e) {
      if (mounted) {
        setState(() => _voiceError = 'Could not play voice guidance: $e');
      }
    }
  }

  Future<void> _startNavigation() async {
    if (_route == null || _route!.instructions.isEmpty) {
      await _openExternalNavigation();
      return;
    }
    setState(() {
      _navigationActive = true;
      _announcedCurrentInstruction = null;
      _announcedApproachInstruction = null;
    });
    if (_driver != null && _mapReady) _mapController.move(_driver!, 16);
    await _announceCurrentInstruction();
  }

  Future<void> _toggleVoice() async {
    setState(() => _voiceEnabled = !_voiceEnabled);
    if (!_voiceEnabled) {
      await _tts.stop();
    } else {
      _announcedCurrentInstruction = null;
      _announcedApproachInstruction = null;
      await _announceCurrentInstruction();
    }
  }

  Future<void> _openExternalNavigation() async {
    final destination = widget.delivery.destination;
    final query = destination.hasCoordinates
        ? '${destination.latitude},${destination.longitude}'
        : (destination.address ?? '').trim();
    if (query.isEmpty) {
      setState(
        () => _directionsError =
            'No destination coordinates or address are available.',
      );
      return;
    }
    final uri = Uri.https('www.google.com', '/maps/dir/', {
      'api': '1',
      'destination': query,
      'travelmode': 'driving',
      'dir_action': 'navigate',
    });
    try {
      final opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
      if (!opened && mounted) {
        setState(
          () => _directionsError =
              'No external navigation app could open this destination.',
        );
      }
    } catch (e) {
      if (mounted) {
        setState(
          () => _directionsError = 'Could not open external navigation: $e',
        );
      }
    }
  }

  String _formatDistance(double meters) => meters >= 1000
      ? '${(meters / 1000).toStringAsFixed(1)} km'
      : '${meters.round()} m';

  String _formatDuration(double seconds) {
    final minutes = (seconds / 60).ceil();
    return minutes < 1 ? 'Less than 1 min' : '$minutes min';
  }

  @override
  Widget build(BuildContext context) {
    final delivery = widget.delivery;
    final status = ref.watch(riderStatusControllerProvider);
    ref.listen<RiderStatusState>(riderStatusControllerProvider, (
      previous,
      next,
    ) {
      if (next.lastGpsFixAt != previous?.lastGpsFixAt &&
          next.position != null) {
        _onPositionUpdate(next);
      }
    });
    final pickupEndpoint = delivery.restaurant.hasCoordinates
        ? delivery.restaurant
        : delivery.pickupLocation;
    final dropoffEndpoint = delivery.customer.hasCoordinates
        ? delivery.customer
        : delivery.dropoffLocation;
    final pickup = pickupEndpoint.hasCoordinates
        ? LatLng(pickupEndpoint.latitude!, pickupEndpoint.longitude!)
        : null;
    final dropoff = dropoffEndpoint.hasCoordinates
        ? LatLng(dropoffEndpoint.latitude!, dropoffEndpoint.longitude!)
        : null;
    final gpsFresh = !status.isGpsFixStale && _driver != null;
    final center = gpsFresh ? _driver : pickup ?? dropoff;
    final route = gpsFresh ? _route : null;
    final currentIndex = _currentInstructionIndex();
    final instructions = route?.instructions ?? const <NavigationInstruction>[];
    final currentInstruction =
        currentIndex >= 0 && currentIndex < instructions.length
        ? instructions[currentIndex]
        : null;
    final nextInstruction =
        currentIndex >= 0 && currentIndex + 1 < instructions.length
        ? instructions[currentIndex + 1]
        : null;
    final remainingMeters = route == null ? 0.0 : _remainingDistance();
    final remainingRatio = route == null || route.distanceMeters <= 0
        ? 0.0
        : (remainingMeters / route.distanceMeters).clamp(0.0, 1.0).toDouble();
    final remainingSeconds = route == null || route.distanceMeters <= 0
        ? 0.0
        : route.durationSeconds * remainingRatio;
    final mapHeight = (MediaQuery.sizeOf(context).height * 0.4)
        .clamp(280.0, 420.0)
        .toDouble();
    final destination = delivery.destination;

    if (center == null) {
      return Container(
        height: 190,
        alignment: Alignment.center,
        decoration: BoxDecoration(
          color: const Color(0xFFF0F2EF),
          borderRadius: BorderRadius.circular(16),
        ),
        child: const Padding(
          padding: EdgeInsets.all(20),
          child: Text(
            'Map unavailable: driver and delivery coordinates are missing.',
            textAlign: TextAlign.center,
            style: TextStyle(color: Colors.grey),
          ),
        ),
      );
    }

    return ClipRRect(
      borderRadius: BorderRadius.circular(16),
      child: SizedBox(
        height: mapHeight,
        child: Stack(
          children: [
            FlutterMap(
              options: MapOptions(
                initialCenter: center,
                initialZoom: 13,
                onMapReady: () {
                  if (mounted) setState(() => _mapReady = true);
                  if (_driver != null) _mapController.move(_driver!, 15);
                },
                interactionOptions: const InteractionOptions(
                  flags: InteractiveFlag.all & ~InteractiveFlag.rotate,
                ),
              ),
              mapController: _mapController,
              children: [
                TileLayer(urlTemplate: AppConfig.mapTileUrl, maxZoom: 18),
                const RichAttributionWidget(
                  attributions: [TextSourceAttribution('Gebeta Maps')],
                ),
                if (route != null)
                  PolylineLayer(
                    polylines: [
                      Polyline(
                        points: route.coordinates,
                        strokeWidth: 5,
                        color: AppTheme.brandGreen,
                      ),
                    ],
                  ),
                MarkerLayer(
                  markers: [
                    if (pickup != null)
                      Marker(
                        point: pickup,
                        width: 34,
                        height: 34,
                        child: const Icon(
                          Icons.storefront,
                          color: Color(0xFF2E5E9E),
                          size: 30,
                        ),
                      ),
                    if (dropoff != null)
                      Marker(
                        point: dropoff,
                        width: 34,
                        height: 34,
                        child: const Icon(
                          Icons.home,
                          color: Color(0xFFC9A227),
                          size: 28,
                        ),
                      ),
                    if (gpsFresh)
                      Marker(
                        point: _driver!,
                        width: 40,
                        height: 40,
                        child: const Icon(
                          Icons.delivery_dining,
                          color: AppTheme.brandGreen,
                          size: 36,
                        ),
                      ),
                  ],
                ),
              ],
            ),
            Positioned(
              top: 8,
              right: 8,
              child: Column(
                children: [
                  IconButton.filled(
                    tooltip: _voiceEnabled
                        ? 'Mute voice guidance'
                        : 'Enable voice guidance',
                    onPressed: _toggleVoice,
                    icon: Icon(
                      _voiceEnabled ? Icons.volume_up : Icons.volume_off,
                    ),
                  ),
                  IconButton.filled(
                    tooltip: 'Recenter on my location',
                    onPressed: gpsFresh && _mapReady
                        ? () => _mapController.move(_driver!, 16)
                        : null,
                    icon: const Icon(Icons.my_location),
                  ),
                  IconButton.filled(
                    tooltip: 'Zoom in',
                    onPressed: _mapReady
                        ? () => _mapController.move(
                            _mapController.camera.center,
                            _mapController.camera.zoom + 1,
                          )
                        : null,
                    icon: const Icon(Icons.add),
                  ),
                  IconButton.filled(
                    tooltip: 'Zoom out',
                    onPressed: _mapReady
                        ? () => _mapController.move(
                            _mapController.camera.center,
                            _mapController.camera.zoom - 1,
                          )
                        : null,
                    icon: const Icon(Icons.remove),
                  ),
                ],
              ),
            ),
            Positioned(
              top: 8,
              left: 8,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  color: Colors.white.withValues(alpha: 0.94),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 8,
                    vertical: 6,
                  ),
                  child: Text(
                    route == null
                        ? destination.name ?? 'Delivery route'
                        : '${route.source.toUpperCase()} route',
                    style: const TextStyle(
                      fontWeight: FontWeight.w700,
                      fontSize: 11,
                    ),
                  ),
                ),
              ),
            ),
            Positioned(
              left: 0,
              right: 0,
              bottom: 0,
              child: Container(
                padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
                color: Colors.white.withValues(alpha: 0.96),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      destination.name ?? 'Delivery destination',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(fontWeight: FontWeight.w800),
                    ),
                    if (route != null)
                      Text(
                        '${_formatDistance(remainingMeters)} remaining · ${_formatDuration(remainingSeconds)} · ETA ${DateFormat('h:mm a').format(DateTime.now().add(Duration(seconds: remainingSeconds.round())))}',
                        style: const TextStyle(
                          fontSize: 12,
                          color: Colors.black87,
                        ),
                      ),
                    if (currentInstruction != null)
                      Text(
                        currentInstruction.instruction,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    if (nextInstruction != null)
                      Text(
                        'Next: ${nextInstruction.instruction} in ${_formatDistance(_distanceToInstruction(nextInstruction))}',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          fontSize: 11,
                          color: Colors.black87,
                        ),
                      ),
                    if (_accuracy != null)
                      Text(
                        gpsFresh
                            ? 'GPS accuracy ±${_accuracy!.round()} m'
                            : 'Location not updated — GPS fix is stale',
                        style: TextStyle(
                          fontSize: 11,
                          color: gpsFresh
                              ? Colors.grey
                              : Colors.orange.shade800,
                        ),
                      ),
                    if (status.isLocationStale)
                      const Text(
                        'Location not updated to the server',
                        style: TextStyle(fontSize: 11, color: Colors.orange),
                      ),
                    if (status.lastLocationUpdatedAt != null)
                      Text(
                        'Last sent ${DateFormat('h:mm a').format(status.lastLocationUpdatedAt!.toLocal())}',
                        style: const TextStyle(
                          fontSize: 11,
                          color: Colors.grey,
                        ),
                      ),
                    if (status.error != null)
                      Text(
                        status.error!,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          fontSize: 11,
                          color: Color(0xFFC62828),
                        ),
                      ),
                    if (route != null && route.instructions.isEmpty)
                      const Text(
                        'Turn instructions are unavailable for this route. Open in Maps for guidance.',
                        style: TextStyle(fontSize: 11, color: Colors.orange),
                      ),
                    if (_directionsError != null)
                      Text(
                        _directionsError!,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: Color(0xFFC62828),
                          fontSize: 11,
                        ),
                      ),
                    if (_voiceError != null)
                      Text(
                        _voiceError!,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: Color(0xFFC62828),
                          fontSize: 11,
                        ),
                      ),
                    const SizedBox(height: 4),
                    Row(
                      children: [
                        Expanded(
                          child: FilledButton.icon(
                            onPressed: _loadingDirections
                                ? null
                                : (route == null || route.instructions.isEmpty
                                      ? _openExternalNavigation
                                      : _startNavigation),
                            icon: _loadingDirections
                                ? const SizedBox(
                                    width: 16,
                                    height: 16,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                      color: Colors.white,
                                    ),
                                  )
                                : Icon(
                                    route == null || route.instructions.isEmpty
                                        ? Icons.open_in_new
                                        : Icons.navigation,
                                  ),
                            label: Text(
                              _loadingDirections
                                  ? 'Updating route…'
                                  : route == null || route.instructions.isEmpty
                                  ? 'Open in Maps'
                                  : _navigationActive
                                  ? 'Navigation active'
                                  : 'Start navigation',
                            ),
                          ),
                        ),
                        if (_route == null && _driver != null) ...[
                          const SizedBox(width: 8),
                          IconButton.filledTonal(
                            tooltip: 'Retry directions',
                            onPressed: _loadingDirections
                                ? null
                                : () => _loadRoute(_driver!),
                            icon: const Icon(Icons.refresh),
                          ),
                        ],
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _StatusStepper extends StatelessWidget {
  const _StatusStepper({required this.status});
  final String status;

  static const _steps = [
    ('go', DeliveryStatus.accepted, 'Go'),
    ('pickup', DeliveryStatus.pickingUp, 'Pick up'),
    ('route', DeliveryStatus.onTheWay, 'Route'),
    ('arrive', DeliveryStatus.arrived, 'Arrive'),
    ('done', DeliveryStatus.delivered, 'Deliver'),
  ];

  int get _index {
    for (var i = 0; i < _steps.length; i++) {
      if (status == _steps[i].$2) return i;
    }
    return 0;
  }

  @override
  Widget build(BuildContext context) {
    final current = _index;
    return Row(
      children: [
        for (var i = 0; i < _steps.length; i++)
          Expanded(
            child: Column(
              children: [
                Stack(
                  alignment: Alignment.center,
                  children: [
                    Container(
                      width: 30,
                      height: 30,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: i <= current
                            ? AppTheme.brandGreen
                            : const Color(0xFFE4E8E3),
                      ),
                      child: i < current
                          ? const Icon(
                              Icons.check,
                              size: 16,
                              color: Colors.white,
                            )
                          : Text(
                              '${i + 1}',
                              style: TextStyle(
                                color: i <= current
                                    ? Colors.white
                                    : Colors.grey,
                                fontWeight: FontWeight.w700,
                                fontSize: 13,
                              ),
                            ),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                Text(
                  _steps[i].$1,
                  style: const TextStyle(fontSize: 11, color: Colors.grey),
                ),
              ],
            ),
          ),
      ],
    );
  }
}

class _EarningsCard extends StatelessWidget {
  const _EarningsCard({required this.delivery});
  final DeliveryRequest delivery;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFFEDF5EF),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        children: [
          const Icon(Icons.payments_outlined, color: AppTheme.brandGreen),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Earnings ${delivery.earnings.toStringAsFixed(0)} ETB',
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
                if (delivery.tip > 0)
                  Text(
                    '+ ${delivery.tip.toStringAsFixed(0)} ETB tip',
                    style: const TextStyle(
                      color: AppTheme.brandGreen,
                      fontSize: 13,
                    ),
                  ),
                if (delivery.distanceKm != null)
                  Text(
                    '${delivery.distanceKm!.toStringAsFixed(1)} km',
                    style: const TextStyle(color: Colors.grey, fontSize: 12),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _EndpointCard extends StatelessWidget {
  const _EndpointCard({
    required this.title,
    required this.icon,
    required this.color,
    this.name,
    this.address,
    this.phone,
    this.latitude,
    this.longitude,
    this.notes,
  });

  final String title;
  final IconData icon;
  final Color color;
  final String? name;
  final String? address;
  final String? phone;
  final double? latitude;
  final double? longitude;
  final String? notes;

  Future<void> _call(BuildContext context) async {
    final number = phone?.trim() ?? '';
    if (number.isEmpty) return;
    try {
      final launched = await launchUrl(Uri(scheme: 'tel', path: number));
      if (!launched && context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not open the phone app.')),
        );
      }
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Could not call this number: $e')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final hasCoordinates =
        latitude != null &&
        longitude != null &&
        latitude! >= -90 &&
        latitude! <= 90 &&
        longitude! >= -180 &&
        longitude! <= 180;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, size: 18, color: color),
                const SizedBox(width: 6),
                Text(
                  title,
                  style: TextStyle(
                    color: color,
                    fontSize: 11,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 1,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            if (name != null && name!.isNotEmpty)
              Text(name!, style: const TextStyle(fontWeight: FontWeight.w700)),
            if (address != null && address!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 2),
                child: Text(
                  address!,
                  style: const TextStyle(color: Colors.grey, fontSize: 13),
                ),
              ),
            if (hasCoordinates)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  'Coordinates: ${latitude!.toStringAsFixed(6)}, ${longitude!.toStringAsFixed(6)}',
                  style: const TextStyle(color: Colors.grey, fontSize: 12),
                ),
              )
            else
              const Padding(
                padding: EdgeInsets.only(top: 4),
                child: Text(
                  'Coordinates unavailable — map directions may not work.',
                  style: TextStyle(color: Colors.deepOrange, fontSize: 12),
                ),
              ),
            if (notes != null && notes!.trim().isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text(
                  'Directions: ${notes!.trim()}',
                  style: const TextStyle(fontSize: 13),
                ),
              ),
            if (phone != null && phone!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Row(
                  children: [
                    const Icon(
                      Icons.call_outlined,
                      size: 14,
                      color: Colors.grey,
                    ),
                    const SizedBox(width: 4),
                    Expanded(
                      child: Text(phone!, style: const TextStyle(fontSize: 13)),
                    ),
                    TextButton.icon(
                      onPressed: () => _call(context),
                      icon: const Icon(Icons.call, size: 16),
                      label: const Text('Call'),
                    ),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _ActionButtons extends StatelessWidget {
  const _ActionButtons({
    required this.status,
    required this.busy,
    required this.onAccept,
    required this.onAdvance,
    required this.onDeliver,
  });

  final String status;
  final bool busy;
  final VoidCallback onAccept;
  final ValueChanged<String> onAdvance;
  final VoidCallback onDeliver;

  @override
  Widget build(BuildContext context) {
    final Widget content;

    switch (status) {
      case DeliveryStatus.assigned:
        content = FilledButton(
          onPressed: busy ? null : onAccept,
          child: busy ? const _Spinner() : const Text('Accept delivery'),
        );
      case DeliveryStatus.accepted:
        content = FilledButton(
          onPressed: busy ? null : () => onAdvance(DeliveryStatus.pickingUp),
          child: busy
              ? const _Spinner()
              : const Text('I\'m heading to the restaurant'),
        );
      case DeliveryStatus.pickingUp:
        content = FilledButton(
          onPressed: busy ? null : () => onAdvance(DeliveryStatus.pickedUp),
          child: busy ? const _Spinner() : const Text('Order picked up'),
        );
      case DeliveryStatus.pickedUp:
        content = FilledButton(
          onPressed: busy ? null : () => onAdvance(DeliveryStatus.onTheWay),
          child: busy ? const _Spinner() : const Text('Start delivery'),
        );
      case DeliveryStatus.onTheWay:
        content = FilledButton(
          onPressed: busy ? null : () => onAdvance(DeliveryStatus.arrived),
          child: busy ? const _Spinner() : const Text('I\'ve arrived'),
        );
      case DeliveryStatus.arrived:
        content = FilledButton(
          onPressed: busy ? null : onDeliver,
          child: busy ? const _Spinner() : const Text('Mark as delivered'),
        );
      case DeliveryStatus.delivered:
        content = Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: const Color(0xFFE4F2EA),
            borderRadius: BorderRadius.circular(14),
          ),
          child: const Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(Icons.check_circle, color: AppTheme.brandGreen),
              SizedBox(width: 8),
              Text(
                'Delivered — thanks!',
                style: TextStyle(
                  fontWeight: FontWeight.w800,
                  color: AppTheme.brandGreen,
                ),
              ),
            ],
          ),
        );
      default:
        content = const SizedBox.shrink();
    }

    return content;
  }
}

class _Spinner extends StatelessWidget {
  const _Spinner();
  @override
  Widget build(BuildContext context) => const SizedBox(
    width: 20,
    height: 20,
    child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
  );
}

/// Bottom sheet capturing optional proof photo + notes before completing.
class _ProofSheet extends StatefulWidget {
  const _ProofSheet({required this.onPhotoPicked, required this.onNotes});
  final ValueChanged<String?> onPhotoPicked;
  final ValueChanged<String> onNotes;

  @override
  State<_ProofSheet> createState() => _ProofSheetState();
}

class _ProofSheetState extends State<_ProofSheet> {
  final _notes = TextEditingController();
  String? _photoPath;

  @override
  void dispose() {
    _notes.dispose();
    super.dispose();
  }

  Future<void> _pick() async {
    final picked = await ImagePicker().pickImage(
      source: ImageSource.camera,
      imageQuality: 80,
    );
    if (picked != null) {
      setState(() => _photoPath = picked.path);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(
        bottom: MediaQuery.of(context).viewInsets.bottom,
        left: 20,
        right: 20,
        top: 16,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            'Confirm delivery',
            style: Theme.of(
              context,
            ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 12),
          const Text(
            'Optionally attach a photo of the delivery and add notes.',
            style: TextStyle(color: Colors.grey, fontSize: 13),
          ),
          const SizedBox(height: 16),
          OutlinedButton.icon(
            onPressed: _pick,
            icon: const Icon(Icons.photo_camera_outlined),
            label: Text(
              _photoPath == null ? 'Take delivery photo' : 'Photo attached ✓',
            ),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _notes,
            maxLines: 3,
            decoration: const InputDecoration(
              hintText: 'Delivery notes (optional)',
            ),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: () {
              widget.onPhotoPicked(_photoPath);
              widget.onNotes(_notes.text.trim());
              Navigator.pop(context, (
                photo: _photoPath,
                notes: _notes.text.trim(),
              ));
            },
            child: const Text('Confirm delivery'),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}
