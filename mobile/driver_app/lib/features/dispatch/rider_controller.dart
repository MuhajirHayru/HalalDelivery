import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:geolocator/geolocator.dart';

import '../../core/providers.dart';
import '../feature_providers.dart';

class RiderStatusState {
  const RiderStatusState({
    required this.status,
    this.error,
    this.lastLocationUpdatedAt,
    this.position,
    this.lastGpsFixAt,
    this.backgroundTrackingActive = false,
    this.backgroundPermissionRequired = false,
    this.locationPermissionSettingsRequired = false,
    this.locationServicesDisabled = false,
  });

  final String status;
  final String? error;
  final DateTime? lastLocationUpdatedAt;
  final Position? position;
  final DateTime? lastGpsFixAt;
  final bool backgroundTrackingActive;
  final bool backgroundPermissionRequired;
  final bool locationPermissionSettingsRequired;
  final bool locationServicesDisabled;

  bool get isOnline => status == 'online';
  bool get isLocationStale {
    if (lastLocationUpdatedAt == null) return true;
    final age = DateTime.now().difference(lastLocationUpdatedAt!.toLocal());
    return age.isNegative || age > const Duration(minutes: 1);
  }

  bool get isGpsFixStale {
    if (lastGpsFixAt == null) return true;
    final age = DateTime.now().difference(lastGpsFixAt!.toLocal());
    return age.isNegative || age > const Duration(seconds: 45);
  }

  RiderStatusState copyWith({
    String? status,
    String? error,
    bool clearError = false,
    DateTime? lastLocationUpdatedAt,
    bool clearLastLocationUpdatedAt = false,
    Position? position,
    bool clearPosition = false,
    DateTime? lastGpsFixAt,
    bool clearLastGpsFixAt = false,
    bool? backgroundTrackingActive,
    bool? backgroundPermissionRequired,
    bool? locationPermissionSettingsRequired,
    bool? locationServicesDisabled,
  }) {
    return RiderStatusState(
      status: status ?? this.status,
      error: clearError ? null : error ?? this.error,
      lastLocationUpdatedAt: clearLastLocationUpdatedAt
          ? null
          : lastLocationUpdatedAt ?? this.lastLocationUpdatedAt,
      position: clearPosition ? null : position ?? this.position,
      lastGpsFixAt: clearLastGpsFixAt
          ? null
          : lastGpsFixAt ?? this.lastGpsFixAt,
      backgroundTrackingActive:
          backgroundTrackingActive ?? this.backgroundTrackingActive,
      backgroundPermissionRequired:
          backgroundPermissionRequired ?? this.backgroundPermissionRequired,
      locationPermissionSettingsRequired:
          locationPermissionSettingsRequired ??
          this.locationPermissionSettingsRequired,
      locationServicesDisabled:
          locationServicesDisabled ?? this.locationServicesDisabled,
    );
  }
}

/// Shares fresh GPS fixes while online; server timestamps only advance after a
/// newly received fix has been uploaded successfully.
class RiderStatusController extends Notifier<RiderStatusState> {
  Timer? _pollTimer;
  Timer? _locationPollTimer;
  StreamSubscription<Position>? _positionSubscription;
  AppLifecycleListener? _lifecycleListener;
  bool _backgroundOptIn = false;
  bool _uploadInProgress = false;
  bool _positionRequestInProgress = false;
  Position? _pendingPosition;

  @override
  RiderStatusState build() {
    _lifecycleListener = AppLifecycleListener(onResume: _onResume);
    ref.onDispose(() {
      _pollTimer?.cancel();
      _locationPollTimer?.cancel();
      _positionSubscription?.cancel();
      _lifecycleListener?.dispose();
    });
    return const RiderStatusState(status: 'offline');
  }

  Future<void> syncFromProfile() async {
    try {
      final profile = await ref.read(riderRepositoryProvider).rider();
      final wasOnline = state.isOnline;
      state = state.copyWith(
        status: profile.isOnline ? 'online' : 'offline',
        lastLocationUpdatedAt: profile.lastLocationUpdatedAt,
        clearLastLocationUpdatedAt: !profile.isOnline,
        clearError: true,
        backgroundTrackingActive: false,
        backgroundPermissionRequired: false,
      );
      if (!profile.isOnline) {
        await _stopTracking();
        _backgroundOptIn = false;
      } else {
        if (!wasOnline) _backgroundOptIn = false;
        await _startTracking();
        _startPollLoop();
      }
    } catch (e) {
      state = state.copyWith(error: 'Could not load rider status: $e');
    }
  }

  Future<String?> goOnline({bool enableBackground = false}) async {
    _backgroundOptIn =
        enableBackground && defaultTargetPlatform == TargetPlatform.android;
    try {
      final position = await _getCurrentPosition();
      final locationUpdatedAt = await ref
          .read(riderRepositoryProvider)
          .sendLocation(
            latitude: position.latitude,
            longitude: position.longitude,
            accuracy: position.accuracy,
            speed: position.speed,
            heading: position.heading,
          );
      await ref.read(riderRepositoryProvider).setStatus(status: 'online');
      state = RiderStatusState(
        status: 'online',
        lastLocationUpdatedAt: locationUpdatedAt,
        position: position,
        lastGpsFixAt: position.timestamp,
      );
      await _startTracking();
      _startPollLoop();
      return null;
    } catch (e) {
      _backgroundOptIn = false;
      state = state.copyWith(
        error: '$e',
        backgroundTrackingActive: false,
        backgroundPermissionRequired: false,
      );
      return '$e';
    }
  }

  Future<String?> goOffline() async {
    try {
      await ref.read(riderRepositoryProvider).setStatus(status: 'offline');
      state = const RiderStatusState(status: 'offline');
      await _stopTracking();
      _backgroundOptIn = false;
      return null;
    } catch (e) {
      state = state.copyWith(error: '$e');
      return '$e';
    }
  }

  Future<void> openAppSettings() async {
    await Geolocator.openAppSettings();
  }

  Future<void> openLocationSettings() async {
    await Geolocator.openLocationSettings();
  }

  void _startPollLoop() {
    _pollTimer?.cancel();
    _locationPollTimer?.cancel();
    _pollTimer = Timer.periodic(const Duration(seconds: 10), (_) {
      if (state.isOnline) ref.invalidate(deliveryRequestsProvider);
    });
    _locationPollTimer = Timer.periodic(const Duration(seconds: 30), (_) {
      if (state.isOnline) unawaited(_refreshCurrentPosition());
    });
    ref.invalidate(deliveryRequestsProvider);
  }

  Future<void> _stopTracking() async {
    _pollTimer?.cancel();
    _pollTimer = null;
    _locationPollTimer?.cancel();
    _locationPollTimer = null;
    final subscription = _positionSubscription;
    _positionSubscription = null;
    await subscription?.cancel();
  }

  Future<void> _startTracking() async {
    if (!await Geolocator.isLocationServiceEnabled()) {
      final subscription = _positionSubscription;
      _positionSubscription = null;
      await subscription?.cancel();
      state = state.copyWith(
        error: 'Location services are off. Turn on GPS to share your location.',
        locationServicesDisabled: true,
      );
      return;
    }
    state = state.copyWith(locationServicesDisabled: false);

    var permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
    }
    if (permission == LocationPermission.denied ||
        permission == LocationPermission.deniedForever) {
      final subscription = _positionSubscription;
      _positionSubscription = null;
      await subscription?.cancel();
      state = state.copyWith(
        error: 'Location permission is required to share your location.',
        locationPermissionSettingsRequired:
            permission == LocationPermission.deniedForever,
      );
      return;
    }
    state = state.copyWith(locationPermissionSettingsRequired: false);

    final backgroundGranted =
        _backgroundOptIn &&
        defaultTargetPlatform == TargetPlatform.android &&
        permission == LocationPermission.always;
    final backgroundPermissionRequired = _backgroundOptIn && !backgroundGranted;
    final settings = _locationSettings(backgroundGranted);

    await _positionSubscription?.cancel();
    _positionSubscription =
        Geolocator.getPositionStream(locationSettings: settings).listen(
          (position) => unawaited(_handlePosition(position)),
          onError: (Object error) {
            state = state.copyWith(
              error: 'GPS updates stopped: $error',
              backgroundTrackingActive: false,
            );
          },
        );
    state = state.copyWith(
      clearError: true,
      backgroundTrackingActive: backgroundGranted,
      backgroundPermissionRequired: backgroundPermissionRequired,
    );
    if (state.isGpsFixStale) {
      try {
        await _handlePosition(await _getCurrentPosition());
      } catch (e) {
        state = state.copyWith(error: 'Could not refresh GPS location: $e');
      }
    }
  }

  LocationSettings _locationSettings(
    bool backgroundGranted, {
    Duration? timeLimit,
  }) {
    if (defaultTargetPlatform == TargetPlatform.android) {
      return AndroidSettings(
        accuracy: LocationAccuracy.high,
        distanceFilter: 5,
        intervalDuration: const Duration(seconds: 10),
        timeLimit: timeLimit,
        foregroundNotificationConfig: backgroundGranted
            ? const ForegroundNotificationConfig(
                notificationTitle: 'HalalDelivery location sharing',
                notificationText:
                    'Your location is shared while you are online.',
                notificationChannelName: 'Driver location sharing',
                setOngoing: true,
              )
            : null,
      );
    }
    return LocationSettings(
      accuracy: LocationAccuracy.high,
      distanceFilter: 5,
      timeLimit: timeLimit,
    );
  }

  Future<Position> _getCurrentPosition() async {
    if (!await Geolocator.isLocationServiceEnabled()) {
      state = state.copyWith(locationServicesDisabled: true);
      throw StateError('Enable location services to go online.');
    }
    state = state.copyWith(locationServicesDisabled: false);

    var permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
    }
    if (_backgroundOptIn &&
        defaultTargetPlatform == TargetPlatform.android &&
        permission == LocationPermission.whileInUse) {
      final backgroundPermission = await Geolocator.requestPermission();
      if (backgroundPermission == LocationPermission.always) {
        permission = backgroundPermission;
      }
    }
    if (permission == LocationPermission.denied ||
        permission == LocationPermission.deniedForever) {
      state = state.copyWith(
        locationPermissionSettingsRequired:
            permission == LocationPermission.deniedForever,
      );
      throw StateError('Location permission is required to go online.');
    }
    state = state.copyWith(locationPermissionSettingsRequired: false);
    if (_backgroundOptIn &&
        defaultTargetPlatform == TargetPlatform.android &&
        permission != LocationPermission.always) {
      state = state.copyWith(backgroundPermissionRequired: true);
    }
    final position = await Geolocator.getCurrentPosition(
      locationSettings: _locationSettings(
        _backgroundOptIn &&
            defaultTargetPlatform == TargetPlatform.android &&
            permission == LocationPermission.always,
        timeLimit: const Duration(seconds: 20),
      ),
    );
    final age = DateTime.now().difference(position.timestamp.toLocal());
    if (age.isNegative || age > const Duration(minutes: 1)) {
      throw StateError(
        'The latest GPS fix is stale. Wait for a fresh location signal.',
      );
    }
    return position;
  }

  Future<void> _handlePosition(Position position) async {
    if (!state.isOnline) return;
    final fixTime = position.timestamp;
    final age = DateTime.now().difference(fixTime.toLocal());
    if (age.isNegative || age > const Duration(minutes: 1)) {
      state = state.copyWith(
        error: 'GPS fix is stale. Waiting for a fresh location before sharing.',
      );
      return;
    }
    state = state.copyWith(
      position: position,
      lastGpsFixAt: fixTime,
      clearError: true,
    );
    if (_uploadInProgress) {
      _pendingPosition = position;
      return;
    }

    _uploadInProgress = true;
    try {
      var positionToUpload = position;
      while (state.isOnline) {
        _pendingPosition = null;
        try {
          final updatedAt = await ref
              .read(riderRepositoryProvider)
              .sendLocation(
                latitude: positionToUpload.latitude,
                longitude: positionToUpload.longitude,
                accuracy: positionToUpload.accuracy,
                speed: positionToUpload.speed,
                heading: positionToUpload.heading,
              );
          state = state.copyWith(
            lastLocationUpdatedAt: updatedAt,
            clearLastLocationUpdatedAt: updatedAt == null,
            clearError: true,
          );
        } catch (e) {
          state = state.copyWith(
            error: 'Could not upload the latest GPS fix: $e',
          );
          break;
        }
        final pending = _pendingPosition;
        if (pending == null) break;
        positionToUpload = pending;
      }
    } finally {
      _uploadInProgress = false;
    }
  }

  Future<void> _refreshCurrentPosition() async {
    if (_positionRequestInProgress || !state.isOnline) return;
    _positionRequestInProgress = true;
    try {
      if (!await Geolocator.isLocationServiceEnabled()) {
        state = state.copyWith(
          error:
              'Location services are off. Turn on GPS to share your location.',
          locationServicesDisabled: true,
        );
        return;
      }
      state = state.copyWith(locationServicesDisabled: false);
      final position = await _getCurrentPosition();
      final fixTime = position.timestamp.toLocal();
      final fixAge = DateTime.now().difference(fixTime);
      if (fixAge.isNegative ||
          fixAge > const Duration(minutes: 1) ||
          fixTime == state.lastGpsFixAt?.toLocal()) {
        return;
      }
      await _handlePosition(position);
    } catch (e) {
      state = state.copyWith(error: 'Could not refresh GPS location: $e');
    } finally {
      _positionRequestInProgress = false;
    }
  }

  Future<void> _onResume() async {
    if (!state.isOnline) return;
    try {
      await _startTracking();
      if (_backgroundOptIn &&
          defaultTargetPlatform == TargetPlatform.android &&
          state.backgroundPermissionRequired) {
        state = state.copyWith(
          error:
              'Allow location all the time in app settings to enable background sharing.',
        );
      }
    } catch (e) {
      state = state.copyWith(error: 'Could not resume GPS updates: $e');
    }
  }
}

final riderStatusControllerProvider =
    NotifierProvider<RiderStatusController, RiderStatusState>(
      RiderStatusController.new,
    );
