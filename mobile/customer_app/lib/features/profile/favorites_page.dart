import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/config/app_config.dart';
import '../../core/models/restaurant.dart';
import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class FavoritesPage extends ConsumerWidget {
  const FavoritesPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final favorites = ref.watch(favoritesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Favorite restaurants')),
      body: favorites.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e', style: const TextStyle(color: Colors.grey))),
        data: (list) {
          if (list.isEmpty) {
            return const Center(child: Text('No favorites yet. Tap the heart on a restaurant.', style: TextStyle(color: Colors.grey)));
          }
          return RefreshIndicator(
            onRefresh: () async => ref.invalidate(favoritesProvider),
            child: ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: list.length,
              separatorBuilder: (_, _) => const SizedBox(height: 10),
              itemBuilder: (_, i) => _FavoriteTile(
                favorite: list[i],
                onRemove: () async {
                  await ref.read(restaurantsRepositoryProvider).removeFavorite(list[i].id);
                  ref.invalidate(favoritesProvider);
                },
              ),
            ),
          );
        },
      ),
    );
  }
}

class _FavoriteTile extends StatelessWidget {
  const _FavoriteTile({required this.favorite, required this.onRemove});
  final Favorite favorite;
  final VoidCallback onRemove;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
        leading: ClipRRect(
          borderRadius: BorderRadius.circular(10),
          child: SizedBox(
            width: 48,
            height: 48,
            child: favorite.image != null && favorite.image!.isNotEmpty
                ? Image.network(AppConfig.resolveMedia(favorite.image), fit: BoxFit.cover, errorBuilder: (_, _, _) => const _FavPlaceholder())
                : const _FavPlaceholder(),
          ),
        ),
        title: Text(favorite.name, style: const TextStyle(fontWeight: FontWeight.w600)),
        subtitle: Text('${favorite.cuisine ?? 'Restaurant'} · ★ ${favorite.rating.toStringAsFixed(1)}', style: const TextStyle(color: Colors.grey, fontSize: 12)),
        trailing: IconButton(
          icon: const Icon(Icons.favorite, color: Color(0xFFC62828)),
          onPressed: onRemove,
          tooltip: 'Remove favorite',
        ),
        onTap: () => context.push('/restaurants/${favorite.id}'),
      ),
    );
  }
}

class _FavPlaceholder extends StatelessWidget {
  const _FavPlaceholder();
  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: Color(0xFFEAF3EE),
        child: Center(child: Icon(Icons.restaurant, color: AppTheme.brandGreen, size: 22)),
      );
}
