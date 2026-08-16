import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'routing/app_router.dart';
import 'core/providers.dart';
import 'theme/app_theme.dart';

class HalalDeliveryApp extends ConsumerWidget {
  const HalalDeliveryApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);
    ref.listen(authControllerProvider, (previous, next) {
      // Force a refresh when auth state changes (login / logout / expiry).
      router.refresh();
    });

    return MaterialApp.router(
      title: 'Halal Delivery',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light(),
      routerConfig: router,
      builder: (context, child) => ColoredBox(color: Theme.of(context).scaffoldBackgroundColor, child: child),
    );
  }
}
