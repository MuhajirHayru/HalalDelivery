import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { formatCurrency, formatDistance } from '@/lib/utils'
import { Users, TrendingUp, DollarSign, AlertTriangle, ShieldCheck } from 'lucide-react'

interface AdminStats {
  totalUsers: number
  totalRestaurants: number
  totalOrders: number
  totalRevenue: number
  pendingVerifications: number
}

interface PendingRestaurant {
  id: number
  name: string
  owner_name: string
  submitted_at: string
}

function AdminDashboardPage() {
  const { t } = useTranslation()

  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['admin-stats'],
    queryFn: async () => {
      const response = await api.get('/admin/dashboard/stats/')
      return response.data as AdminStats
    },
  })

  const { data: pending, isLoading: pendingLoading } = useQuery({
    queryKey: ['pending-restaurants'],
    queryFn: async () => {
      const response = await api.get('/admin/restaurants/pending/')
      return response.data.results as PendingRestaurant[]
    },
  })

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">Admin Dashboard</h1>
          <p className="text-muted-foreground">Platform overview and management</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Users</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.totalUsers || 0}</p>
              </div>
              <Users className="h-8 w-8 text-primary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Restaurants</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.totalRestaurants || 0}</p>
              </div>
              <TrendingUp className="h-8 w-8 text-secondary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Orders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.totalOrders || 0}</p>
              </div>
              <ShieldCheck className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Revenue</p>
                <p className="text-2xl font-bold">{stats ? formatCurrency(stats.totalRevenue) : '$0'}</p>
              </div>
              <DollarSign className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Pending</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.pendingVerifications || 0}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="pending" className="space-y-6">
        <TabsList>
          <TabsTrigger value="pending">Pending Verifications</TabsTrigger>
          <TabsTrigger value="users">User Management</TabsTrigger>
          <TabsTrigger value="reports">Reports</TabsTrigger>
        </TabsList>
        <TabsContent value="pending">
          <Card>
            <CardHeader>
              <CardTitle>Restaurants Awaiting Verification</CardTitle>
            </CardHeader>
            <CardContent>
              {pendingLoading ? (
                <div className="space-y-4">Loading...</div>
              ) : (
                <ScrollArea className="h-96">
                  <div className="space-y-4">
                    {pending?.map((restaurant) => (
                      <div key={restaurant.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div>
                          <p className="font-medium">{restaurant.name}</p>
                          <p className="text-sm text-muted-foreground">
                            Owner: {restaurant.owner_name}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            Submitted {formatDistance(new Date(restaurant.submitted_at).getTime() / 1000)}
                          </p>
                        </div>
                        <div className="flex gap-2">
                          <Button size="sm" variant="outline">Reject</Button>
                          <Button size="sm">Approve</Button>
                        </div>
                      </div>
                    ))}
                    {pending?.length === 0 && (
                      <p className="text-center text-muted-foreground py-8">No pending verifications</p>
                    )}
                  </div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default AdminDashboardPage
