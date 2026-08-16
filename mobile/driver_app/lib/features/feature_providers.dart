import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/models/misc_models.dart';
import '../core/models/rider.dart';
import '../core/providers.dart';

/// The rider's own profile / availability state.
final riderProfileProvider = FutureProvider<RiderProfile>((ref) async {
  return ref.watch(riderRepositoryProvider).rider();
});

/// Dispatch queue: deliveries currently assigned to this rider (polled).
final deliveryRequestsProvider = FutureProvider<List<DeliveryRequest>>((ref) async {
  return ref.watch(riderRepositoryProvider).deliveryRequests();
});

/// Full delivery history, newest first.
final deliveriesProvider = FutureProvider<List<DeliveryRequest>>((ref) async {
  return ref.watch(riderRepositoryProvider).deliveries();
});

/// Earnings and performance snapshot.
final statsProvider = FutureProvider<DeliveryStats>((ref) async {
  return ref.watch(riderRepositoryProvider).stats();
});

final walletBalanceProvider = FutureProvider<double>((ref) async {
  return ref.watch(riderRepositoryProvider).walletBalance();
});

/// The rider's notifications.
final notificationsProvider = FutureProvider<List<AppNotification>>((ref) async {
  return ref.watch(riderRepositoryProvider).notifications();
});

/// The rider's support tickets.
final ticketsProvider = FutureProvider<List<SupportTicket>>((ref) async {
  return ref.watch(riderRepositoryProvider).tickets();
});

/// A single support ticket with its conversation.
final ticketProvider = FutureProvider.family<SupportTicket, int>((ref, id) async {
  return ref.watch(riderRepositoryProvider).ticket(id);
});
