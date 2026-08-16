import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/rider.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class DeliveryHistoryPage extends ConsumerWidget {
  const DeliveryHistoryPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final deliveries = ref.watch(deliveriesProvider);

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
              child: Text('Delivery history', style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800)),
            ),
            Expanded(
              child: deliveries.when(
                loading: () => const Center(child: CircularProgressIndicator()),
                error: (e, _) => Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text('$e', textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
                  ),
                ),
                data: (list) {
                  if (list.isEmpty) {
                    return const Center(
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.history, size: 56, color: Color(0xFFCCD4CC)),
                          SizedBox(height: 12),
                          Text('No deliveries yet', style: TextStyle(fontWeight: FontWeight.w600)),
                          SizedBox(height: 4),
                          Text('Completed deliveries will appear here.', style: TextStyle(color: Colors.grey)),
                        ],
                      ),
                    );
                  }
                  return RefreshIndicator(
                    onRefresh: () async => ref.invalidate(deliveriesProvider),
                    child: ListView.separated(
                      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                      itemCount: list.length,
                      separatorBuilder: (_, _) => const SizedBox(height: 12),
                      itemBuilder: (_, i) => _DeliveryTile(delivery: list[i]),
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

class _DeliveryTile extends StatelessWidget {
  const _DeliveryTile({required this.delivery});
  final DeliveryRequest delivery;

  @override
  Widget build(BuildContext context) {
    final delivered = delivery.status == DeliveryStatus.delivered;
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
        onTap: () => context.push('/deliveries/${delivery.id}', extra: delivery),
        leading: CircleAvatar(
          backgroundColor: delivered ? const Color(0xFFEDF5EF) : const Color(0xFFE9F0FB),
          child: Icon(
            delivered ? Icons.check_circle : Icons.local_shipping,
            color: delivered ? AppTheme.brandGreen : const Color(0xFF2E5E9E),
          ),
        ),
        title: Text(delivery.orderNumber ?? 'Delivery #${delivery.id}', style: const TextStyle(fontWeight: FontWeight.w700)),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (delivery.restaurant.name != null) Text(delivery.restaurant.name!, maxLines: 1, overflow: TextOverflow.ellipsis),
            if (delivery.createdAt != null)
              Text(DateFormat('MMM d · h:mm a').format(delivery.createdAt!), style: const TextStyle(color: Colors.grey, fontSize: 12)),
          ],
        ),
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Text('${delivery.earnings.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w800, color: AppTheme.brandGreen)),
            Text(DeliveryStatus.label(delivery.status), style: const TextStyle(color: Colors.grey, fontSize: 12)),
          ],
        ),
      ),
    );
  }
}
