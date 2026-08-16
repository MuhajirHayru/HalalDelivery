import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/models/food.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class CartPage extends ConsumerWidget {
  const CartPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final cart = ref.watch(cartControllerProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Your cart')),
      body: cart.isEmpty
          ? Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.shopping_cart_outlined, size: 56, color: Colors.grey),
                  const SizedBox(height: 12),
                  const Text('Your cart is empty', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                  const SizedBox(height: 4),
                  const Text('Browse restaurants and add something halal.', style: TextStyle(color: Colors.grey)),
                  const SizedBox(height: 16),
                  FilledButton.tonal(onPressed: () => context.go('/'), child: const Text('Browse restaurants')),
                ],
              ),
            )
          : Column(
              children: [
                if (cart.restaurantName != null)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
                    child: Row(
                      children: [
                        const Icon(Icons.storefront_outlined, size: 16, color: Colors.grey),
                        const SizedBox(width: 6),
                        Text('Ordering from ${cart.restaurantName}', style: const TextStyle(color: Colors.grey, fontSize: 13)),
                      ],
                    ),
                  ),
                Expanded(
                  child: ListView.separated(
                    padding: const EdgeInsets.all(16),
                    itemCount: cart.lines.length,
                    separatorBuilder: (_, _) => const SizedBox(height: 10),
                    itemBuilder: (_, i) => _CartLineTile(line: cart.lines[i]),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
                  decoration: const BoxDecoration(color: Colors.white, border: Border(top: BorderSide(color: Color(0xFFE8EAE6)))),
                  child: Column(
                    children: [
                      Row(
                        children: [
                          const Text('Subtotal', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                          const Spacer(),
                          Text('${cart.subtotal.toStringAsFixed(0)} ETB', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                        ],
                      ),
                      const SizedBox(height: 8),
                      const Text('Delivery fee and taxes are calculated at checkout.', style: TextStyle(color: Colors.grey, fontSize: 12)),
                      const SizedBox(height: 12),
                      FilledButton(
                        onPressed: () => context.push('/checkout'),
                        child: const Text('Checkout'),
                      ),
                    ],
                  ),
                ),
              ],
            ),
    );
  }
}

class _CartLineTile extends ConsumerWidget {
  const _CartLineTile({required this.line});
  final CartLine line;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(line.food.name, style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w600)),
                  if (line.size != null) Text(line.size!.name, style: const TextStyle(color: Colors.grey, fontSize: 12)),
                  if (line.addons.isNotEmpty)
                    Text(line.addons.map((a) => a.name).join(', '), style: const TextStyle(color: Colors.grey, fontSize: 12)),
                  const SizedBox(height: 6),
                  Text('${line.unitPrice.toStringAsFixed(0)} ETB each', style: const TextStyle(color: Colors.grey, fontSize: 12)),
                ],
              ),
            ),
            Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Row(
                  children: [
                    _MiniQtyButton(
                      icon: Icons.remove,
                      onTap: () {
                        final controller = ref.read(cartControllerProvider.notifier);
                        if (line.quantity <= 1) {
                          controller.remove(line.key);
                        } else {
                          controller.setQuantity(line.key, line.quantity - 1);
                        }
                      },
                    ),
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 10),
                      child: Text('${line.quantity}', style: const TextStyle(fontWeight: FontWeight.w700)),
                    ),
                    _MiniQtyButton(
                      icon: Icons.add,
                      onTap: () => ref.read(cartControllerProvider.notifier).setQuantity(line.key, line.quantity + 1),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text('${line.lineTotal.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w700)),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _MiniQtyButton extends StatelessWidget {
  const _MiniQtyButton({required this.icon, required this.onTap});
  final IconData icon;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(8),
      child: Container(
        width: 30,
        height: 30,
        decoration: BoxDecoration(color: const Color(0xFFEAF3EE), borderRadius: BorderRadius.circular(8)),
        child: Icon(icon, size: 16, color: AppTheme.brandGreen),
      ),
    );
  }
}
