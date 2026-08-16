import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../features/auth/login_page.dart';
import '../features/auth/register_page.dart';
import '../features/cart/cart_page.dart';
import '../features/checkout/checkout_page.dart';
import '../features/home/home_page.dart';
import '../features/orders/order_details_page.dart';
import '../features/orders/orders_page.dart';
import '../features/orders/tracking_page.dart';
import '../features/profile/addresses_page.dart';
import '../features/profile/change_password_page.dart';
import '../features/profile/favorites_page.dart';
import '../features/profile/notifications_page.dart';
import '../features/profile/profile_page.dart';
import '../features/restaurant/restaurant_menu_page.dart';
import '../features/shell/main_shell.dart';
import '../features/support/support_page.dart';
import '../features/support/ticket_detail_page.dart';
import '../core/providers.dart';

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
          StatefulShellBranch(routes: [GoRoute(path: '/', builder: (_, _) => const HomePage())]),
          StatefulShellBranch(routes: [GoRoute(path: '/orders', builder: (_, _) => const OrdersPage())]),
          StatefulShellBranch(routes: [GoRoute(path: '/profile', builder: (_, _) => const ProfilePage())]),
        ],
      ),
      GoRoute(path: '/login', builder: (_, _) => const LoginPage()),
      GoRoute(path: '/register', builder: (_, _) => const RegisterPage()),
      GoRoute(path: '/cart', builder: (_, _) => const CartPage()),
      GoRoute(path: '/checkout', builder: (_, _) => const CheckoutPage()),
      GoRoute(
        path: '/restaurants/:id',
        builder: (_, state) => RestaurantMenuPage(restaurantId: int.parse(state.pathParameters['id']!)),
      ),
      GoRoute(
        path: '/orders/:id',
        builder: (_, state) => OrderDetailsPage(orderId: int.parse(state.pathParameters['id']!)),
      ),
      GoRoute(
        path: '/orders/:id/tracking',
        builder: (_, state) => TrackingPage(orderId: int.parse(state.pathParameters['id']!)),
      ),
      GoRoute(path: '/profile/addresses', builder: (_, _) => const AddressesPage()),
      GoRoute(path: '/profile/favorites', builder: (_, _) => const FavoritesPage()),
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
