import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:geolocator/geolocator.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/repositories/orders_repository.dart';
import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class CheckoutPage extends ConsumerStatefulWidget {
  const CheckoutPage({super.key});

  @override
  ConsumerState<CheckoutPage> createState() => _CheckoutPageState();
}

class _CheckoutPageState extends ConsumerState<CheckoutPage> {
  String _orderType = 'DELIVERY';
  String _paymentMethod = 'CASH';
  int? _selectedAddressId;
  bool _locating = false;
  bool _placing = false;
  String? _notes;
  Map<String, dynamic> _deliveryLocation = const {};
  bool _usingDeviceLocation = false;
  String? _locationLabel;
  String? _error;

  @override
  Widget build(BuildContext context) {
    final cart = ref.watch(cartControllerProvider);
    final addresses = ref.watch(addressesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Checkout')),
      body: cart.isEmpty
          ? const Center(child: Text('Your cart is empty.'))
          : SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (_error != null)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 12),
                      child: Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(color: const Color(0xFFFDE7E7), borderRadius: BorderRadius.circular(10)),
                        child: Text(_error!, style: const TextStyle(color: Color(0xFFC62828), fontSize: 13)),
                      ),
                    ),
                  const _SectionTitle('Delivery type'),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'DELIVERY', label: Text('Delivery'), icon: Icon(Icons.delivery_dining)),
                      ButtonSegment(value: 'PICKUP', label: Text('Pickup'), icon: Icon(Icons.storefront)),
                    ],
                    selected: {_orderType},
                    onSelectionChanged: (s) => setState(() => _orderType = s.first),
                  ),
                  const SizedBox(height: 20),

                  if (_orderType == 'DELIVERY') ...[
                    const _SectionTitle('Deliver to'),
                    addresses.when(
                      loading: () => const Padding(padding: EdgeInsets.symmetric(vertical: 12), child: Center(child: CircularProgressIndicator())),
                      error: (e, _) => Text('$e', style: const TextStyle(color: Colors.grey)),
                      data: (list) {
                        if (list.isEmpty) {
                          return const Padding(
                            padding: EdgeInsets.symmetric(vertical: 8),
                            child: Text('No saved addresses yet. Add one or use your current location.', style: TextStyle(color: Colors.grey, fontSize: 13)),
                          );
                        }
                        return RadioGroup<int>(
                          groupValue: _usingDeviceLocation
                              ? null
                              : _selectedAddressId ?? list.firstWhere((a) => a.isDefault, orElse: () => list.first).id,
                          onChanged: (v) => setState(() {
                            _selectedAddressId = v;
                            _usingDeviceLocation = false;
                          }),
                          child: Column(
                            children: [
                              for (final address in list)
                                RadioListTile<int>(
                                  value: address.id,
                                  title: Text(address.label ?? 'Address', style: const TextStyle(fontWeight: FontWeight.w600)),
                                  subtitle: Text(address.displayAddress, maxLines: 2, overflow: TextOverflow.ellipsis),
                                  contentPadding: EdgeInsets.zero,
                                  activeColor: AppTheme.brandGreen,
                                ),
                            ],
                          ),
                        );
                      },
                    ),
                    const SizedBox(height: 4),
                    OutlinedButton.icon(
                      onPressed: _locating ? null : _useCurrentLocation,
                      icon: _locating
                          ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                          : const Icon(Icons.my_location),
                      label: Text(_locating ? 'Locating…' : 'Use current location'),
                    ),
                    if (_usingDeviceLocation) ...[
                      const SizedBox(height: 8),
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Icon(Icons.check_circle, size: 18, color: AppTheme.brandGreen),
                          const SizedBox(width: 6),
                          Expanded(
                            child: Text(
                              _locationLabel == null
                                  ? 'Delivering to your current location.'
                                  : 'Delivering to your current location:\n$_locationLabel',
                              style: const TextStyle(fontSize: 13, color: Colors.grey),
                            ),
                          ),
                        ],
                      ),
                    ],
                    const SizedBox(height: 20),
                  ],

                  const _SectionTitle('Payment'),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'CASH', label: Text('Cash'), icon: Icon(Icons.payments_outlined)),
                      ButtonSegment(value: 'CHAPA', label: Text('Chapa'), icon: Icon(Icons.credit_card)),
                    ],
                    selected: {_paymentMethod},
                    onSelectionChanged: (s) => setState(() => _paymentMethod = s.first),
                  ),
                  const SizedBox(height: 20),

                  const _SectionTitle('Order notes (optional)'),
                  TextField(
                    maxLines: 2,
                    onChanged: (v) => _notes = v,
                    decoration: const InputDecoration(hintText: 'e.g. Allergic to peanuts, ring the bell…'),
                  ),
                  const SizedBox(height: 20),

                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        children: [
                          _PriceRow(label: 'Subtotal (${cart.count} items)', value: cart.subtotal),
                          const SizedBox(height: 6),
                          const _PriceRow(label: 'Delivery fee', value: null, placeholder: 'Calculated on confirmation'),
                          const Divider(height: 20),
                          Row(
                            children: [
                              const Text('Total', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                              const Spacer(),
                              Text('~ ${cart.subtotal.toStringAsFixed(0)} ETB', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  FilledButton(
                    onPressed: _placing ? null : () => _placeOrder(cart),
                    child: _placing
                        ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                        : const Text('Place order'),
                  ),
                ],
              ),
            ),
    );
  }

  Future<void> _useCurrentLocation() async {
    setState(() => _locating = true);
    try {
      final permission = await Geolocator.checkPermission();
      var perms = permission;
      if (perms == LocationPermission.denied) {
        perms = await Geolocator.requestPermission();
      }
      if (perms == LocationPermission.denied || perms == LocationPermission.deniedForever) {
        setState(() {
          _locating = false;
          _error = 'Location permission denied. Allow location for this app, or choose a saved address instead.';
        });
        return;
      }
      final position = await Geolocator.getCurrentPosition();
      // Shown so the customer can see where the order is going; the order
      // itself carries the coordinates. The address lookup is best-effort.
      final label = await ref
          .read(ordersRepositoryProvider)
          .describeLocation(position.latitude, position.longitude)
          .catchError((_) => null);
      setState(() {
        _locating = false;
        _usingDeviceLocation = true;
        _locationLabel = label;
        _deliveryLocation = {
          'latitude': position.latitude,
          'longitude': position.longitude,
          'address': ?label,
        };
        _error = null;
      });
    } catch (_) {
      setState(() {
        _locating = false;
        _error = 'Could not fetch your location. Turn on location (GPS) and try again, or choose a saved address.';
      });
    }
  }

  Future<void> _placeOrder(dynamic cartState) async {
    setState(() => _placing = true);
    final repo = ref.read(ordersRepositoryProvider);
    try {
      final restaurantId = cartState.restaurantId ?? 0;
      if (restaurantId <= 0) {
        setState(() {
          _placing = false;
          _error = 'The cart does not know which restaurant its items are from. Remove them and add them again.';
        });
        return;
      }
      final saved = ref.read(addressesProvider).value;
      final effectiveAddressId = _selectedAddressId ??
          (saved != null && saved.isNotEmpty
              ? saved.firstWhere((a) => a.isDefault, orElse: () => saved.first).id
              : null);
      final order = await repo.placeOrder(PlaceOrderRequest(
        restaurantId: restaurantId,
        items: [for (final line in cartState.lines) line.toOrderItemJson()],
        orderType: _orderType,
        deliveryLocation: _deliveryLocation,
        // A saved address is only sent when the customer did not pick the device location.
        address: _usingDeviceLocation ? null : effectiveAddressId?.toString(),
        notes: _notes,
        paymentMethod: _paymentMethod,
      ));

      ref.read(cartControllerProvider.notifier).clear();

      if (_paymentMethod == 'CHAPA') {
        final init = await repo.initializeChapa(orderId: order.id);
        await _openChapa(init.checkoutUrl, order.id);
      } else {
        if (!mounted) return;
        context.go('/orders/${order.id}');
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _placing = false;
        _error = 'Could not place your order: $e';
      });
    }
  }

  Future<void> _openChapa(String url, int orderId) async {
    if (!mounted) return;
    final launched = await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
    if (!mounted) return;
    if (launched) {
      context.go('/orders/$orderId');
    } else {
      setState(() {
        _placing = false;
        _error = 'Chapa checkout could not be opened. Your order is pending — check the Orders tab.';
      });
    }
  }
}

class _SectionTitle extends StatelessWidget {
  const _SectionTitle(this.text);
  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Text(text, style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
    );
  }
}

class _PriceRow extends StatelessWidget {
  const _PriceRow({required this.label, required this.value, this.placeholder});
  final String label;
  final double? value;
  final String? placeholder;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(child: Text(label, style: const TextStyle(color: Colors.grey, fontSize: 14))),
        if (value != null)
          Text('${value!.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w600))
        else
          Text(placeholder ?? '', style: const TextStyle(color: Colors.grey, fontSize: 13)),
      ],
    );
  }
}
