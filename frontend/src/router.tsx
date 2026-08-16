/* eslint-disable react-refresh/only-export-components */
import { Suspense, lazy } from 'react'
import { createBrowserRouter } from 'react-router-dom'
import { Loader2 } from 'lucide-react'
import { ErrorBoundary } from '@/components/error-boundary'
import { ProtectedRoute } from '@/components/protected-route'

const dashFallback = (
  <div className="flex items-center justify-center h-64">
    <Loader2 className="h-8 w-8 animate-spin text-primary" />
  </div>
)

// ── Lazy imports ──
const AppLayout = lazy(() => import('./components/layouts/app-layout'))
const AuthLayout = lazy(() => import('./components/layouts/auth-layout'))
const DashboardLayout = lazy(() => import('./components/layouts/dashboard-layout'))

// Public pages
const LandingPage = lazy(() => import('./pages/landing'))
const BrowsePage = lazy(() => import('./pages/browse'))
const RestaurantDetailPage = lazy(() => import('./pages/restaurant-detail'))
const CartPage = lazy(() => import('./pages/cart'))
const CheckoutPage = lazy(() => import('./pages/checkout'))
const OrderTrackingPage = lazy(() => import('./pages/order-tracking'))
const PaymentCallbackPage = lazy(() => import('./pages/payment-callback'))

// Auth pages
const SuperAdminLoginPage = lazy(() => import('./pages/auth/super-admin-login'))
const AdminLoginPage = lazy(() => import('./pages/auth/admin-login'))
const RestaurantLoginPage = lazy(() => import('./pages/auth/restaurant-login'))
const DriverLoginPage = lazy(() => import('./pages/auth/driver-login'))
const SupportLoginPage = lazy(() => import('./pages/auth/support-login'))
const CustomerLoginPage = lazy(() => import('./pages/auth/customer-login'))
const VerifyOtpPage = lazy(() => import('./pages/auth/verify-otp'))
const CustomerRegisterPage = lazy(() => import('./pages/auth/customer-register'))
const RestaurantRegisterPage = lazy(() => import('./pages/auth/restaurant-register'))
const DriverRegisterPage = lazy(() => import('./pages/auth/driver-register'))

// Dashboard pages
const SuperAdminDashboard = lazy(() => import('./pages/super-admin-dashboard'))
const AdminDashboardPage = lazy(() => import('./pages/admin-dashboard'))
const RestaurantDashboardPage = lazy(() => import('./pages/restaurant-dashboard'))
const RiderDashboardPage = lazy(() => import('./pages/rider-dashboard'))
const SupportAgentDashboard = lazy(() => import('./pages/support-agent-dashboard'))
const DashboardPage = lazy(() => import('./pages/dashboard'))
const OrdersPage = lazy(() => import('./pages/orders'))
const WalletPage = lazy(() => import('./pages/wallet'))
const ProfilePage = lazy(() => import('./pages/profile'))
const SettingsPage = lazy(() => import('./pages/settings'))
const NotificationsPage = lazy(() => import('./pages/notifications'))
const ChatPage = lazy(() => import('./pages/chat'))
const FavoritesPage = lazy(() => import('./pages/favorites'))
const ReviewsPage = lazy(() => import('./pages/reviews'))
const SupportPage = lazy(() => import('./pages/support'))

function Loadable({ children }: { children: React.ReactNode }) {
  return <Suspense fallback={dashFallback}>{children}</Suspense>
}

const router = createBrowserRouter([
  // ── Public App ──
  {
    path: '/',
    element: <Loadable><AppLayout /></Loadable>,
    children: [
      { index: true, element: <Loadable><LandingPage /></Loadable> },
      { path: 'browse', element: <Loadable><BrowsePage /></Loadable> },
      { path: 'restaurants/:id', element: <Loadable><RestaurantDetailPage /></Loadable> },
      { path: 'cart', element: <Loadable><CartPage /></Loadable> },
      { path: 'checkout', element: <Loadable><CheckoutPage /></Loadable> },
      { path: 'order/:id', element: <Loadable><OrderTrackingPage /></Loadable> },
      { path: 'payment-callback', element: <Loadable><PaymentCallbackPage /></Loadable> },
    ],
  },

  // ── Auth (login / register / otp) ──
  {
    path: '/',
    element: <Loadable><AuthLayout /></Loadable>,
    children: [
      { path: 'super-admin/login', element: <Loadable><SuperAdminLoginPage /></Loadable> },
      { path: 'admin/login', element: <Loadable><AdminLoginPage /></Loadable> },
      { path: 'restaurant/login', element: <Loadable><RestaurantLoginPage /></Loadable> },
      { path: 'driver/login', element: <Loadable><DriverLoginPage /></Loadable> },
      { path: 'support/login', element: <Loadable><SupportLoginPage /></Loadable> },
      { path: 'customer/login', element: <Loadable><CustomerLoginPage /></Loadable> },
      { path: 'login', element: <Loadable><CustomerLoginPage /></Loadable> },
      { path: 'verify-otp', element: <Loadable><VerifyOtpPage /></Loadable> },
      { path: 'customer/register', element: <Loadable><CustomerRegisterPage /></Loadable> },
      { path: 'restaurant/register', element: <Loadable><RestaurantRegisterPage /></Loadable> },
      { path: 'driver/register', element: <Loadable><DriverRegisterPage /></Loadable> },
      { path: 'register', element: <Loadable><CustomerRegisterPage /></Loadable> },
    ],
  },

  // ── Dashboard (role-specific, role-aware sidebar) ──
  {
    path: '/',
    element: <Loadable><DashboardLayout /></Loadable>,
    children: [
      { path: 'super-admin', element: <ProtectedRoute allowedRoles={['SUPER_ADMIN']}><ErrorBoundary><Loadable><SuperAdminDashboard /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'super-admin/:section', element: <ProtectedRoute allowedRoles={['SUPER_ADMIN']}><ErrorBoundary><Loadable><SuperAdminDashboard /></Loadable></ErrorBoundary></ProtectedRoute> },

      { path: 'admin', element: <ProtectedRoute allowedRoles={['SUPER_ADMIN', 'ADMIN']}><ErrorBoundary><Loadable><AdminDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'admin/:section', element: <ProtectedRoute allowedRoles={['SUPER_ADMIN', 'ADMIN']}><ErrorBoundary><Loadable><AdminDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },

      { path: 'restaurant', element: <ProtectedRoute allowedRoles={['RESTAURANT_OWNER', 'RESTAURANT_STAFF']}><ErrorBoundary><Loadable><RestaurantDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'restaurant/:section', element: <ProtectedRoute allowedRoles={['RESTAURANT_OWNER', 'RESTAURANT_STAFF']}><ErrorBoundary><Loadable><RestaurantDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },

      { path: 'driver', element: <ProtectedRoute allowedRoles={['DELIVERY_RIDER']}><ErrorBoundary><Loadable><RiderDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'driver/:section', element: <ProtectedRoute allowedRoles={['DELIVERY_RIDER']}><ErrorBoundary><Loadable><RiderDashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },

      { path: 'support-agent', element: <ProtectedRoute allowedRoles={['SUPPORT_AGENT', 'ADMIN', 'SUPER_ADMIN']}><ErrorBoundary><Loadable><SupportAgentDashboard /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'support-agent/:section', element: <ProtectedRoute allowedRoles={['SUPPORT_AGENT', 'ADMIN', 'SUPER_ADMIN']}><ErrorBoundary><Loadable><SupportAgentDashboard /></Loadable></ErrorBoundary></ProtectedRoute> },

      { path: 'dashboard', element: <ProtectedRoute><ErrorBoundary><Loadable><DashboardPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'orders', element: <ProtectedRoute><ErrorBoundary><Loadable><OrdersPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'wallet', element: <ProtectedRoute><ErrorBoundary><Loadable><WalletPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'profile', element: <ProtectedRoute><ErrorBoundary><Loadable><ProfilePage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'settings', element: <ProtectedRoute><ErrorBoundary><Loadable><SettingsPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'notifications', element: <ProtectedRoute><ErrorBoundary><Loadable><NotificationsPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'chat', element: <ProtectedRoute><ErrorBoundary><Loadable><ChatPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'favorites', element: <ProtectedRoute><ErrorBoundary><Loadable><FavoritesPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'support', element: <ProtectedRoute><ErrorBoundary><Loadable><SupportPage /></Loadable></ErrorBoundary></ProtectedRoute> },
      { path: 'reviews', element: <ProtectedRoute><ErrorBoundary><Loadable><ReviewsPage /></Loadable></ErrorBoundary></ProtectedRoute> },
    ],
  },

  // ── Catch-all 404 ──
  {
    path: '*',
    element: (
      <div className="flex flex-col items-center justify-center min-h-screen gap-4">
        <h1 className="text-6xl font-bold text-muted-foreground">404</h1>
        <p className="text-lg text-muted-foreground">Page not found</p>
        <a href="/" className="text-primary hover:underline">Go Home</a>
      </div>
    ),
  },
])

export { router }
