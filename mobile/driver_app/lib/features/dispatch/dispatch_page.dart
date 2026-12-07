import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/rider.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';
import 'rider_controller.dart';

class DispatchPage extends ConsumerStatefulWidget {
  const DispatchPage({super.key});

  @override
  ConsumerState<DispatchPage> createState() => _DispatchPageState();
}

class _DispatchPageState extends ConsumerState<DispatchPage> {
  @override
  void initState() {
    super.initState();
    unawaited(
      ref.read(riderStatusControllerProvider.notifier).syncFromProfile(),
    );
  }

  @override
  Widget build(BuildContext context) {
    final status = ref.watch(riderStatusControllerProvider);
    final offers = ref.watch(deliveryRequestsProvider);

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
              child: Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Halal Driver',
                          style: Theme.of(context).textTheme.titleLarge
                              ?.copyWith(fontWeight: FontWeight.w800),
                        ),
                        Text(
                          status.isOnline
                              ? 'Online — looking for deliveries'
                              : 'Go online to start receiving deliveries',
                          style: const TextStyle(color: Colors.grey),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    onPressed: () => context.push('/profile/notifications'),
                    icon: const Icon(Icons.notifications_none),
                  ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: _OnlineToggle(
                online: status.isOnline,
                onToggle: () async {
                  final controller = ref.read(
                    riderStatusControllerProvider.notifier,
                  );
                  if (status.isOnline) {
                    await controller.goOffline();
                  } else {
                    var enableBackground = false;
                    if (defaultTargetPlatform == TargetPlatform.android) {
                      final choice = await showDialog<bool>(
                        context: context,
                        builder: (context) => AlertDialog(
                          title: const Text('Share location while online?'),
                          content: const Text(
                            'Your location is shared with customers and delivery staff while you are online. '
                            'Android background sharing is optional, uses a persistent notification, and may '
                            'require “Allow all the time” in app settings. Android may still pause updates '
                            'because of battery limits or when the app is force-stopped, and can use more battery.',
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.pop(context, null),
                              child: const Text('Cancel'),
                            ),
                            TextButton(
                              onPressed: () => Navigator.pop(context, false),
                              child: const Text('App open only'),
                            ),
                            FilledButton(
                              onPressed: () => Navigator.pop(context, true),
                              child: const Text('Allow background'),
                            ),
                          ],
                        ),
                      );
                      if (choice == null) return;
                      enableBackground = choice;
                    }
                    await controller.goOnline(
                      enableBackground: enableBackground,
                    );
                  }
                  ref.invalidate(riderProfileProvider);
                },
              ),
            ),
            if (status.error != null)
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                child: Text(
                  status.error!,
                  style: const TextStyle(
                    color: Color(0xFFC62828),
                    fontSize: 12,
                  ),
                ),
              ),
            if (status.isOnline)
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (status.isLocationStale)
                      const Text(
                        'Location not updated',
                        style: TextStyle(color: Colors.orange, fontSize: 12),
                      ),
                    if (status.position != null)
                      Text(
                        status.isGpsFixStale
                            ? 'GPS signal is stale'
                            : 'GPS accuracy ±${status.position!.accuracy.round()} m',
                        style: TextStyle(
                          color: status.isGpsFixStale
                              ? Colors.orange
                              : Colors.grey,
                          fontSize: 12,
                        ),
                      ),
                    if (status.position == null)
                      const Text(
                        'Waiting for a fresh GPS fix',
                        style: TextStyle(color: Colors.orange, fontSize: 12),
                      ),
                    if (status.lastLocationUpdatedAt != null)
                      Text(
                        'Last location update ${DateFormat('h:mm:ss a').format(status.lastLocationUpdatedAt!.toLocal())}',
                        style: const TextStyle(
                          color: Colors.grey,
                          fontSize: 12,
                        ),
                      ),
                    if (status.backgroundTrackingActive)
                      const Text(
                        'Background sharing active — Android notification is visible.',
                        style: TextStyle(color: Colors.grey, fontSize: 12),
                      ),
                    if (status.backgroundPermissionRequired)
                      Align(
                        alignment: Alignment.centerLeft,
                        child: TextButton.icon(
                          onPressed: () => ref
                              .read(riderStatusControllerProvider.notifier)
                              .openAppSettings(),
                          icon: const Icon(Icons.settings, size: 16),
                          label: const Text(
                            'Enable background location in settings',
                          ),
                        ),
                      ),
                    if (status.locationPermissionSettingsRequired)
                      Align(
                        alignment: Alignment.centerLeft,
                        child: TextButton.icon(
                          onPressed: () => ref
                              .read(riderStatusControllerProvider.notifier)
                              .openAppSettings(),
                          icon: const Icon(Icons.settings, size: 16),
                          label: const Text(
                            'Open app settings for location permission',
                          ),
                        ),
                      ),
                    if (status.locationServicesDisabled)
                      Align(
                        alignment: Alignment.centerLeft,
                        child: TextButton.icon(
                          onPressed: () => ref
                              .read(riderStatusControllerProvider.notifier)
                              .openLocationSettings(),
                          icon: const Icon(Icons.gps_fixed, size: 16),
                          label: const Text('Turn on location services'),
                        ),
                      ),
                  ],
                ),
              ),
            const SizedBox(height: 12),
            Expanded(
              child: !status.isOnline
                  ? const _OfflineHint()
                  : offers.when(
                      loading: () =>
                          const Center(child: CircularProgressIndicator()),
                      error: (e, _) => Center(
                        child: Padding(
                          padding: const EdgeInsets.all(24),
                          child: Text(
                            '$e',
                            textAlign: TextAlign.center,
                            style: const TextStyle(color: Colors.grey),
                          ),
                        ),
                      ),
                      data: (list) {
                        if (list.isEmpty) {
                          return RefreshIndicator(
                            onRefresh: () async =>
                                ref.invalidate(deliveryRequestsProvider),
                            child: ListView(
                              physics: const AlwaysScrollableScrollPhysics(),
                              children: const [
                                SizedBox(height: 120),
                                Center(
                                  child: Icon(
                                    Icons.local_shipping,
                                    size: 64,
                                    color: Color(0xFFCCD4CC),
                                  ),
                                ),
                                SizedBox(height: 12),
                                Center(
                                  child: Text(
                                    'Waiting for deliveries…',
                                    style: TextStyle(color: Colors.grey),
                                  ),
                                ),
                                SizedBox(height: 4),
                                Center(
                                  child: Text(
                                    'New offers will appear here.',
                                    style: TextStyle(
                                      color: Colors.grey,
                                      fontSize: 12,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          );
                        }
                        return RefreshIndicator(
                          onRefresh: () async =>
                              ref.invalidate(deliveryRequestsProvider),
                          child: ListView.separated(
                            padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                            itemCount: list.length,
                            separatorBuilder: (_, _) =>
                                const SizedBox(height: 12),
                            itemBuilder: (_, i) => _OfferCard(offer: list[i]),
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

class _OnlineToggle extends StatelessWidget {
  const _OnlineToggle({required this.online, required this.onToggle});
  final bool online;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      decoration: BoxDecoration(
        color: online ? const Color(0xFFE4F2EA) : const Color(0xFFF0EDEB),
        borderRadius: BorderRadius.circular(30),
      ),
      child: Row(
        children: [
          Icon(
            online ? Icons.wifi : Icons.wifi_off,
            color: online ? AppTheme.brandGreen : Colors.grey,
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              online ? 'Online' : 'Offline',
              style: TextStyle(
                fontWeight: FontWeight.w800,
                color: online ? AppTheme.brandGreen : Colors.grey,
              ),
            ),
          ),
          Switch(
            value: online,
            onChanged: (_) => onToggle(),
            activeTrackColor: AppTheme.brandGreen,
          ),
        ],
      ),
    );
  }
}

class _OfflineHint extends StatelessWidget {
  const _OfflineHint();

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.cloud_off, size: 56, color: Colors.grey),
            const SizedBox(height: 12),
            const Text(
              'You are offline',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 4),
            const Text(
              'Switch the toggle on to start receiving deliveries.\nLocation access will be requested.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.grey),
            ),
          ],
        ),
      ),
    );
  }
}

class _OfferCard extends ConsumerWidget {
  const _OfferCard({required this.offer});
  final DeliveryRequest offer;

  Future<void> _respond(
    BuildContext context,
    WidgetRef ref, {
    required bool reject,
  }) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(reject ? 'Decline this delivery?' : 'Accept delivery?'),
        content: Text(
          reject
              ? 'The delivery will be offered to another rider.'
              : 'You will earn ${offer.earnings.toStringAsFixed(0)} ETB${offer.tip > 0 ? ' + ${offer.tip.toStringAsFixed(0)} ETB tip' : ''}.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            style: reject
                ? FilledButton.styleFrom(
                    backgroundColor: const Color(0xFFC62828),
                  )
                : null,
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(reject ? 'Decline' : 'Accept'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;

    final repo = ref.read(riderRepositoryProvider);
    try {
      if (reject) {
        await repo.reject(offer.id);
      } else {
        await repo.accept(offer.id);
        ref.invalidate(deliveryRequestsProvider);
        if (context.mounted) {
          context.push('/deliveries/${offer.id}', extra: offer);
        }
      }
      ref.invalidate(deliveryRequestsProvider);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('Could not respond: $e')));
      }
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 4,
                  ),
                  decoration: BoxDecoration(
                    color: const Color(0xFFE9F0FB),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: const Text(
                    'NEW OFFER',
                    style: TextStyle(
                      color: Color(0xFF2E5E9E),
                      fontSize: 11,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                const Spacer(),
                Text(
                  '${offer.earnings.toStringAsFixed(0)} ETB',
                  style: const TextStyle(
                    fontWeight: FontWeight.w800,
                    color: AppTheme.brandGreen,
                    fontSize: 16,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            Row(
              children: [
                const Icon(
                  Icons.storefront_outlined,
                  size: 18,
                  color: Color(0xFF2E5E9E),
                ),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    offer.restaurant.name ?? 'Restaurant',
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 4),
            Row(
              children: [
                const Icon(
                  Icons.home_outlined,
                  size: 18,
                  color: Color(0xFFC9A227),
                ),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    offer.customer.address ??
                        offer.dropoffLocation.address ??
                        'Dropoff address',
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.grey, fontSize: 13),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 12,
              children: [
                if (offer.distanceKm != null)
                  Text(
                    '${offer.distanceKm!.toStringAsFixed(1)} km',
                    style: const TextStyle(color: Colors.grey, fontSize: 12),
                  ),
                if (offer.orderType != null)
                  Text(
                    offer.orderType == 'PICKUP'
                        ? 'Pickup order'
                        : 'Delivery order',
                    style: const TextStyle(color: Colors.grey, fontSize: 12),
                  ),
                if (offer.orderNumber != null)
                  Text(
                    '#${offer.orderNumber}',
                    style: const TextStyle(color: Colors.grey, fontSize: 12),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size.fromHeight(46),
                      foregroundColor: const Color(0xFFC62828),
                      side: const BorderSide(color: Color(0xFFE3B4B4)),
                    ),
                    onPressed: () => _respond(context, ref, reject: true),
                    child: const Text('Decline'),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                      minimumSize: const Size.fromHeight(46),
                    ),
                    onPressed: () =>
                        context.push('/deliveries/${offer.id}', extra: offer),
                    child: const Text('View & accept'),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
