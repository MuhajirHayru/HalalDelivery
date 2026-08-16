import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/config/app_config.dart';
import '../../core/models/restaurant.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class HomePage extends ConsumerStatefulWidget {
  const HomePage({super.key});

  @override
  ConsumerState<HomePage> createState() => _HomePageState();
}

class _HomePageState extends ConsumerState<HomePage> {
  final _search = TextEditingController();
  String _query = '';

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  void _onQueryChanged(String value) {
    setState(() => _query = value.trim());
  }

  void _onSelectCategory(String? label) {
    _search.clear();
    setState(() => _query = label ?? '');
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authControllerProvider.select((s) => s.user));
    final restaurants = ref.watch(restaurantsProvider(_query));
    final cartCount = ref.watch(cartControllerProvider.select((s) => s.count));

    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
              child: Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Halal Delivery',
                          style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
                        ),
                        Text(
                          'Salam, ${user?.displayName ?? 'there'}',
                          style: const TextStyle(color: Colors.grey),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    onPressed: () => context.push('/cart'),
                    icon: const Icon(Icons.shopping_cart_outlined),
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
              child: TextField(
                controller: _search,
                onChanged: _onQueryChanged,
                decoration: InputDecoration(
                  hintText: 'Search restaurants or food',
                  prefixIcon: const Icon(Icons.search),
                  suffixIcon: _query.isNotEmpty
                      ? IconButton(icon: const Icon(Icons.clear), onPressed: () => _onSelectCategory(null))
                      : null,
                ),
              ),
            ),
            const SizedBox(height: 12),
            Expanded(
              child: restaurants.when(
                loading: () => const _HomeSkeleton(),
                error: (_, _) => _ErrorView(
                  message: 'Unable to load restaurants.',
                  onRetry: () => ref.invalidate(restaurantsProvider(_query)),
                ),
                data: (list) {
                  if (list.isEmpty) {
                    return const _EmptyView(message: 'No restaurants available yet.\nPlease check again later.');
                  }
                  return RefreshIndicator(
                    onRefresh: () async => ref.refresh(restaurantsProvider(_query)),
                    child: _RestaurantsFeed(
                      restaurants: list,
                      query: _query,
                      onSelectCategory: _onSelectCategory,
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
      floatingActionButton: cartCount > 0
          ? FloatingActionButton.extended(
              onPressed: () => context.push('/cart'),
              icon: const Icon(Icons.shopping_cart),
              label: Text('Cart · $cartCount'),
            )
          : null,
    );
  }
}

class _RestaurantsFeed extends StatelessWidget {
  const _RestaurantsFeed({
    required this.restaurants,
    required this.query,
    required this.onSelectCategory,
  });

  final List<Restaurant> restaurants;
  final String query;
  final ValueChanged<String?> onSelectCategory;

  @override
  Widget build(BuildContext context) {
    final featured = [...restaurants]..sort((a, b) {
        if (b.isOpenNow != a.isOpenNow) return b.isOpenNow ? 1 : -1;
        final byRating = b.rating.compareTo(a.rating);
        if (byRating != 0) return byRating;
        return b.reviewCount.compareTo(a.reviewCount);
      });

    final categories = <({String label, IconData icon})>[];
    for (final r in restaurants) {
      for (final c in r.cuisineTypes) {
        final label = c.trim();
        if (label.isNotEmpty && !categories.any((e) => e.label.toLowerCase() == label.toLowerCase())) {
          categories.add((label: label, icon: _categoryIcon(label)));
        }
      }
    }

    return ListView(
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
      children: [
        if (query.isEmpty) ...[
          const _SectionHeader(title: 'Featured Restaurants'),
          const SizedBox(height: 12),
          SizedBox(
            height: 224,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              itemCount: featured.length.clamp(0, 5),
              separatorBuilder: (_, _) => const SizedBox(width: 12),
              itemBuilder: (_, i) => _FeaturedCard(restaurant: featured[i]),
            ),
          ),
          const SizedBox(height: 20),
          const _SectionHeader(title: 'Explore Categories'),
          const SizedBox(height: 10),
          if (categories.isNotEmpty)
            SizedBox(
              height: 40,
              child: ListView.separated(
                scrollDirection: Axis.horizontal,
                itemCount: categories.length,
                separatorBuilder: (_, _) => const SizedBox(width: 8),
                itemBuilder: (_, i) {
                  final c = categories[i];
                  return _CategoryChip(label: c.label, icon: c.icon, onTap: () => onSelectCategory(c.label));
                },
              ),
            )
          else
            const SizedBox.shrink(),
          const SizedBox(height: 20),
          _SectionHeader(title: 'All Restaurants'),
          const SizedBox(height: 10),
        ] else ...[
          const SizedBox(height: 4),
          Text(
            'Results for "$query"',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 10),
        ],
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          itemCount: restaurants.length,
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            mainAxisExtent: 196,
            crossAxisSpacing: 12,
            mainAxisSpacing: 12,
          ),
          itemBuilder: (_, i) => _RestaurantGridCard(restaurant: restaurants[i]),
        ),
      ],
    );
  }
}

/// Icon shown for a cuisine chip.
IconData _categoryIcon(String label) {
  final l = label.toLowerCase();
  if (l.contains('burger')) return Icons.lunch_dining;
  if (l.contains('pizza')) return Icons.local_pizza;
  if (l.contains('chicken')) return Icons.local_dining;
  if (l.contains('ethiopian')) return Icons.breakfast_dining;
  if (l.contains('kebab')) return Icons.kebab_dining;
  if (l.contains('turkish') || l.contains('arabic') || l.contains('middle')) return Icons.soup_kitchen;
  if (l.contains('healthy') || l.contains('salad')) return Icons.eco;
  return Icons.restaurant_menu;
}

class _SectionHeader extends StatelessWidget {
  const _SectionHeader({required this.title});
  final String title;

  @override
  Widget build(BuildContext context) {
    return Text(
      title,
      style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800, fontSize: 17),
    );
  }
}

class _CategoryChip extends StatelessWidget {
  const _CategoryChip({required this.label, required this.icon, required this.onTap});
  final String label;
  final IconData icon;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(20),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 14),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: const Color(0xFFE2E4E0)),
        ),
        child: Row(
          children: [
            Icon(icon, size: 16, color: AppTheme.brandGreen),
            const SizedBox(width: 6),
            Text(label, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
          ],
        ),
      ),
    );
  }
}

class _FeaturedCard extends StatelessWidget {
  const _FeaturedCard({required this.restaurant});
  final Restaurant restaurant;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => context.push('/restaurants/${restaurant.id}'),
        child: SizedBox(
          width: 252,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: SizedBox(
                  width: double.infinity,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      _restaurantImage(restaurant, BoxFit.cover),
                      const DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topCenter,
                            end: Alignment.bottomCenter,
                            colors: [Colors.transparent, Colors.black45],
                          ),
                        ),
                      ),
                      Positioned(
                        top: 8,
                        left: 8,
                        child: _OpenBadge(open: restaurant.isOpenNow),
                      ),
                      Positioned(
                        top: 8,
                        right: 8,
                        child: _RatingBadge(rating: restaurant.rating),
                      ),
                    ],
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(10, 8, 10, 10),
                child: Row(
                  children: [
                    _LogoAvatar(restaurant: restaurant, radius: 18),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            restaurant.name,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            restaurant.cuisineLabel,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(color: Colors.grey, fontSize: 12),
                          ),
                        ],
                      ),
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

class _RestaurantGridCard extends StatelessWidget {
  const _RestaurantGridCard({required this.restaurant});
  final Restaurant restaurant;

  @override
  Widget build(BuildContext context) {
    final delivery = restaurant.deliveryFee == null
        ? null
        : (restaurant.deliveryFee == 0 ? 'Free delivery' : '${restaurant.deliveryFee!.toStringAsFixed(0)} ETB delivery');
    final prep = restaurant.estimatedPrepTime == null ? null : '${restaurant.estimatedPrepTime} min';

    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => context.push('/restaurants/${restaurant.id}'),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            AspectRatio(
              aspectRatio: 16 / 9,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  _restaurantImage(restaurant, BoxFit.cover),
                  Positioned(top: 6, left: 6, child: _OpenBadge(open: restaurant.isOpenNow)),
                  Positioned(top: 6, right: 6, child: _RatingBadge(rating: restaurant.rating)),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(10, 8, 10, 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      _LogoAvatar(restaurant: restaurant, radius: 13),
                      const SizedBox(width: 6),
                      Expanded(
                        child: Text(
                          restaurant.name,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 4),
                  Text(
                    restaurant.cuisineLabel,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.grey, fontSize: 11),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    [prep, delivery].whereType<String>().join(' · '),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.grey, fontSize: 11),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

Widget _restaurantImage(Restaurant restaurant, BoxFit fit) {
  final path = restaurant.coverImage ?? restaurant.logo;
  if (path == null || path.isEmpty) {
    return const _ImagePlaceholder();
  }
  return Image.network(
    AppConfig.resolveMedia(path),
    fit: fit,
    loadingBuilder: (_, child, progress) =>
        progress == null ? child : const ColoredBox(color: Color(0xFFE9EEE9)),
    errorBuilder: (_, _, _) => const _ImagePlaceholder(),
  );
}

class _LogoAvatar extends StatelessWidget {
  const _LogoAvatar({required this.restaurant, required this.radius});
  final Restaurant restaurant;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final path = restaurant.logo;
    return ClipOval(
      child: SizedBox(
        width: radius * 2,
        height: radius * 2,
        child: path != null && path.isNotEmpty
            ? Image.network(
                AppConfig.resolveMedia(path),
                fit: BoxFit.cover,
                errorBuilder: (_, _, _) => const _LogoPlaceholder(),
              )
            : const _LogoPlaceholder(),
      ),
    );
  }
}

class _OpenBadge extends StatelessWidget {
  const _OpenBadge({required this.open});
  final bool open;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 3),
      decoration: BoxDecoration(
        color: open ? AppTheme.brandGreen : Colors.black54,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(open ? Icons.schedule : Icons.schedule, size: 11, color: Colors.white),
          const SizedBox(width: 3),
          Text(open ? 'Open' : 'Closed', style: const TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }
}

class _RatingBadge extends StatelessWidget {
  const _RatingBadge({required this.rating});
  final double rating;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 3),
      decoration: BoxDecoration(color: Colors.black.withValues(alpha: 0.55), borderRadius: BorderRadius.circular(12)),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.star, size: 12, color: Color(0xFFFFC107)),
          const SizedBox(width: 3),
          Text(rating.toStringAsFixed(1), style: const TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.w700)),
        ],
      ),
    );
  }
}

class _ImagePlaceholder extends StatelessWidget {
  const _ImagePlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFE9EEE9),
        child: Center(child: Icon(Icons.restaurant, size: 40, color: AppTheme.brandGreen)),
      );
}

class _LogoPlaceholder extends StatelessWidget {
  const _LogoPlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFE9EEE9),
        child: Icon(Icons.restaurant, size: 16, color: AppTheme.brandGreen),
      );
}

class _EmptyView extends StatelessWidget {
  const _EmptyView({required this.message});
  final String message;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.search_off, size: 48, color: Colors.grey),
          const SizedBox(height: 12),
          Text(message, textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
        ],
      ),
    );
  }
}

class _ErrorView extends StatelessWidget {
  const _ErrorView({required this.message, required this.onRetry});
  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.cloud_off, size: 48, color: Colors.grey),
            const SizedBox(height: 12),
            Text(message, textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
            const SizedBox(height: 16),
            FilledButton.tonal(onPressed: onRetry, child: const Text('Try Again')),
          ],
        ),
      ),
    );
  }
}

class _HomeSkeleton extends StatefulWidget {
  const _HomeSkeleton();

  @override
  State<_HomeSkeleton> createState() => _HomeSkeletonState();
}

class _HomeSkeletonState extends State<_HomeSkeleton> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(vsync: this, duration: const Duration(milliseconds: 900))
    ..repeat(reverse: true);

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return FadeTransition(
      opacity: Tween(begin: 0.45, end: 1.0).animate(_controller),
      child: ListView(
        physics: const NeverScrollableScrollPhysics(),
        padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
        children: [
          const _SkeletonBar(width: 150, height: 20),
          const SizedBox(height: 12),
          SizedBox(
            height: 224,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: 2,
              separatorBuilder: (_, _) => const SizedBox(width: 12),
              itemBuilder: (_, _) => const _SkeletonBar(width: 252, height: 224, radius: 16),
            ),
          ),
          const SizedBox(height: 20),
          const _SkeletonBar(width: 150, height: 20),
          const SizedBox(height: 10),
          Row(
            children: [
              for (var i = 0; i < 3; i++) ...[
                const _SkeletonBar(width: 96, height: 36, radius: 20),
                if (i < 2) const SizedBox(width: 8),
              ],
            ],
          ),
          const SizedBox(height: 20),
          const _SkeletonBar(width: 130, height: 20),
          const SizedBox(height: 10),
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            itemCount: 4,
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 2,
              mainAxisExtent: 196,
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
            ),
            itemBuilder: (_, _) => const _SkeletonBar(height: 196, radius: 16),
          ),
        ],
      ),
    );
  }
}

class _SkeletonBar extends StatelessWidget {
  const _SkeletonBar({this.width, required this.height, this.radius = 8});
  final double? width;
  final double height;
  final double radius;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: width,
      height: height,
      decoration: BoxDecoration(color: const Color(0xFFE4E7E3), borderRadius: BorderRadius.circular(radius)),
    );
  }
}
