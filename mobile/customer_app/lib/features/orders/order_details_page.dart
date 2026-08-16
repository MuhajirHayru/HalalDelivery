import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/order.dart';
import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class OrderDetailsPage extends ConsumerStatefulWidget {
  const OrderDetailsPage({super.key, required this.orderId});

  final int orderId;

  @override
  ConsumerState<OrderDetailsPage> createState() => _OrderDetailsPageState();
}

class _OrderDetailsPageState extends ConsumerState<OrderDetailsPage> {
  bool _cancelling = false;

  Future<void> _cancel() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Cancel order?'),
        content: const Text('This order will be cancelled. You cannot undo this.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Keep order')),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: const Color(0xFFC62828)),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Cancel order'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;

    setState(() => _cancelling = true);
    try {
      await ref.read(ordersRepositoryProvider).cancelOrder(widget.orderId);
      ref.invalidate(orderProvider(widget.orderId));
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not cancel: $e')));
    } finally {
      if (mounted) setState(() => _cancelling = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final order = ref.watch(orderProvider(widget.orderId));

    return Scaffold(
      appBar: AppBar(title: const Text('Order details')),
      body: order.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e', style: const TextStyle(color: Colors.grey))),
        data: (o) => _build(context, o),
      ),
    );
  }

  Widget _build(BuildContext context, Order o) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _HeaderCard(order: o),
        const SizedBox(height: 16),
        if (OrderStatus.isActive(o.status))
          FilledButton.icon(
            onPressed: () => context.push('/orders/${o.id}/tracking'),
            icon: const Icon(Icons.pin_drop_outlined),
            label: const Text('Track live'),
          ),
        if (OrderStatus.isActive(o.status)) const SizedBox(height: 8),
        if (o.status == OrderStatus.delivered && o.restaurant != null)
          FilledButton.tonalIcon(
            onPressed: () => _rateOrder(o),
            icon: const Icon(Icons.star_outline),
            label: const Text('Rate your order'),
          ),
        if (OrderStatus.isActive(o.status)) const SizedBox(height: 8),
        if (OrderStatus.isActive(o.status))
          OutlinedButton.icon(
            onPressed: _cancelling ? null : _cancel,
            style: OutlinedButton.styleFrom(foregroundColor: const Color(0xFFC62828), side: const BorderSide(color: Color(0xFFC62828))),
            icon: _cancelling
                ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.close),
            label: const Text('Cancel order'),
          ),
        const SizedBox(height: 20),

        const _SectionTitle('Items'),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              children: [
                for (final item in o.items) _ItemRow(item: item),
                const Divider(height: 20),
                _PriceRow(label: 'Subtotal', value: o.subtotal),
                if (o.discount > 0) _PriceRow(label: 'Discount', value: -o.discount),
                if (o.deliveryFee > 0) _PriceRow(label: 'Delivery fee', value: o.deliveryFee),
                if (o.taxAmount > 0) _PriceRow(label: 'Tax', value: o.taxAmount),
                const SizedBox(height: 6),
                Row(
                  children: [
                    const Text('Total', style: TextStyle(fontWeight: FontWeight.w800)),
                    const Spacer(),
                    Text('${o.total.toStringAsFixed(0)} ${o.currency}', style: const TextStyle(fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 20),

        const _SectionTitle('Order info'),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              children: [
                _InfoRow(label: 'Order number', value: '#${o.orderNumber ?? o.id}'),
                _InfoRow(label: 'Type', value: o.orderType == 'PICKUP' ? 'Pickup' : 'Delivery'),
                _InfoRow(label: 'Payment', value: o.paymentStatus == 'PAID' ? 'Paid' : o.paymentStatus ?? 'Pending'),
                if (o.notes != null && o.notes!.isNotEmpty) _InfoRow(label: 'Notes', value: o.notes!),
                if (o.createdAt != null)
                  _InfoRow(label: 'Placed', value: DateFormat('EEE, MMM d · h:mm a').format(o.createdAt!)),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        TextButton.icon(
          onPressed: () => context.push('/support'),
          icon: const Icon(Icons.help_outline, size: 18),
          label: const Text('Need help with this order?'),
        ),
      ],
    );
  }

  Future<void> _rateOrder(Order o) async {
    final controller = TextEditingController();
    var rating = 5.0;
    final result = await showModalBottomSheet<double>(
      context: context,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setSheetState) => Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('Rate your order', style: Theme.of(ctx).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              const SizedBox(height: 8),
              Text('from ${o.restaurantName ?? 'restaurant'}', style: const TextStyle(color: Colors.grey, fontSize: 13)),
              const SizedBox(height: 12),
              Slider(
                value: rating,
                min: 1,
                max: 5,
                divisions: 4,
                label: rating.toStringAsFixed(0),
                activeColor: AppTheme.brandGreen,
                onChanged: (v) => setSheetState(() => rating = v),
              ),
              Text('${rating.toStringAsFixed(0)} / 5', style: const TextStyle(fontWeight: FontWeight.w700)),
              const SizedBox(height: 12),
              TextField(
                controller: controller,
                maxLines: 3,
                decoration: const InputDecoration(hintText: 'Share a comment (optional)'),
              ),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: () async {
                  Navigator.pop(ctx, rating);
                },
                child: const Text('Submit review'),
              ),
            ],
          ),
        ),
      ),
    );

    if (result == null) return;
    try {
      await ref.read(ordersRepositoryProvider).submitReview(
            restaurantId: o.restaurant!,
            orderId: o.id,
            rating: result,
            comment: controller.text.trim().isEmpty ? null : controller.text.trim(),
          );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Thanks for your review!')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not submit review: $e')));
      }
    }
  }
}

class _HeaderCard extends StatelessWidget {
  const _HeaderCard({required this.order});
  final Order order;

  @override
  Widget build(BuildContext context) {
    return Card(
      color: const Color(0xFFEDF5EF),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.local_dining, color: AppTheme.brandGreen),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(order.restaurantName ?? 'Order #${order.id}', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800)),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Text(order.statusLabel, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
            if (order.paymentStatus == 'UNPAID')
              const Padding(
                padding: EdgeInsets.only(top: 4),
                child: Text('Payment pending — collect cash or complete payment on delivery.', style: TextStyle(color: Colors.grey, fontSize: 12)),
              ),
          ],
        ),
      ),
    );
  }
}

class _ItemRow extends StatelessWidget {
  const _ItemRow({required this.item});
  final OrderItem item;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 26,
            height: 26,
            alignment: Alignment.center,
            decoration: BoxDecoration(color: const Color(0xFFEAF3EE), borderRadius: BorderRadius.circular(8)),
            child: Text('${item.quantity}×', style: const TextStyle(color: AppTheme.brandGreen, fontWeight: FontWeight.w800, fontSize: 12)),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(item.label, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                if (item.size != null && item.size!.isNotEmpty)
                  Text(item.size!, style: const TextStyle(color: Colors.grey, fontSize: 12)),
                if (item.addons.isNotEmpty)
                  Text(item.addons.join(', '), style: const TextStyle(color: Colors.grey, fontSize: 12)),
              ],
            ),
          ),
          Text('${item.totalPrice.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
        ],
      ),
    );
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
  const _PriceRow({required this.label, required this.value});
  final String label;
  final double value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        children: [
          Expanded(child: Text(label, style: const TextStyle(color: Colors.grey, fontSize: 14))),
          Text('${value.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  const _InfoRow({required this.label, required this.value});
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(width: 110, child: Text(label, style: const TextStyle(color: Colors.grey))),
          Expanded(child: Text(value, style: const TextStyle(fontWeight: FontWeight.w500))),
        ],
      ),
    );
  }
}
