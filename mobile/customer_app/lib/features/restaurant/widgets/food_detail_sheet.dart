import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/config/app_config.dart';
import '../../../core/models/food.dart';
import '../../../theme/app_theme.dart';
import '../../feature_providers.dart';

/// Bottom sheet shown when tapping a food item: shows details, size/add-on
/// selection and adds the configured line to the cart.
Future<void> showFoodDetailSheet(BuildContext context, WidgetRef ref, Food food, {bool canOrder = true}) {
  return showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.white,
    shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
    builder: (_) => _FoodDetailSheet(food: food, canOrder: canOrder),
  );
}

class _FoodDetailSheet extends ConsumerStatefulWidget {
  const _FoodDetailSheet({required this.food, required this.canOrder});
  final Food food;
  final bool canOrder;

  @override
  ConsumerState<_FoodDetailSheet> createState() => _FoodDetailSheetState();
}

class _FoodDetailSheetState extends ConsumerState<_FoodDetailSheet> {
  int _quantity = 1;
  FoodSize? _size;
  final Set<FoodAddon> _addons = {};

  @override
  Widget build(BuildContext context) {
    final food = widget.food;

    final sizePrice = _size?.priceAdjustment ?? 0;
    final addonsPrice = _addons.fold<double>(0, (s, a) => s + a.price);
    final unitPrice = food.displayPrice + sizePrice + addonsPrice;
    final subtotal = unitPrice * _quantity;

    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Center(
              child: Container(
                width: 40,
                height: 4,
                decoration: BoxDecoration(color: const Color(0xFFD8DBD7), borderRadius: BorderRadius.circular(2)),
              ),
            ),
            const SizedBox(height: 16),
            if (food.image != null && food.image!.isNotEmpty)
              ClipRRect(
                borderRadius: BorderRadius.circular(14),
                child: SizedBox(
                  width: double.infinity,
                  height: 160,
                  child: Image.network(AppConfig.resolveMedia(food.image), fit: BoxFit.cover, errorBuilder: (_, _, _) => const SizedBox.shrink()),
                ),
              ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: Text(food.name, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
                ),
                if (food.isVegetarian) const _VegMark(),
              ],
            ),
            if (food.shortDescription != null)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(food.shortDescription!, style: const TextStyle(color: Colors.grey)),
              ),
            if (food.fullDescription != null && food.fullDescription!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(food.fullDescription!, style: const TextStyle(color: Colors.grey, fontSize: 13)),
              ),
            const SizedBox(height: 12),
            if (food.isHalal)
              const Padding(
                padding: EdgeInsets.only(bottom: 12),
                child: Row(
                  children: [
                    Icon(Icons.verified, size: 16, color: Color(0xFF006B3F)),
                    SizedBox(width: 4),
                    Text('100% Halal', style: TextStyle(color: Color(0xFF006B3F), fontSize: 12, fontWeight: FontWeight.w600)),
                  ],
                ),
              ),

            if (food.sizes.isNotEmpty) ...[
              const _SectionLabel('Size'),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final size in food.sizes)
                    ChoiceChip(
                      label: Text(size.isDefault && _size == null
                          ? size.name
                          : size.priceAdjustment == 0
                              ? size.name
                              : '${size.name} (+${size.priceAdjustment.toStringAsFixed(0)})'),
                      selected: _size?.id == size.id,
                      onSelected: (_) => setState(() => _size = size),
                    ),
                ],
              ),
              const SizedBox(height: 12),
            ],

            if (food.addons.isNotEmpty) ...[
              const _SectionLabel('Add-ons'),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final addon in food.addons)
                    FilterChip(
                      label: Text(addon.price == 0 ? addon.name : '${addon.name} (+${addon.price.toStringAsFixed(0)})'),
                      selected: _addons.contains(addon),
                      onSelected: (sel) => setState(() {
                        if (sel) {
                          _addons.add(addon);
                        } else {
                          _addons.remove(addon);
                        }
                      }),
                    ),
                ],
              ),
              const SizedBox(height: 12),
            ],

            Row(
              children: [
                Text('Quantity', style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                const Spacer(),
                _QtyButton(icon: Icons.remove, onTap: _quantity > 1 ? () => setState(() => _quantity--) : null),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: Text('$_quantity', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                ),
                _QtyButton(icon: Icons.add, onTap: _quantity < food.maxOrderQuantity ? () => setState(() => _quantity++) : null),
              ],
            ),
            const SizedBox(height: 16),
            if (!widget.canOrder)
              Container(
                padding: const EdgeInsets.all(12),
                margin: const EdgeInsets.only(bottom: 12),
                decoration: BoxDecoration(
                  color: const Color(0xFFFFECEA),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: const Color(0xFFE8B4AE)),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.lock_clock, size: 18, color: Color(0xFFB3261E)),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'This restaurant is closed and not accepting new orders.',
                        style: TextStyle(color: Color(0xFFB3261E), fontSize: 13, fontWeight: FontWeight.w600),
                      ),
                    ),
                  ],
                ),
              ),
            FilledButton(
              onPressed: widget.canOrder
                  ? () {
                      ref.read(cartControllerProvider.notifier).add(
                            food,
                            size: _size,
                            addons: _addons.toList(),
                            quantity: _quantity,
                          );
                      Navigator.of(context).pop();
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text('Added ${_quantity > 1 ? '$_quantity × ' : ''}${food.name} to cart'),
                          duration: const Duration(seconds: 2),
                        ),
                      );
                    }
                  : null,
              child: Text(widget.canOrder ? 'Add · ${subtotal.toStringAsFixed(0)} ETB' : 'Restaurant closed'),
            ),
          ],
        ),
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel(this.text);
  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Text(text, style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
    );
  }
}

class _QtyButton extends StatelessWidget {
  const _QtyButton({required this.icon, required this.onTap});
  final IconData icon;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Container(
        width: 36,
        height: 36,
        decoration: BoxDecoration(
          color: onTap == null ? const Color(0xFFF0F1EF) : const Color(0xFFEAF3EE),
          borderRadius: BorderRadius.circular(10),
        ),
        child: Icon(icon, size: 18, color: onTap == null ? Colors.grey : AppTheme.brandGreen),
      ),
    );
  }
}

class _VegMark extends StatelessWidget {
  const _VegMark();
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 18,
      height: 18,
      decoration: BoxDecoration(border: Border.all(color: AppTheme.brandGreen, width: 1.5), borderRadius: BorderRadius.circular(4)),
      child: Center(
        child: Container(
          width: 8,
          height: 8,
          decoration: const BoxDecoration(color: AppTheme.brandGreen, shape: BoxShape.circle),
        ),
      ),
    );
  }
}
