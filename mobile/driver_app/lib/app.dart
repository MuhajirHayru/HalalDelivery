import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'routing/app_router.dart';
import 'core/providers.dart';
import 'theme/app_theme.dart';

class HalalDriverApp extends ConsumerWidget {
  const HalalDriverApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);
    ref.listen(authControllerProvider, (previous, next) {
      router.refresh();
    });

    return MaterialApp.router(
      title: 'Halal Driver',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light(),
      routerConfig: router,
      builder: (context, child) => ColoredBox(color: Theme.of(context).scaffoldBackgroundColor, child: child),
    );
  }
}
