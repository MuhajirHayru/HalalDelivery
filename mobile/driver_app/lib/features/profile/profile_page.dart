import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../dispatch/rider_controller.dart';
import '../feature_providers.dart';

class ProfilePage extends ConsumerWidget {
  const ProfilePage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final profile = ref.watch(riderProfileProvider);

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            profile.when(
              loading: () => const Padding(padding: EdgeInsets.all(32), child: Center(child: CircularProgressIndicator())),
              error: (e, _) => Padding(
                padding: const EdgeInsets.all(24),
                child: Text('$e', textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
              ),
              data: (p) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      CircleAvatar(
                        radius: 28,
                        backgroundColor: AppTheme.brandGreen,
                        child: Text(
                          p.fullName != null && p.fullName!.isNotEmpty ? p.fullName![0].toUpperCase() : 'R',
                          style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(p.fullName ?? 'Rider', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
                            Text(p.email ?? '', style: const TextStyle(color: Colors.grey)),
                          ],
                        ),
                      ),
                      IconButton(
                        onPressed: () => ref.invalidate(riderProfileProvider),
                        icon: const Icon(Icons.refresh, color: Colors.grey),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  if (!p.isVerified)
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(color: const Color(0xFFFFF6E0), borderRadius: BorderRadius.circular(12)),
                      child: const Row(
                        children: [
                          Icon(Icons.verified_user_outlined, color: Color(0xFF9A6B00)),
                          SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              'Your profile is pending verification. You can still deliver while we review your documents.',
                              style: TextStyle(color: Color(0xFF7A5400), fontSize: 13),
                            ),
                          ),
                        ],
                      ),
                    ),
                  const SizedBox(height: 16),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceAround,
                        children: [
                          _ProfileStat(label: 'Deliveries', value: '${p.totalDeliveries}'),
                          _ProfileStat(label: 'Rating', value: p.ratingAvg > 0 ? p.ratingAvg.toStringAsFixed(1) : '—'),
                          _ProfileStat(label: 'Vehicle', value: p.vehicleType.isEmpty ? '—' : p.vehicleType),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            _MenuItem(icon: Icons.history, label: 'Delivery history', onTap: () => context.go('/history')),
            _MenuItem(icon: Icons.payments_outlined, label: 'Earnings', onTap: () => context.go('/earnings')),
            _MenuItem(icon: Icons.notifications_none, label: 'Notifications', onTap: () => context.push('/profile/notifications')),
            _MenuItem(icon: Icons.directions_bike_outlined, label: 'Vehicle & license', onTap: () => _editVehicle(context, ref)),
            _MenuItem(icon: Icons.lock_outline, label: 'Change password', onTap: () => context.push('/profile/change-password')),
            _MenuItem(icon: Icons.support_agent, label: 'Support', onTap: () => context.push('/support')),
            const SizedBox(height: 20),
            OutlinedButton.icon(
              onPressed: () => _signOut(context, ref),
              style: OutlinedButton.styleFrom(foregroundColor: const Color(0xFFC62828), side: const BorderSide(color: Color(0xFFE3B4B4))),
              icon: const Icon(Icons.logout),
              label: const Text('Sign out'),
            ),
          ],
        ),
      ),
    );
  }

  void _editVehicle(BuildContext context, WidgetRef ref) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (_) => _VehicleSheet(onSaved: () => ref.invalidate(riderProfileProvider)),
    );
  }

  Future<void> _signOut(BuildContext context, WidgetRef ref) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Sign out?'),
        content: const Text('You\'ll go offline and stop receiving deliveries.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Sign out'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;
    await ref.read(riderStatusControllerProvider.notifier).goOffline();
    await ref.read(authControllerProvider.notifier).logout();
    if (context.mounted) context.go('/login');
  }
}

class _ProfileStat extends StatelessWidget {
  const _ProfileStat({required this.label, required this.value});
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Text(value, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
        Text(label, style: const TextStyle(color: Colors.grey, fontSize: 12)),
      ],
    );
  }
}

class _MenuItem extends StatelessWidget {
  const _MenuItem({required this.icon, required this.label, required this.onTap});
  final IconData icon;
  final String label;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        onTap: onTap,
        leading: Icon(icon, color: AppTheme.brandGreen),
        title: Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
        trailing: const Icon(Icons.chevron_right, color: Colors.grey),
      ),
    );
  }
}

class _VehicleSheet extends ConsumerStatefulWidget {
  const _VehicleSheet({required this.onSaved});
  final VoidCallback onSaved;

  @override
  ConsumerState<_VehicleSheet> createState() => _VehicleSheetState();
}

class _VehicleSheetState extends ConsumerState<_VehicleSheet> {
  final _vehicle = TextEditingController();
  final _license = TextEditingController();
  bool _busy = false;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom, left: 20, right: 20, top: 16),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('Vehicle & license', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 16),
          TextField(
            controller: _vehicle,
            decoration: const InputDecoration(labelText: 'Vehicle type', hintText: 'e.g. Motorcycle, Bicycle, Car'),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _license,
            decoration: const InputDecoration(labelText: 'License number'),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy
                ? null
                : () async {
                    final messenger = ScaffoldMessenger.of(context);
                    final navigator = Navigator.of(context);
                    setState(() => _busy = true);
                    try {
                      await ref.read(riderRepositoryProvider).updateProfile(
                            vehicleType: _vehicle.text.trim(),
                            licenseNumber: _license.text.trim(),
                          );
                      widget.onSaved();
                      if (mounted) navigator.pop();
                    } catch (e) {
                      if (mounted) {
                        setState(() => _busy = false);
                        messenger.showSnackBar(SnackBar(content: Text('Could not save: $e')));
                      }
                    }
                  },
            child: _busy
                ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                : const Text('Save'),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}
