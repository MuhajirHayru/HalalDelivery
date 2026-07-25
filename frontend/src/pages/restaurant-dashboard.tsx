import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { formatCurrency, formatDistance } from '@/lib/utils'
import { ChefHat, Clock, Star, TrendingUp, Plus } from 'lucide-react'
import { motion } from 'framer-motion'

interface MenuItem {
  id: number
  name: string
  price: number
  orders: number
  rating: number
}

interface RestaurantStats {
  todayOrders: number
  todayRevenue: number
  averageRating: number
  preparationTime: number
}

function RestaurantDashboardPage() {
  const { t } = useTranslation()

  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['restaurant-stats'],
    queryFn: async () => {
      const response = await api.get('/restaurants/dashboard/stats/')
      return response.data as RestaurantStats
    },
  })

  const { data: menuItems, isLoading: menuLoading } = useQuery({
    queryKey: ['restaurant-menu'],
    queryFn: async () => {
      const response = await api.get('/restaurants/menu/items/')
      return response.data.results as MenuItem[]
    },
  })

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">Restaurant Dashboard</h1>
          <p className="text-muted-foreground">Manage your restaurant and orders</p>
        </div>
        <Button asChild>
          <Link to="/restaurant/menu"><Plus className="h-4 w-4 mr-2" /> Add Item</Link>
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Today's Orders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.todayOrders || 0}</p>
              </div>
              <ChefHat className="h-8 w-8 text-primary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Today's Revenue</p>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : formatCurrency(stats?.todayRevenue || 0)}
                </p>
              </div>
              <TrendingUp className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Average Rating</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.averageRating?.toFixed(1) || '0.0'}</p>
              </div>
              <Star className="h-8 w-8 text-yellow-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Avg Prep Time</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : `${stats?.preparationTime || 0}m`}</p>
              </div>
              <Clock className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="menu" className="space-y-6">
        <TabsList>
          <TabsTrigger value="menu">Menu Items</TabsTrigger>
          <TabsTrigger value="orders">Active Orders</TabsTrigger>
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>
        <TabsContent value="menu">
          <Card>
            <CardHeader>
              <CardTitle>Menu Items</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {menuLoading ? (
                  Array.from({ length: 5 }).map((_, i) => (
                    <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                  ))
                ) : (
                  menuItems?.map((item) => (
                    <div key={item.id} className="flex items-center justify-between p-4 rounded-xl border border-border hover:bg-accent transition-colors">
                      <div>
                        <p className="font-medium">{item.name}</p>
                        <p className="text-sm text-muted-foreground">{item.orders} orders today</p>
                      </div>
                      <div className="text-right">
                        <p className="font-semibold">{formatCurrency(item.price)}</p>
                        <p className="text-sm text-yellow-600 flex items-center gap-1 justify-end">
                          <Star className="h-3 w-3 fill-yellow-500 text-yellow-500" />
                          {item.rating.toFixed(1)}
                        </p>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default RestaurantDashboardPage
