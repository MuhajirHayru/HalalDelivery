import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/order.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class OrdersPage extends ConsumerWidget {
  const OrdersPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final orders = ref.watch(ordersProvider);

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
              child: Text('My orders', style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800)),
            ),
            Expanded(
              child: orders.when(
                loading: () => const Center(child: CircularProgressIndicator()),
                error: (e, _) => Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(Icons.cloud_off, size: 48, color: Colors.grey),
                      const SizedBox(height: 12),
                      Text('$e', style: const TextStyle(color: Colors.grey)),
                      const SizedBox(height: 16),
                      FilledButton.tonal(onPressed: () => ref.invalidate(ordersProvider), child: const Text('Try again')),
                    ],
                  ),
                ),
                data: (list) {
                  if (list.isEmpty) {
                    return Center(
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(Icons.receipt_long_outlined, size: 56, color: Colors.grey),
                          const SizedBox(height: 12),
                          const Text('No orders yet', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                          const SizedBox(height: 4),
                          const Text('Your orders will appear here.', style: TextStyle(color: Colors.grey)),
                          const SizedBox(height: 16),
                          FilledButton.tonal(onPressed: () => context.go('/'), child: const Text('Order something')),
                        ],
                      ),
                    );
                  }
                  return RefreshIndicator(
                    onRefresh: () async => ref.invalidate(ordersProvider),
                    child: ListView.separated(
                      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                      itemCount: list.length,
                      separatorBuilder: (_, _) => const SizedBox(height: 10),
                      itemBuilder: (_, i) => _OrderTile(order: list[i]),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _OrderTile extends StatelessWidget {
  const _OrderTile({required this.order});
  final Order order;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        onTap: () => context.push('/orders/${order.id}'),
        borderRadius: BorderRadius.circular(16),
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      order.restaurantName ?? 'Order #${order.id}',
                      style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  _StatusChip(status: order.status),
                ],
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Icon(Icons.receipt_long_outlined, size: 15, color: Colors.grey.shade600),
                  const SizedBox(width: 5),
                  Text('#${order.orderNumber ?? order.id} · ${order.itemsCount} item${order.itemsCount == 1 ? '' : 's'}', style: const TextStyle(color: Colors.grey, fontSize: 13)),
                  const Spacer(),
                  Text('${order.total.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
                ],
              ),
              if (order.createdAt != null)
                Padding(
                  padding: const EdgeInsets.only(top: 6),
                  child: Text(DateFormat('EEE, MMM d · h:mm a').format(order.createdAt!), style: const TextStyle(color: Colors.grey, fontSize: 12)),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _StatusChip extends StatelessWidget {
  const _StatusChip({required this.status});
  final String? status;

  @override
  Widget build(BuildContext context) {
    final active = OrderStatus.isActive(status);
    final delivered = status == OrderStatus.delivered;
    final cancelled = status == OrderStatus.cancelled || status == OrderStatus.refunded;

    final (bg, fg) = cancelled
        ? (const Color(0xFFF0EDEB), const Color(0xFF6B6B6B))
        : delivered
            ? (const Color(0xFFE4F2EA), AppTheme.brandGreen)
            : active
                ? (const Color(0xFFE9F0FB), const Color(0xFF2E5E9E))
                : (const Color(0xFFF0EDEB), const Color(0xFF6B6B6B));

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(20)),
      child: Text(OrderStatus.label(status), style: TextStyle(color: fg, fontSize: 11, fontWeight: FontWeight.w700)),
    );
  }
}
