import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:geolocator/geolocator.dart';

import '../../core/providers.dart';
import '../feature_providers.dart';

class RiderStatusState {
  const RiderStatusState({required this.status, this.error});

  final String status;
  final String? error;

  bool get isOnline => status == 'online';
}

/// Drives the online/offline toggle. While online, it polls the dispatch
/// queue and pushes a GPS heartbeat so the backend can offer deliveries and
/// record tracking points.
class RiderStatusController extends Notifier<RiderStatusState> {
  Timer? _pollTimer;

  @override
  RiderStatusState build() {
    ref.onDispose(() => _pollTimer?.cancel());
    return const RiderStatusState(status: 'offline');
  }

  Future<void> syncFromProfile() async {
    try {
      final profile = await ref.read(riderRepositoryProvider).rider();
      if (profile.isOnline && !state.isOnline) {
        _startLoop();
      }
      state = RiderStatusState(status: profile.isOnline ? 'online' : 'offline');
    } catch (_) {
      // Ignore transient failures; user can retry via the toggle.
    }
  }

  Future<String?> goOnline() async {
    try {
      await ref.read(riderRepositoryProvider).setStatus(status: 'online');
      _startLoop();
      state = const RiderStatusState(status: 'online');
      return null;
    } catch (e) {
      state = RiderStatusState(status: state.status, error: '$e');
      return '$e';
    }
  }

  Future<String?> goOffline() async {
    try {
      await ref.read(riderRepositoryProvider).setStatus(status: 'offline');
      _pollTimer?.cancel();
      _pollTimer = null;
      state = const RiderStatusState(status: 'offline');
      return null;
    } catch (e) {
      state = RiderStatusState(status: state.status, error: '$e');
      return '$e';
    }
  }

  void _startLoop() {
    _pollTimer?.cancel();
    _pollTimer = Timer.periodic(const Duration(seconds: 10), (_) async {
      ref.invalidate(deliveryRequestsProvider);
      await _pushLocation();
    });
    _pushLocation();
  }

  Future<void> _pushLocation() async {
    try {
      final hasPermission = await Geolocator.checkPermission();
      var permission = hasPermission;
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }
      if (permission == LocationPermission.denied || permission == LocationPermission.deniedForever) {
        return;
      }
      final position = await Geolocator.getCurrentPosition();
      await ref.read(riderRepositoryProvider).sendLocation(
            latitude: position.latitude,
            longitude: position.longitude,
            accuracy: position.accuracy,
            speed: position.speed,
          );
    } catch (_) {
      // Heartbeat is best-effort; the next tick retries.
    }
  }
}

final riderStatusControllerProvider = NotifierProvider<RiderStatusController, RiderStatusState>(
  RiderStatusController.new,
);
