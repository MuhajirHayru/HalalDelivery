import { useEffect, useState } from 'react'
import { Outlet, useNavigate, Link, useLocation } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { useAuthStore } from '@/store/auth-store'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import {
  LayoutDashboard, Users, Store, Bike, ClipboardList, Settings, LogOut,
  Bell, Wallet, Star, Heart, LifeBuoy, MessageSquare, Search, BarChart3,
  Globe, CreditCard, FileText, MapPin, ChefHat,
  DollarSign, Tag, Megaphone, Newspaper, Shield, Code, Database,
  HeadphonesIcon, User, ShoppingCart,
  History, FileCheck, Activity, AlertTriangle, RefreshCw, Menu, X,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

type NavItem = {
  icon: LucideIcon
  label: string
  href: string
}

type NavSection = {
  label: string
  items: NavItem[]
}

const superAdminSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/super-admin' },
    ],
  },
  {
    label: 'management',
    items: [
      { icon: Users, label: 'User Management', href: '/super-admin/users' },
      { icon: Store, label: 'Restaurant Management', href: '/super-admin/restaurants' },
      { icon: Bike, label: 'Driver Management', href: '/super-admin/drivers' },
      { icon: ClipboardList, label: 'Order Monitoring', href: '/super-admin/orders' },
    ],
  },
  {
    label: 'monetization',
    items: [
      { icon: CreditCard, label: 'Subscription Plans', href: '/super-admin/subscriptions' },
      { icon: DollarSign, label: 'Commission Settings', href: '/super-admin/commissions' },
      { icon: Wallet, label: 'Payouts', href: '/super-admin/payouts' },
      { icon: Tag, label: 'Coupons & Promotions', href: '/super-admin/coupons' },
    ],
  },
  {
    label: 'content',
    items: [
      { icon: Newspaper, label: 'CMS & Content', href: '/super-admin/cms' },
      { icon: ChefHat, label: 'Categories & Cuisine', href: '/super-admin/categories' },
      { icon: Globe, label: 'Languages & Currencies', href: '/super-admin/languages' },
      { icon: CreditCard, label: 'Payment Gateways', href: '/super-admin/payments' },
    ],
  },
  {
    label: 'operations',
    items: [
      { icon: MapPin, label: 'Delivery Settings', href: '/super-admin/delivery-settings' },
      { icon: Bell, label: 'Notifications', href: '/super-admin/notifications' },
      { icon: BarChart3, label: 'Reports & Analytics', href: '/super-admin/reports' },
    ],
  },
  {
    label: 'system',
    items: [
      { icon: Settings, label: 'System Settings', href: '/super-admin/settings' },
      { icon: FileText, label: 'Audit Logs', href: '/super-admin/audit-logs' },
      { icon: HeadphonesIcon, label: 'Support Tickets', href: '/super-admin/support' },
    ],
  },
]

const adminSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/admin' },
    ],
  },
  {
    label: 'management',
    items: [
      { icon: Users, label: 'User Management', href: '/admin/users' },
      { icon: Store, label: 'Restaurant Management', href: '/admin/restaurants' },
      { icon: Bike, label: 'Driver Management', href: '/admin/drivers' },
      { icon: ClipboardList, label: 'Order Monitoring', href: '/admin/orders' },
    ],
  },
  {
    label: 'insights',
    items: [
      { icon: BarChart3, label: 'Reports', href: '/admin/reports' },
      { icon: HeadphonesIcon, label: 'Support Tickets', href: '/admin/support' },
    ],
  },
]

const restaurantOwnerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/restaurant' },
    ],
  },
  {
    label: 'menu',
    items: [
      { icon: ChefHat, label: 'Menu Management', href: '/restaurant/menu' },
    ],
  },
  {
    label: 'orders',
    items: [
      { icon: ClipboardList, label: 'Orders', href: '/restaurant/orders' },
      { icon: Users, label: 'Customers', href: '/restaurant/customers' },
      { icon: Star, label: 'Reviews', href: '/restaurant/reviews' },
    ],
  },
  {
    label: 'operations',
    items: [
      { icon: MapPin, label: 'Delivery Zones', href: '/restaurant/delivery-zones' },
      { icon: Users, label: 'Employees', href: '/restaurant/employees' },
      { icon: BarChart3, label: 'Reports', href: '/restaurant/reports' },
    ],
  },
  {
    label: 'finance',
    items: [
      { icon: Wallet, label: 'Wallet', href: '/restaurant/wallet' },
      { icon: Tag, label: 'Coupons', href: '/restaurant/coupons' },
      { icon: FileText, label: 'Invoices', href: '/restaurant/invoices' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/restaurant/notifications' },
      { icon: Settings, label: 'Settings', href: '/restaurant/settings' },
    ],
  },
]

const riderSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/driver' },
      { icon: History, label: 'Order History', href: '/driver/history' },
    ],
  },
  {
    label: 'earnings',
    items: [
      { icon: DollarSign, label: 'Earnings', href: '/driver/earnings' },
      { icon: Wallet, label: 'Wallet', href: '/driver/wallet' },
      { icon: Star, label: 'Ratings', href: '/driver/ratings' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: FileCheck, label: 'Documents', href: '/driver/documents' },
      { icon: Bell, label: 'Notifications', href: '/driver/notifications' },
      { icon: Settings, label: 'Settings', href: '/driver/settings' },
    ],
  },
]

const customerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/dashboard' },
      { icon: Search, label: 'Browse Restaurants', href: '/browse' },
    ],
  },
  {
    label: 'orders',
    items: [
      { icon: ShoppingCart, label: 'My Orders', href: '/orders' },
      { icon: Heart, label: 'Favorites', href: '/favorites' },
      { icon: Wallet, label: 'Wallet', href: '/wallet' },
    ],
  },
  {
    label: 'engagement',
    items: [
      { icon: Star, label: 'Reviews', href: '/reviews' },
      { icon: Tag, label: 'Coupons', href: '/coupons' },
      { icon: RefreshCw, label: 'Referrals', href: '/referrals' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: MapPin, label: 'Addresses', href: '/addresses' },
      { icon: Bell, label: 'Notifications', href: '/notifications' },
      { icon: LifeBuoy, label: 'Support', href: '/support' },
      { icon: Settings, label: 'Settings', href: '/settings' },
    ],
  },
]

const supportAgentSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/support-agent' },
    ],
  },
  {
    label: 'support',
    items: [
      { icon: HeadphonesIcon, label: 'Tickets', href: '/support-agent/tickets' },
      { icon: MessageSquare, label: 'Live Chat', href: '/support-agent/chat' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/support-agent/notifications' },
      { icon: Settings, label: 'Settings', href: '/support-agent/settings' },
    ],
  },
]

const financeManagerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/finance/dashboard' },
    ],
  },
  {
    label: 'finance',
    items: [
      { icon: DollarSign, label: 'Transactions', href: '/finance/transactions' },
      { icon: Wallet, label: 'Payouts', href: '/finance/payouts' },
      { icon: FileText, label: 'Invoices', href: '/finance/invoices' },
      { icon: BarChart3, label: 'Reports', href: '/finance/reports' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/finance/notifications' },
      { icon: Settings, label: 'Settings', href: '/finance/settings' },
    ],
  },
]

const marketingManagerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/marketing/dashboard' },
    ],
  },
  {
    label: 'marketing',
    items: [
      { icon: Megaphone, label: 'Campaigns', href: '/marketing/campaigns' },
      { icon: Tag, label: 'Coupons', href: '/marketing/coupons' },
      { icon: BarChart3, label: 'Analytics', href: '/marketing/analytics' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/marketing/notifications' },
      { icon: Settings, label: 'Settings', href: '/marketing/settings' },
    ],
  },
]

const contentManagerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/content/dashboard' },
    ],
  },
  {
    label: 'content',
    items: [
      { icon: Newspaper, label: 'Pages', href: '/content/pages' },
      { icon: Megaphone, label: 'Banners', href: '/content/banners' },
      { icon: FileText, label: 'FAQs', href: '/content/faqs' },
      { icon: Globe, label: 'SEO', href: '/content/seo' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/content/notifications' },
      { icon: Settings, label: 'Settings', href: '/content/settings' },
    ],
  },
]

const auditorSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/audit/dashboard' },
    ],
  },
  {
    label: 'audit',
    items: [
      { icon: Shield, label: 'Audit Logs', href: '/audit/logs' },
      { icon: Activity, label: 'Activity', href: '/audit/activity' },
      { icon: AlertTriangle, label: 'Anomalies', href: '/audit/anomalies' },
      { icon: BarChart3, label: 'Reports', href: '/audit/reports' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/audit/notifications' },
      { icon: Settings, label: 'Settings', href: '/audit/settings' },
    ],
  },
]

const developerSections: NavSection[] = [
  {
    label: 'main',
    items: [
      { icon: LayoutDashboard, label: 'Dashboard', href: '/developer/dashboard' },
    ],
  },
  {
    label: 'developer',
    items: [
      { icon: Code, label: 'API Keys', href: '/developer/api-keys' },
      { icon: Database, label: 'Database', href: '/developer/database' },
      { icon: Activity, label: 'Logs', href: '/developer/logs' },
      { icon: RefreshCw, label: 'Webhooks', href: '/developer/webhooks' },
    ],
  },
  {
    label: 'account',
    items: [
      { icon: Bell, label: 'Notifications', href: '/developer/notifications' },
      { icon: Settings, label: 'Settings', href: '/developer/settings' },
    ],
  },
]

function getSectionsForRole(role?: string): NavSection[] {
  switch (role) {
    case 'SUPER_ADMIN':
      return superAdminSections
    case 'ADMIN':
      return adminSections
    case 'RESTAURANT_OWNER':
    case 'RESTAURANT_STAFF':
      return restaurantOwnerSections
    case 'DELIVERY_RIDER':
      return riderSections
    case 'CUSTOMER':
      return customerSections
    case 'SUPPORT_AGENT':
      return supportAgentSections
    case 'FINANCE_MANAGER':
      return financeManagerSections
    case 'MARKETING_MANAGER':
      return marketingManagerSections
    case 'CONTENT_MANAGER':
      return contentManagerSections
    case 'AUDITOR':
      return auditorSections
    case 'DEVELOPER':
      return developerSections
    default:
      return customerSections
  }
}

function SidebarContent({
  sections,
  location,
  onLogout,
  onNavClick,
}: {
  sections: NavSection[]
  location: ReturnType<typeof useLocation>
  onLogout: () => void
  onNavClick?: () => void
}) {
  return (
    <>
      <nav className="flex-1 p-3 space-y-4 overflow-y-auto">
        {sections.map((section) => (
          <div key={section.label}>
            <p className="px-3 mb-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
              {section.label}
            </p>
            <div className="space-y-0.5">
              {section.items.map((item) => (
                <Link
                  key={item.href}
                  to={item.href}
                  onClick={onNavClick}
                  className={cn(
                    'flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors',
                    location.pathname === item.href
                      ? 'bg-primary text-primary-foreground font-medium'
                      : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
                  )}
                >
                  <item.icon className="h-4 w-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              ))}
            </div>
          </div>
        ))}
      </nav>
      <div className="p-3 border-t border-border">
        <Button
          variant="ghost"
          className="w-full justify-start gap-3 text-destructive hover:text-destructive hover:bg-destructive/10"
          onClick={() => {
            onLogout()
            onNavClick?.()
          }}
        >
          <LogOut className="h-4 w-4" />
          Logout
        </Button>
      </div>
    </>
  )
}

function DashboardLayout() {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, clearAuth } = useAuthStore()
  const { config } = usePlatformConfig()
  const [initializing, setInitializing] = useState(true)
  const [sidebarOpen, setSidebarOpen] = useState(false)

  useEffect(() => {
    const token = sessionStorage.getItem('access_token')
    if (!token) {
      const path = location.pathname
      const loginMap: Record<string, string> = {
        '/super-admin': '/super-admin/login',
        '/admin': '/admin/login',
        '/restaurant': '/restaurant/login',
        '/driver': '/driver/login',
        '/support-agent': '/support/login',
      }
      const loginPath = Object.entries(loginMap).find(([prefix]) => path.startsWith(prefix))?.[1] || '/customer/login'
      navigate(loginPath)
      return
    }
    setInitializing(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    setSidebarOpen(false)
  }, [location.pathname])

  if (initializing) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    )
  }

  const sections = getSectionsForRole(user?.role)
  const displayName = user?.full_name || user?.name || user?.email || 'User'
  const roleLabel = user?.role?.replace(/_/g, ' ') || ''

  const handleLogout = () => {
    clearAuth()
    const roleLoginMap: Record<string, string> = {
      SUPER_ADMIN: '/super-admin/login',
      ADMIN: '/admin/login',
      RESTAURANT_OWNER: '/restaurant/login',
      RESTAURANT_STAFF: '/restaurant/login',
      DELIVERY_RIDER: '/driver/login',
      SUPPORT_AGENT: '/support/login',
    }
    navigate(roleLoginMap[user?.role || ''] || '/customer/login')
  }

  return (
    <div className="min-h-screen flex overflow-x-hidden">
      <aside className="w-64 border-r border-border bg-card/50 backdrop-blur hidden md:flex flex-col fixed inset-y-0 left-0 z-30">
        <div className="p-4 border-b border-border">
          <Link to="/" className="text-xl font-bold text-primary">
            {config.platform_name}
          </Link>
          {user && (
            <div className="mt-3">
              <p className="text-sm font-medium truncate">{displayName}</p>
              <p className="text-xs text-muted-foreground truncate">{user.email}</p>
              <span className="mt-1 inline-block text-[10px] font-semibold uppercase tracking-wider rounded-full bg-primary/10 text-primary px-2 py-0.5">
                {roleLabel}
              </span>
            </div>
          )}
        </div>
        <SidebarContent
          sections={sections}
          location={location}
          onLogout={handleLogout}
        />
      </aside>

      <div className={cn('md:hidden fixed inset-x-0 top-0 z-40 flex items-center gap-3 border-b border-border bg-card/95 backdrop-blur px-4 h-14')}>
        <Button variant="ghost" size="icon" onClick={() => setSidebarOpen(true)}>
          <Menu className="h-5 w-5" />
        </Button>
        <Link to="/" className="text-lg font-bold text-primary">
          {config.platform_name}
        </Link>
        <div className="ml-auto flex items-center gap-2">
          <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center">
            <User className="h-4 w-4 text-primary" />
          </div>
        </div>
      </div>

      {sidebarOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div className="absolute inset-0 bg-background/80 backdrop-blur-sm" onClick={() => setSidebarOpen(false)} />
          <aside className="absolute inset-y-0 left-0 w-72 bg-card border-r border-border flex flex-col shadow-xl animate-in slide-in-from-left duration-200">
            <div className="p-4 border-b border-border flex items-center justify-between">
              <div>
                <Link to="/" className="text-xl font-bold text-primary">
                  {config.platform_name}
                </Link>
                {user && (
                  <div className="mt-2">
                    <p className="text-sm font-medium truncate">{displayName}</p>
                    <p className="text-xs text-muted-foreground truncate">{user.email}</p>
                    <span className="mt-1 inline-block text-[10px] font-semibold uppercase tracking-wider rounded-full bg-primary/10 text-primary px-2 py-0.5">
                      {roleLabel}
                    </span>
                  </div>
                )}
              </div>
              <Button variant="ghost" size="icon" onClick={() => setSidebarOpen(false)}>
                <X className="h-5 w-5" />
              </Button>
            </div>
            <SidebarContent
              sections={sections}
              location={location}
              onLogout={handleLogout}
              onNavClick={() => setSidebarOpen(false)}
            />
          </aside>
        </div>
      )}

      <main className="flex-1 pt-14 md:pt-0 md:ml-64 overflow-y-auto">
        <div className="p-4 md:p-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

export default DashboardLayout
