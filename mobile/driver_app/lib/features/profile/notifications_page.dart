import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../../core/models/misc_models.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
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
              await ref.read(riderRepositoryProvider).markAllNotificationsRead();
              ref.invalidate(notificationsProvider);
            },
            child: const Text('Mark all read'),
          ),
        ],
      ),
      body: notifications.when(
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
                  Icon(Icons.notifications_none, size: 56, color: Color(0xFFCCD4CC)),
                  SizedBox(height: 12),
                  Text('No notifications yet', style: TextStyle(fontWeight: FontWeight.w600)),
                ],
              ),
            );
          }
          return RefreshIndicator(
            onRefresh: () async => ref.invalidate(notificationsProvider),
            child: ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: list.length,
              separatorBuilder: (_, _) => const SizedBox(height: 8),
              itemBuilder: (_, i) => _NotificationTile(notification: list[i]),
            ),
          );
        },
      ),
    );
  }
}

class _NotificationTile extends ConsumerWidget {
  const _NotificationTile({required this.notification});
  final AppNotification notification;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Card(
      margin: EdgeInsets.zero,
      color: notification.isRead ? Colors.white : const Color(0xFFEDF5EF),
      child: ListTile(
        leading: Icon(
          _iconFor(notification.notificationType),
          color: notification.isRead ? Colors.grey : AppTheme.brandGreen,
        ),
        title: Text(notification.title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (notification.body != null && notification.body!.isNotEmpty)
              Padding(padding: const EdgeInsets.only(top: 2), child: Text(notification.body!, style: const TextStyle(fontSize: 13))),
            if (notification.createdAt != null)
              Padding(
                padding: const EdgeInsets.only(top: 2),
                child: Text(DateFormat('MMM d · h:mm a').format(notification.createdAt!), style: const TextStyle(color: Colors.grey, fontSize: 11)),
              ),
          ],
        ),
        onTap: notification.isRead
            ? null
            : () async {
                await ref.read(riderRepositoryProvider).markNotificationRead(notification.id);
                ref.invalidate(notificationsProvider);
              },
      ),
    );
  }

  IconData _iconFor(String? type) => switch (type) {
        'ORDER_STATUS' || 'DELIVERY' => Icons.local_shipping,
        'PAYMENT' => Icons.payments_outlined,
        'SUPPORT' => Icons.support_agent,
        _ => Icons.notifications_none,
      };
}
