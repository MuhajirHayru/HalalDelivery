import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Avatar } from '@/components/ui/avatar'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { formatCurrency, timeAgo } from '@/lib/utils'
import {
  ClipboardList,
  Heart,
  Star,
  Wallet,
} from 'lucide-react'

interface DashboardStats {
  active_orders: number
  total_orders: number
  total_spent: number
  favorite_restaurants: number
  reviews_written: number
}

interface RecentOrder {
  id: number
  restaurant_name: string
  status: string
  total: number
  created_at: string
}

function DashboardPage() {
  const { t } = useTranslation()

  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await api.get('/dashboard/stats/')
      return response.data as DashboardStats
    },
  })

  const { data: recentOrders, isLoading: ordersLoading } = useQuery({
    queryKey: ['recent-orders'],
    queryFn: async () => {
      const response = await api.get('/orders/')
      return (response.data.results as RecentOrder[]).slice(0, 5)
    },
  })

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-2">{t('dashboard.title')}</h1>
      <p className="text-muted-foreground mb-8">{t('dashboard.subtitle')}</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">{t('dashboard.totalOrders')}</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_orders || 0}</p>
              </div>
              <ClipboardList className="h-8 w-8 text-primary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">{t('dashboard.totalSpent')}</p>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : formatCurrency(stats?.total_spent || 0)}
                </p>
              </div>
              <Wallet className="h-8 w-8 text-secondary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">{t('dashboard.favorites')}</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.favorite_restaurants || 0}</p>
              </div>
              <Heart className="h-8 w-8 text-red-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">{t('dashboard.reviews')}</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.reviews_written || 0}</p>
              </div>
              <Star className="h-8 w-8 text-yellow-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>{t('dashboard.recentOrders')}</CardTitle>
          <Button variant="ghost" asChild>
            <Link to="/orders">{t('common.viewAll')}</Link>
          </Button>
        </CardHeader>
        <CardContent>
          {ordersLoading ? (
            <div className="space-y-4">
              {Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="flex items-center gap-4">
                  <div className="h-12 w-12 bg-muted rounded-lg animate-pulse" />
                  <div className="flex-1 space-y-2">
                    <div className="h-4 bg-muted rounded w-1/3 animate-pulse" />
                    <div className="h-3 bg-muted rounded w-1/4 animate-pulse" />
                  </div>
                </div>
              ))}
            </div>
          ) : recentOrders && recentOrders.length > 0 ? (
            <div className="space-y-4">
              {recentOrders.map((order) => (
                <Link
                  key={order.id}
                  to={`/order/${order.id}`}
                  className="flex items-center gap-4 p-4 rounded-xl border border-border hover:bg-accent transition-colors"
                >
                  <Avatar>
                    <img src="/placeholder-restaurant.jpg" alt={order.restaurant_name} className="h-full w-full object-cover" />
                  </Avatar>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium truncate">{order.restaurant_name}</p>
                    <p className="text-sm text-muted-foreground">
                      {timeAgo(order.created_at)}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold">{formatCurrency(order.total)}</p>
                    <Badge variant={order.status === 'DELIVERED' ? 'default' : 'secondary'}>
                      {order.status.replace('_', ' ')}
                    </Badge>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">{t('dashboard.noRecentOrders')}</p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

export default DashboardPage
