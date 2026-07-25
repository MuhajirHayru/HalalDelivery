import { Outlet } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Link, useLocation } from 'react-router-dom'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  UtensilsCrossed,
  ClipboardList,
  Wallet,
  User,
  Settings,
  LogOut,
  Bike,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'

const routes = [
  { icon: LayoutDashboard, label: 'dashboard', href: '/dashboard' },
  { icon: UtensilsCrossed, label: 'My Restaurant', href: '/restaurant-dashboard', roles: ['restaurant'] },
  { icon: Bike, label: 'Rider Dashboard', href: '/rider-dashboard', roles: ['rider'] },
  { icon: ClipboardList, label: 'orders', href: '/orders' },
  { icon: Wallet, label: 'wallet', href: '/wallet' },
  { icon: User, label: 'profile', href: '/profile' },
  { icon: Settings, label: 'settings', href: '/settings' },
]

function DashboardLayout() {
  const location = useLocation()
  const { t } = useTranslation()

  return (
    <div className="min-h-screen flex">
      <aside className="w-64 border-r border-border bg-card/50 backdrop-blur hidden md:flex flex-col">
        <div className="p-4 border-b border-border">
          <Link to="/" className="text-xl font-bold text-primary">
            HalalDelivery
          </Link>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {routes.map((route) => (
            <Link
              key={route.href}
              to={route.href}
              className={cn(
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors',
                location.pathname === route.href
                  ? 'bg-primary text-primary-foreground'
                  : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
              )}
            >
              <route.icon className="h-4 w-4" />
              {t(`common.${route.label}`)}
            </Link>
          ))}
        </nav>
        <div className="p-3 border-t border-border">
          <Button variant="ghost" className="w-full justify-start gap-2 text-destructive hover:text-destructive">
            <LogOut className="h-4 w-4" />
            {t('common.logout')}
          </Button>
        </div>
      </aside>
      <main className="flex-1 p-4 md:p-8 overflow-y-auto">
        <div className="max-w-5xl mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

export default DashboardLayout
