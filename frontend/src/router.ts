import { createBrowserRouter } from 'react-router-dom'

const router = createBrowserRouter([
  { path: '/', lazy: () => import('./pages/landing').then(m => ({ Component: m.default })) },
  { path: '/login', lazy: () => import('./pages/auth/login').then(m => ({ Component: m.default })) },
  { path: '/register', lazy: () => import('./pages/auth/register').then(m => ({ Component: m.default })) },
  { path: '/verify-otp', lazy: () => import('./pages/auth/verify-otp').then(m => ({ Component: m.default })) },
  { path: '/browse', lazy: () => import('./pages/browse').then(m => ({ Component: m.default })) },
  { path: '/restaurant/:id', lazy: () => import('./pages/restaurant-detail').then(m => ({ Component: m.default })) },
  { path: '/cart', lazy: () => import('./pages/cart').then(m => ({ Component: m.default })) },
  { path: '/checkout', lazy: () => import('./pages/checkout').then(m => ({ Component: m.default })) },
  { path: '/order/:id', lazy: () => import('./pages/order-tracking').then(m => ({ Component: m.default })) },
  { path: '/orders', lazy: () => import('./pages/orders').then(m => ({ Component: m.default })) },
  { path: '/dashboard', lazy: () => import('./pages/dashboard').then(m => ({ Component: m.default })) },
  { path: '/restaurant-dashboard', lazy: () => import('./pages/restaurant-dashboard').then(m => ({ Component: m.default })) },
  { path: '/rider-dashboard', lazy: () => import('./pages/rider-dashboard').then(m => ({ Component: m.default })) },
  { path: '/admin-dashboard', lazy: () => import('./pages/admin-dashboard').then(m => ({ Component: m.default })) },
  { path: '/profile', lazy: () => import('./pages/profile').then(m => ({ Component: m.default })) },
  { path: '/wallet', lazy: () => import('./pages/wallet').then(m => ({ Component: m.default })) },
  { path: '/notifications', lazy: () => import('./pages/notifications').then(m => ({ Component: m.default })) },
  { path: '/chat', lazy: () => import('./pages/chat').then(m => ({ Component: m.default })) },
  { path: '/favorites', lazy: () => import('./pages/favorites').then(m => ({ Component: m.default })) },
  { path: '/support', lazy: () => import('./pages/support').then(m => ({ Component: m.default })) },
  { path: '/settings', lazy: () => import('./pages/settings').then(m => ({ Component: m.default })) },
  { path: '/reviews', lazy: () => import('./pages/reviews').then(m => ({ Component: m.default })) },
])

export { router }