import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';
import 'package:intl/intl.dart';

import '../../core/models/order.dart';
import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';

class TrackingPage extends ConsumerStatefulWidget {
  const TrackingPage({super.key, required this.orderId});

  final int orderId;

  @override
  ConsumerState<TrackingPage> createState() => _TrackingPageState();
}

class _TrackingPageState extends ConsumerState<TrackingPage> {
  Timer? _timer;
  OrderTracking? _tracking;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _fetch();
    _timer = Timer.periodic(const Duration(seconds: 10), (_) => _fetch(quiet: true));
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _fetch({bool quiet = false}) async {
    if (quiet) {
      try {
        final tracking = await ref.read(ordersRepositoryProvider).tracking(widget.orderId);
        if (mounted) setState(() => _tracking = tracking);
      } catch (_) {
        // Keep showing the last known state.
      }
      return;
    }
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final tracking = await ref.read(ordersRepositoryProvider).tracking(widget.orderId);
      if (mounted) {
        setState(() {
          _tracking = tracking;
          _loading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _loading = false;
          _error = '$e';
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Live tracking')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null && _tracking == null
              ? Center(child: Text(_error!, style: const TextStyle(color: Colors.grey)))
              : _build(context, _tracking!),
    );
  }

  Widget _build(BuildContext context, OrderTracking tracking) {
    final rider = LatLng(
      tracking.riderLatitude ?? tracking.restaurantLatitude ?? 9.024,
      tracking.riderLongitude ?? tracking.restaurantLongitude ?? 38.746,
    );
    final restaurant = LatLng(
      tracking.restaurantLatitude ?? 9.024,
      tracking.restaurantLongitude ?? 38.746,
    );
    final destination = _destinationPoint(tracking);

    final markers = <Marker>[
      Marker(
        point: restaurant,
        width: 36,
        height: 36,
        child: const Icon(Icons.storefront, color: Color(0xFF2E5E9E), size: 32),
      ),
      if (tracking.orderStatus == OrderStatus.onTheWay || tracking.orderStatus == OrderStatus.assigned || tracking.orderStatus == OrderStatus.pickedUp)
        Marker(
          point: rider,
          width: 40,
          height: 40,
          child: const Icon(Icons.delivery_dining, color: AppTheme.brandGreen, size: 36),
        ),
      if (destination != null)
        Marker(point: destination, width: 34, height: 34, child: const Icon(Icons.home, color: Color(0xFFC9A227), size: 28)),
    ];

    return Column(
      children: [
        _StatusBanner(status: tracking.orderStatus),
        Expanded(
          child: FlutterMap(
            options: MapOptions(
              initialCenter: rider,
              initialZoom: 14,
              interactionOptions: const InteractionOptions(flags: InteractiveFlag.all & ~InteractiveFlag.rotate),
            ),
            children: [
              TileLayer(
                urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                userAgentPackageName: 'com.example.halaldelivery',
              ),
              MarkerLayer(markers: markers),
              if (tracking.points.isNotEmpty)
                PolylineLayer(
                  polylines: [
                    Polyline(
                      points: [for (final p in tracking.points) LatLng(p.latitude, p.longitude)],
                      strokeWidth: 4,
                      color: AppTheme.brandGreen,
                    ),
                  ],
                ),
            ],
          ),
        ),
        _BottomCard(tracking: tracking),
      ],
    );
  }

  LatLng? _destinationPoint(OrderTracking tracking) {
    final loc = tracking.orderStatus == OrderStatus.onTheWay ? tracking.points.lastOrNull : null;
    if (loc != null) return LatLng(loc.latitude, loc.longitude);
    return null;
  }
}

class _StatusBanner extends StatelessWidget {
  const _StatusBanner({required this.status});
  final String status;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      color: const Color(0xFFEDF5EF),
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('ORDER STATUS', style: TextStyle(color: AppTheme.brandGreen, fontSize: 11, fontWeight: FontWeight.w800, letterSpacing: 1)),
          const SizedBox(height: 2),
          Text(OrderStatus.label(status), style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
        ],
      ),
    );
  }
}

class _BottomCard extends StatelessWidget {
  const _BottomCard({required this.tracking});
  final OrderTracking tracking;

  @override
  Widget build(BuildContext context) {
    final eta = tracking.estimatedArrival != null
        ? DateFormat('h:mm a').format(tracking.estimatedArrival!)
        : null;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 16),
      decoration: const BoxDecoration(color: Colors.white, border: Border(top: BorderSide(color: Color(0xFFE8EAE6)))),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              const Icon(Icons.delivery_dining, color: AppTheme.brandGreen),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(eta != null ? 'Estimated arrival $eta' : 'Rider is heading to you',
                        style: const TextStyle(fontWeight: FontWeight.w700)),
                    if (tracking.distanceRemaining != null && tracking.distanceRemaining!.isNotEmpty)
                      Text('${tracking.distanceRemaining} away', style: const TextStyle(color: Colors.grey, fontSize: 12)),
                  ],
                ),
              ),
            ],
          ),
          if (tracking.points.isNotEmpty) ...[
            const SizedBox(height: 10),
            const Divider(height: 1),
            const SizedBox(height: 10),
            Text('Live route tracking updates every few seconds.', style: const TextStyle(color: Colors.grey, fontSize: 12)),
          ],
        ],
      ),
    );
  }
}
