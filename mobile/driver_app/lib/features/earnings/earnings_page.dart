import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/models/rider.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class EarningsPage extends ConsumerWidget {
  const EarningsPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final stats = ref.watch(statsProvider);
    final wallet = ref.watch(walletBalanceProvider);

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
              child: Text('Earnings', style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800)),
            ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                children: [
                  stats.when(
                    loading: () => const Padding(padding: EdgeInsets.all(32), child: Center(child: CircularProgressIndicator())),
                    error: (e, _) => Padding(
                      padding: const EdgeInsets.all(24),
                      child: Text('$e', textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
                    ),
                    data: (s) => _StatsCard(stats: s),
                  ),
                  const SizedBox(height: 12),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Row(
                        children: [
                          const Icon(Icons.account_balance_wallet_outlined, color: AppTheme.brandGreen),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Text('Wallet balance', style: TextStyle(color: Colors.grey, fontSize: 12)),
                                wallet.when(
                                  loading: () => const Text('—', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
                                  error: (_, _) => const Text('—', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
                                  data: (b) => Text('${b.toStringAsFixed(2)} ETB', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
                                ),
                              ],
                            ),
                          ),
                          const FilledButton.tonal(onPressed: _withdraw, child: Text('Withdraw')),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Payouts are settled weekly to your registered account. Tap Withdraw to request an early payout.',
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Colors.grey),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  static void _withdraw() {}
}

class _StatsCard extends StatelessWidget {
  const _StatsCard({required this.stats});
  final DeliveryStats stats;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: const LinearGradient(colors: [AppTheme.brandGreen, Color(0xFF14603A)]),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Total earnings', style: TextStyle(color: Colors.white70, fontSize: 13)),
          Text('${stats.totalEarnings.toStringAsFixed(0)} ETB', style: const TextStyle(color: Colors.white, fontSize: 32, fontWeight: FontWeight.w800)),
          const SizedBox(height: 16),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              _Metric(label: 'Today', value: '${stats.earningsToday.toStringAsFixed(0)} ETB'),
              _Metric(label: 'This week', value: '${stats.earningsThisWeek.toStringAsFixed(0)} ETB'),
              _Metric(label: 'Deliveries', value: '${stats.totalDeliveries}'),
              _Metric(label: 'Rating', value: stats.rating > 0 ? stats.rating.toStringAsFixed(1) : '—'),
            ],
          ),
        ],
      ),
    );
  }
}

class _Metric extends StatelessWidget {
  const _Metric({required this.label, required this.value});
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(value, style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w800, fontSize: 15)),
        Text(label, style: const TextStyle(color: Colors.white70, fontSize: 12)),
      ],
    );
  }
}
