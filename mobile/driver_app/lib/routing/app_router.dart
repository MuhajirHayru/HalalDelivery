import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../core/models/rider.dart';
import '../core/providers.dart';
import '../features/auth/login_page.dart';
import '../features/auth/register_page.dart';
import '../features/deliveries/active_delivery_page.dart';
import '../features/deliveries/delivery_history_page.dart';
import '../features/dispatch/dispatch_page.dart';
import '../features/earnings/earnings_page.dart';
import '../features/profile/change_password_page.dart';
import '../features/profile/notifications_page.dart';
import '../features/profile/profile_page.dart';
import '../features/shell/main_shell.dart';
import '../features/support/support_page.dart';
import '../features/support/ticket_detail_page.dart';

final routerProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    initialLocation: '/',
    redirect: (context, state) {
      final auth = ref.read(authControllerProvider);
      final loggedIn = auth.isAuthenticated;
      final atAuth = state.matchedLocation == '/login' || state.matchedLocation == '/register';
      if (!loggedIn) return atAuth ? null : '/login';
      if (atAuth) return '/';
      return null;
    },
    routes: [
      StatefulShellRoute.indexedStack(
        builder: (context, state, navigationShell) => MainShell(navigationShell: navigationShell),
        branches: [
          StatefulShellBranch(routes: [GoRoute(path: '/', builder: (_, _) => const DispatchPage())]),
          StatefulShellBranch(routes: [GoRoute(path: '/history', builder: (_, _) => const DeliveryHistoryPage())]),
          StatefulShellBranch(routes: [GoRoute(path: '/earnings', builder: (_, _) => const EarningsPage())]),
          StatefulShellBranch(routes: [GoRoute(path: '/profile', builder: (_, _) => const ProfilePage())]),
        ],
      ),
      GoRoute(path: '/login', builder: (_, _) => const LoginPage()),
      GoRoute(path: '/register', builder: (_, _) => const RegisterPage()),
      GoRoute(
        path: '/deliveries/:id',
        builder: (_, state) => ActiveDeliveryPage(
          deliveryId: int.parse(state.pathParameters['id']!),
          initial: state.extra as DeliveryRequest?,
        ),
      ),
      GoRoute(path: '/profile/notifications', builder: (_, _) => const NotificationsPage()),
      GoRoute(path: '/profile/change-password', builder: (_, _) => const ChangePasswordPage()),
      GoRoute(path: '/support', builder: (_, _) => const SupportPage()),
      GoRoute(
        path: '/support/:id',
        builder: (_, state) => TicketDetailPage(ticketId: int.parse(state.pathParameters['id']!)),
      ),
    ],
  );
});
