import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';
import 'package:latlong2/latlong.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/models/rider.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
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
      setState(() => _delivery = _delivery.copyWithStatus(updated.isEmpty ? nextStatus : updated));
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
      setState(() => _delivery = _delivery.copyWithStatus(DeliveryStatus.accepted));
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
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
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
      await ref.read(riderRepositoryProvider).submitProof(
            deliveryId: _delivery.id,
            photoPath: photoPath,
            notes: notes,
          );
      setState(() => _delivery = _delivery.copyWithStatus(DeliveryStatus.delivered));
      ref.invalidate(deliveriesProvider);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Delivery completed. Payment will be credited.')));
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
      appBar: AppBar(title: Text('Delivery #${_delivery.orderNumber ?? _delivery.id}')),
      body: _delivery.id == 0 && widget.initial == null
          ? const Center(child: Text('Delivery not found.', style: TextStyle(color: Colors.grey)))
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
                      decoration: BoxDecoration(color: const Color(0xFFFDE7E7), borderRadius: BorderRadius.circular(10)),
                      child: Text(_error!, style: const TextStyle(color: Color(0xFFC62828), fontSize: 13)),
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
                  address: _delivery.restaurant.address ?? _delivery.pickupLocation.address,
                  phone: _delivery.restaurant.phone,
                ),
                const SizedBox(height: 12),
                _EndpointCard(
                  title: 'DROPOFF',
                  icon: Icons.home,
                  color: const Color(0xFFC9A227),
                  name: _delivery.customer.name,
                  address: _delivery.customer.address ?? _delivery.dropoffLocation.address,
                  phone: _delivery.customer.phone,
                ),
                const SizedBox(height: 20),
                _ActionButtons(
                  status: status,
                  busy: _busy,
                  onAccept: _accept,
                  onAdvance: _advance,
                  onDeliver: _markDelivered,
                  onOpenDirections: _openDirections,
                ),
                const SizedBox(height: 24),
              ],
            ),
    );
  }

  void _openDirections() {
    final lat = _delivery.pickupLocation.latitude;
    final lng = _delivery.pickupLocation.longitude;
    final dlat = _delivery.dropoffLocation.latitude;
    final dlng = _delivery.dropoffLocation.longitude;
    if (lat == null || lng == null || dlat == null || dlng == null) return;
    launchMapUrl(lat, lng, dlat, dlng);
  }
}

class _DeliveryMap extends StatelessWidget {
  const _DeliveryMap({required this.delivery});
  final DeliveryRequest delivery;

  @override
  Widget build(BuildContext context) {
    final pickup = delivery.pickupLocation.latitude != null && delivery.pickupLocation.longitude != null
        ? LatLng(delivery.pickupLocation.latitude!, delivery.pickupLocation.longitude!)
        : null;
    final dropoff = delivery.dropoffLocation.latitude != null && delivery.dropoffLocation.longitude != null
        ? LatLng(delivery.dropoffLocation.latitude!, delivery.dropoffLocation.longitude!)
        : null;
    final center = dropoff ?? pickup ?? const LatLng(9.024, 38.746);

    return ClipRRect(
      borderRadius: BorderRadius.circular(16),
      child: SizedBox(
        height: 180,
        child: FlutterMap(
          options: MapOptions(
            initialCenter: center,
            initialZoom: 13,
            interactionOptions: const InteractionOptions(flags: InteractiveFlag.all & ~InteractiveFlag.rotate),
          ),
          children: [
            TileLayer(
              urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
              userAgentPackageName: 'com.example.halaldelivery',
            ),
            MarkerLayer(
              markers: [
                if (pickup != null)
                  Marker(point: pickup, width: 34, height: 34, child: const Icon(Icons.storefront, color: Color(0xFF2E5E9E), size: 30)),
                if (dropoff != null)
                  Marker(point: dropoff, width: 34, height: 34, child: const Icon(Icons.home, color: Color(0xFFC9A227), size: 28)),
              ],
            ),
            if (pickup != null && dropoff != null)
              PolylineLayer(
                polylines: [
                  Polyline(points: [pickup, dropoff], strokeWidth: 3, color: AppTheme.brandGreen),
                ],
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
                        color: i <= current ? AppTheme.brandGreen : const Color(0xFFE4E8E3),
                      ),
                      child: i < current
                          ? const Icon(Icons.check, size: 16, color: Colors.white)
                          : Text(
                              '${i + 1}',
                              style: TextStyle(
                                color: i <= current ? Colors.white : Colors.grey,
                                fontWeight: FontWeight.w700,
                                fontSize: 13,
                              ),
                            ),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                Text(_steps[i].$1, style: const TextStyle(fontSize: 11, color: Colors.grey)),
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
      decoration: BoxDecoration(color: const Color(0xFFEDF5EF), borderRadius: BorderRadius.circular(14)),
      child: Row(
        children: [
          const Icon(Icons.payments_outlined, color: AppTheme.brandGreen),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Earnings ${delivery.earnings.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w800)),
                if (delivery.tip > 0)
                  Text('+ ${delivery.tip.toStringAsFixed(0)} ETB tip', style: const TextStyle(color: AppTheme.brandGreen, fontSize: 13)),
                if (delivery.distanceKm != null)
                  Text('${delivery.distanceKm!.toStringAsFixed(1)} km', style: const TextStyle(color: Colors.grey, fontSize: 12)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _EndpointCard extends StatelessWidget {
  const _EndpointCard({required this.title, required this.icon, required this.color, this.name, this.address, this.phone});

  final String title;
  final IconData icon;
  final Color color;
  final String? name;
  final String? address;
  final String? phone;

  @override
  Widget build(BuildContext context) {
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
                Text(title, style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w800, letterSpacing: 1)),
              ],
            ),
            const SizedBox(height: 8),
            if (name != null && name!.isNotEmpty) Text(name!, style: const TextStyle(fontWeight: FontWeight.w700)),
            if (address != null && address!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 2),
                child: Text(address!, style: const TextStyle(color: Colors.grey, fontSize: 13)),
              ),
            if (phone != null && phone!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Row(
                  children: [
                    const Icon(Icons.call_outlined, size: 14, color: Colors.grey),
                    const SizedBox(width: 4),
                    Text(phone!, style: const TextStyle(fontSize: 13)),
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
    required this.onOpenDirections,
  });

  final String status;
  final bool busy;
  final VoidCallback onAccept;
  final ValueChanged<String> onAdvance;
  final VoidCallback onDeliver;
  final VoidCallback onOpenDirections;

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
          child: busy ? const _Spinner() : const Text('I\'m heading to the restaurant'),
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
          decoration: BoxDecoration(color: const Color(0xFFE4F2EA), borderRadius: BorderRadius.circular(14)),
          child: const Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(Icons.check_circle, color: AppTheme.brandGreen),
              SizedBox(width: 8),
              Text('Delivered — thanks!', style: TextStyle(fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
            ],
          ),
        );
      default:
        content = const SizedBox.shrink();
    }

    return Column(
      children: [
        content,
        const SizedBox(height: 10),
        OutlinedButton.icon(
          onPressed: onOpenDirections,
          icon: const Icon(Icons.navigation_outlined, size: 18),
          label: const Text('Open in maps'),
        ),
      ],
    );
  }
}

class _Spinner extends StatelessWidget {
  const _Spinner();
  @override
  Widget build(BuildContext context) => const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white));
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
    final picked = await ImagePicker().pickImage(source: ImageSource.camera, imageQuality: 80);
    if (picked != null) {
      setState(() => _photoPath = picked.path);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom, left: 20, right: 20, top: 16),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('Confirm delivery', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 12),
          const Text('Optionally attach a photo of the delivery and add notes.', style: TextStyle(color: Colors.grey, fontSize: 13)),
          const SizedBox(height: 16),
          OutlinedButton.icon(
            onPressed: _pick,
            icon: const Icon(Icons.photo_camera_outlined),
            label: Text(_photoPath == null ? 'Take delivery photo' : 'Photo attached ✓'),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _notes,
            maxLines: 3,
            decoration: const InputDecoration(hintText: 'Delivery notes (optional)'),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: () {
              widget.onPhotoPicked(_photoPath);
              widget.onNotes(_notes.text.trim());
              Navigator.pop(context, (photo: _photoPath, notes: _notes.text.trim()));
            },
            child: const Text('Confirm delivery'),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}

/// Launches Google Maps directions between the two coordinates.
Future<void> launchMapUrl(double lat, double lng, double dlat, double dlng) async {
  final uri = Uri.parse('https://www.google.com/maps/dir/?api=1&origin=$lat,$lng&destination=$dlat,$dlng');
  await launchUrl(uri, mode: LaunchMode.externalApplication);
}
