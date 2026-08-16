import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/config/app_config.dart';
import '../../core/models/food.dart';
import '../../core/models/restaurant.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';
import 'widgets/food_detail_sheet.dart';

class RestaurantMenuPage extends ConsumerWidget {
  const RestaurantMenuPage({super.key, required this.restaurantId});

  final int restaurantId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final menu = ref.watch(restaurantMenuProvider(restaurantId));

    return Scaffold(
      body: menu.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, _) => Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.cloud_off, size: 48, color: Colors.grey),
              const SizedBox(height: 12),
              const Text('Unable to load menu.', style: TextStyle(color: Colors.grey)),
              const SizedBox(height: 16),
              FilledButton.tonal(
                onPressed: () => ref.invalidate(restaurantMenuProvider(restaurantId)),
                child: const Text('Try Again'),
              ),
            ],
          ),
        ),
        data: (data) {
          final canOrder = data.restaurant.isOpenNow && data.restaurant.acceptsOrders;
          if (data.foods.isEmpty) {
            return _buildScaffold(
              context,
              restaurant: data.restaurant,
              slivers: const [
                SliverToBoxAdapter(
                  child: Padding(
                    padding: EdgeInsets.all(48),
                    child: Center(child: Text('No menu items yet.', style: TextStyle(color: Colors.grey))),
                  ),
                ),
              ],
            );
          }
          return _buildScaffold(
            context,
            restaurant: data.restaurant,
            slivers: [
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
                sliver: SliverList.list(
                  children: [
                    for (final category in data.categories)
                      _CategorySection(
                        categoryName: category.name,
                        canOrder: canOrder,
                        foods: data.foods.where((f) => f.category?.id == category.id).toList(),
                        onTap: (food) => showFoodDetailSheet(context, ref, food, canOrder: canOrder),
                      ),
                  ],
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  Widget _buildScaffold(BuildContext context, {required Restaurant restaurant, required List<Widget> slivers}) {
    final canOrder = restaurant.isOpenNow && restaurant.acceptsOrders;
    return CustomScrollView(
      slivers: [
        SliverAppBar(
          pinned: true,
          expandedHeight: 210,
          title: Text(restaurant.name, maxLines: 1, overflow: TextOverflow.ellipsis),
          flexibleSpace: FlexibleSpaceBar(
            background: Stack(
              fit: StackFit.expand,
              children: [
                _CoverImage(restaurant: restaurant),
                const DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: [Colors.transparent, Colors.black38],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
        SliverToBoxAdapter(child: _RestaurantHero(restaurant: restaurant)),
        if (!canOrder)
          const SliverToBoxAdapter(
            child: Padding(
              padding: EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: _ClosedBanner(),
            ),
          ),
        ...slivers,
      ],
    );
  }
}

class _ClosedBanner extends StatelessWidget {
  const _ClosedBanner();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: const Color(0xFFFFECEA),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFE8B4AE)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.lock_clock, size: 20, color: Color(0xFFB3261E)),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Restaurant Closed',
                  style: TextStyle(color: Color(0xFFB3261E), fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 2),
                Text(
                  'This restaurant is currently not accepting new orders. Please check again later.',
                  style: TextStyle(color: Colors.grey.shade700, fontSize: 13),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _CoverImage extends StatelessWidget {
  const _CoverImage({required this.restaurant});
  final Restaurant restaurant;

  @override
  Widget build(BuildContext context) {
    final path = restaurant.coverImage ?? restaurant.logo;
    if (path == null || path.isEmpty) {
      return const _CoverPlaceholder();
    }
    return Image.network(
      AppConfig.resolveMedia(path),
      fit: BoxFit.cover,
      loadingBuilder: (_, child, progress) =>
          progress == null ? child : const _CoverPlaceholder(),
      errorBuilder: (_, _, _) => const _CoverPlaceholder(),
    );
  }
}

class _CoverPlaceholder extends StatelessWidget {
  const _CoverPlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFE9EEE9),
        child: Center(child: Icon(Icons.restaurant, size: 56, color: AppTheme.brandGreen)),
      );
}

class _RestaurantHero extends StatelessWidget {
  const _RestaurantHero({required this.restaurant});
  final Restaurant restaurant;

  @override
  Widget build(BuildContext context) {
    final locationParts = [restaurant.street, restaurant.city, restaurant.zone]
        .whereType<String>()
        .where((s) => s.isNotEmpty)
        .toList();
    final delivery = restaurant.deliveryFee == null
        ? null
        : (restaurant.deliveryFee == 0 ? 'Free delivery' : '${restaurant.deliveryFee!.toStringAsFixed(0)} ETB delivery');
    final prep = restaurant.estimatedPrepTime == null ? null : '${restaurant.estimatedPrepTime} min';
    final minOrder = restaurant.minimumOrder == null ? null : 'Min ${restaurant.minimumOrder!.toStringAsFixed(0)} ETB';

    return Container(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Transform.translate(
            offset: const Offset(0, -34),
            child: _HeroLogo(restaurant: restaurant),
          ),
          Row(
            children: [
              Flexible(
                child: Text(
                  restaurant.name,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800),
                ),
              ),
              const SizedBox(width: 6),
              if (restaurant.halalCertified)
                const Icon(Icons.verified, size: 20, color: Color(0xFF006B3F)),
            ],
          ),
          const SizedBox(height: 6),
          Row(
            children: [
              const Icon(Icons.star, size: 16, color: Color(0xFFB8860B)),
              const SizedBox(width: 3),
              Text(
                restaurant.rating.toStringAsFixed(1),
                style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
              ),
              if (restaurant.reviewCount > 0) ...[
                const SizedBox(width: 4),
                Text('(${restaurant.reviewCount} reviews)', style: const TextStyle(color: Colors.grey, fontSize: 13)),
              ],
              const SizedBox(width: 10),
              if (restaurant.cuisineLabel.isNotEmpty)
                Text(restaurant.cuisineLabel, style: const TextStyle(color: Colors.grey, fontSize: 13)),
            ],
          ),
          if (locationParts.isNotEmpty) ...[
            const SizedBox(height: 6),
            Row(
              children: [
                Icon(Icons.place_outlined, size: 14, color: Colors.grey.shade600),
                const SizedBox(width: 3),
                Expanded(
                  child: Text(
                    locationParts.join(', '),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(color: Colors.grey.shade700, fontSize: 13),
                  ),
                ),
              ],
            ),
          ],
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            children: [
              _InfoPill(icon: Icons.schedule, text: restaurant.isOpenNow ? 'Open now' : 'Closed'),
              if (prep != null) _InfoPill(icon: Icons.timer_outlined, text: prep),
              if (delivery != null) _InfoPill(icon: Icons.delivery_dining, text: delivery),
              if (minOrder != null) _InfoPill(icon: Icons.shopping_basket_outlined, text: minOrder),
            ],
          ),
        ],
      ),
    );
  }
}

class _HeroLogo extends StatelessWidget {
  const _HeroLogo({required this.restaurant});
  final Restaurant restaurant;

  @override
  Widget build(BuildContext context) {
    final path = restaurant.logo;
    return Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(
        color: Colors.white,
        shape: BoxShape.circle,
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.15), blurRadius: 8, offset: const Offset(0, 2))],
      ),
      child: ClipOval(
        child: SizedBox(
          width: 68,
          height: 68,
          child: path != null && path.isNotEmpty
              ? Image.network(
                  AppConfig.resolveMedia(path),
                  fit: BoxFit.cover,
                  errorBuilder: (_, _, _) => const _HeroLogoPlaceholder(),
                )
              : const _HeroLogoPlaceholder(),
        ),
      ),
    );
  }
}

class _HeroLogoPlaceholder extends StatelessWidget {
  const _HeroLogoPlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFE9EEE9),
        child: Center(child: Icon(Icons.restaurant, color: AppTheme.brandGreen, size: 30)),
      );
}

class _InfoPill extends StatelessWidget {
  const _InfoPill({required this.icon, required this.text});
  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: const Color(0xFFF0F3EF),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: AppTheme.brandGreen),
          const SizedBox(width: 4),
          Text(text, style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Color(0xFF3A423B))),
        ],
      ),
    );
  }
}

class _CategorySection extends StatelessWidget {
  const _CategorySection({required this.categoryName, required this.canOrder, required this.foods, required this.onTap});

  final String categoryName;
  final bool canOrder;
  final List<Food> foods;
  final ValueChanged<Food> onTap;

  @override
  Widget build(BuildContext context) {
    if (foods.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(vertical: 8),
          child: Text(categoryName, style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
        ),
        ...foods.map((food) => _FoodTile(food: food, canOrder: canOrder, onTap: () => onTap(food))),
        const SizedBox(height: 8),
      ],
    );
  }
}

class _FoodTile extends StatelessWidget {
  const _FoodTile({required this.food, required this.canOrder, required this.onTap});
  final Food food;
  final bool canOrder;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      margin: const EdgeInsets.only(bottom: 10),
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(10),
                child: SizedBox(
                  width: 72,
                  height: 72,
                  child: food.image != null && food.image!.isNotEmpty
                      ? Image.network(AppConfig.resolveMedia(food.image), fit: BoxFit.cover, errorBuilder: (_, _, _) => const _FoodImagePlaceholder())
                      : const _FoodImagePlaceholder(),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        if (food.isVegetarian) const Padding(padding: EdgeInsets.only(right: 4), child: _VegMark()),
                        if (food.isSpicy) const Padding(padding: EdgeInsets.only(right: 4), child: Icon(Icons.local_fire_department, size: 14, color: Colors.deepOrange)),
                        Flexible(
                          child: Text(food.name, style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w600), maxLines: 1, overflow: TextOverflow.ellipsis),
                        ),
                      ],
                    ),
                    if (food.shortDescription != null && food.shortDescription!.isNotEmpty)
                      Padding(
                        padding: const EdgeInsets.only(top: 2),
                        child: Text(food.shortDescription!, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(color: Colors.grey, fontSize: 12)),
                      ),
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        Text('${food.effectivePrice.toStringAsFixed(0)} ETB', style: const TextStyle(fontWeight: FontWeight.w700)),
                        const Spacer(),
                        Container(
                          width: 28,
                          height: 28,
                          decoration: BoxDecoration(
                            color: canOrder ? AppTheme.brandGreen : const Color(0xFFC9CEC9),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Icon(canOrder ? Icons.add : Icons.block, color: Colors.white, size: 18),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _VegMark extends StatelessWidget {
  const _VegMark();
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 14,
      height: 14,
      decoration: BoxDecoration(border: Border.all(color: AppTheme.brandGreen, width: 1.5), borderRadius: BorderRadius.circular(3)),
      child: Center(
        child: Container(
          width: 6,
          height: 6,
          decoration: const BoxDecoration(color: AppTheme.brandGreen, shape: BoxShape.circle),
        ),
      ),
    );
  }
}

class _FoodImagePlaceholder extends StatelessWidget {
  const _FoodImagePlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFF0F3EF),
        child: Center(child: Icon(Icons.fastfood, color: Colors.black26)),
      );
}
