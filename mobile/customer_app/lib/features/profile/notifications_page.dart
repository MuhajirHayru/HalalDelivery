import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../../core/models/misc_models.dart';
import '../../core/repositories_providers.dart';
import '../feature_providers.dart';

class NotificationsPage extends ConsumerWidget {
  const NotificationsPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final notifications = ref.watch(notificationsProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Notifications'),
        actions: [
          TextButton(
            onPressed: () async {
              await ref.read(ordersRepositoryProvider).markAllNotificationsRead();
              ref.invalidate(notificationsProvider);
            },
            child: const Text('Mark all read'),
          ),
        ],
      ),
      body: notifications.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e', style: const TextStyle(color: Colors.grey))),
        data: (list) {
          if (list.isEmpty) {
            return const Center(child: Text('All caught up.', style: TextStyle(color: Colors.grey)));
          }
          return RefreshIndicator(
            onRefresh: () async => ref.invalidate(notificationsProvider),
            child: ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: list.length,
              separatorBuilder: (_, _) => const SizedBox(height: 8),
              itemBuilder: (_, i) => _NotificationTile(
                notification: list[i],
                onTap: () async {
                  if (!list[i].isRead) {
                    await ref.read(ordersRepositoryProvider).markNotificationRead(list[i].id);
                    ref.invalidate(notificationsProvider);
                  }
                },
              ),
            ),
          );
        },
      ),
    );
  }
}

class _NotificationTile extends StatelessWidget {
  const _NotificationTile({required this.notification, required this.onTap});
  final AppNotification notification;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final time = notification.createdAt != null
        ? DateFormat('MMM d · h:mm a').format(notification.createdAt!)
        : '';

    return Card(
      margin: EdgeInsets.zero,
      color: notification.isRead ? Colors.white : const Color(0xFFEAF3EE),
      child: ListTile(
        onTap: onTap,
        leading: Icon(
          _iconFor(notification.notificationType),
          color: notification.isRead ? Colors.grey : Theme.of(context).colorScheme.primary,
        ),
        title: Text(
          notification.title,
          style: TextStyle(fontWeight: notification.isRead ? FontWeight.w500 : FontWeight.w700),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (notification.body != null && notification.body!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 2),
                child: Text(notification.body!, maxLines: 2, overflow: TextOverflow.ellipsis),
              ),
            if (time.isNotEmpty)
              Padding(padding: const EdgeInsets.only(top: 2), child: Text(time, style: const TextStyle(color: Colors.grey, fontSize: 11))),
          ],
        ),
      ),
    );
  }

  IconData _iconFor(String? type) => switch (type) {
        'ORDER_STATUS' => Icons.delivery_dining_outlined,
        'PAYMENT' => Icons.payments_outlined,
        'PROMO' => Icons.local_offer_outlined,
        _ => Icons.notifications_none,
      };
}
