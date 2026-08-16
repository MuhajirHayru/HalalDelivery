import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Switch } from '@/components/ui/switch'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { formatCurrency, formatDistance, cn } from '@/lib/utils'
import { Bike, Clock, MapPin, DollarSign, Navigation, Power, TrendingUp, History, Star } from 'lucide-react'

interface DeliveryRequest {
  id: number
  orderId: number
  restaurant: { name: string; address: string }
  customer: { name: string; address: string }
  distance: number
  earnings: number
  status: 'pending' | 'accepted' | 'completed'
  createdAt: string
}

function RiderDashboardPage() {
  const { t } = useTranslation()
  const { config } = usePlatformConfig()
  const { section } = useParams<{ section?: string }>()
  const navigate = useNavigate()
  const [isOnline, setIsOnline] = useState(false)

  const { data: stats } = useQuery({
    queryKey: ['rider-stats'],
    queryFn: async () => {
      const response = await api.get('/riders/stats/')
      return response.data
    },
  })

  const { data: requests, isLoading } = useQuery({
    queryKey: ['delivery-requests'],
    queryFn: async () => {
      const response = await api.get('/riders/delivery-requests/')
      return response.data.results as DeliveryRequest[]
    },
    enabled: isOnline,
    refetchInterval: 3000,
  })

  const queryClient = useQueryClient()

  const respondMutation = useMutation({
    mutationFn: async ({ id, action }: { id: number; action: 'accept' | 'reject' }) => {
      const response = await api.post(`/riders/deliveries/${id}/${action}/`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['delivery-requests'] })
    },
  })

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold">{t('rider.dashboard')}</h1>
          <p className="text-muted-foreground">{t('rider.subtitle')}</p>
        </div>
        <div className="flex items-center gap-2">
          <Power className={cn('h-5 w-5', isOnline ? 'text-green-500 dark:text-green-400' : 'text-muted-foreground')} />
          <Switch checked={isOnline} onCheckedChange={setIsOnline} />
          <span className="text-sm font-medium">{isOnline ? t('rider.online') : t('rider.offline')}</span>
        </div>
      </div>

      <Tabs
        value={section || 'dashboard'}
        onValueChange={(v) => navigate(v === 'dashboard' ? '/driver' : `/driver/${v}`, { replace: true })}
        className="space-y-6"
      >
        <TabsList>
          <TabsTrigger value="dashboard">Dashboard</TabsTrigger>
          <TabsTrigger value="history">Order History</TabsTrigger>
          <TabsTrigger value="earnings">Earnings</TabsTrigger>
          <TabsTrigger value="ratings">Ratings</TabsTrigger>
        </TabsList>

        <TabsContent value="dashboard">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground">{t('rider.todaysEarnings')}</p>
                    <p className="text-2xl font-bold">{stats ? formatCurrency(stats.earnings_today) : formatCurrency(0)}</p>
                  </div>
                  <DollarSign className="h-8 w-8 text-green-500" />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground">{t('rider.deliveriesToday')}</p>
                    <p className="text-2xl font-bold">{stats?.deliveries_today || 0}</p>
                  </div>
                  <Bike className="h-8 w-8 text-primary" />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground">{t('rider.weeklyEarnings')}</p>
                    <p className="text-2xl font-bold">{stats ? formatCurrency(stats.weekly_earnings) : formatCurrency(0)}</p>
                  </div>
                  <TrendingUp className="h-8 w-8 text-blue-500" />
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>{t('rider.deliveryRequests')}</CardTitle>
            </CardHeader>
            <CardContent>
              {!isOnline ? (
                <div className="text-center py-12 text-muted-foreground">
                  <Power className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>{t('rider.goOnline')}</p>
                </div>
              ) : isLoading ? (
                <div className="space-y-4">{t('common.loading')}</div>
              ) : requests && requests.length > 0 ? (
                <ScrollArea className="min-h-[300px] max-h-[60vh]">
                  <div className="space-y-4">
                    {requests.map((request) => (
                      <div key={request.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="space-y-1">
                          <p className="font-medium">Order #{request.orderId}</p>
                          <p className="text-sm text-muted-foreground">{request.restaurant.name}</p>
                          <div className="flex items-center gap-4 text-xs text-muted-foreground">
                            <span className="flex items-center gap-1">
                              <MapPin className="h-3 w-3" />
                              {formatDistance(request.distance)}
                            </span>
                            <span className="flex items-center gap-1">
                              <Clock className="h-3 w-3" />
                              {config.standard_delivery.min_minutes}-{config.standard_delivery.max_minutes} min
                            </span>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="font-semibold text-green-600 dark:text-green-400">{formatCurrency(request.earnings)}</p>
                          <div className="flex gap-2 mt-2">
                            <Button size="sm" variant="outline" disabled={respondMutation.isPending} onClick={() => respondMutation.mutate({ id: request.id, action: 'reject' })}>{t('rider.decline')}</Button>
                            <Button size="sm" disabled={respondMutation.isPending} onClick={() => respondMutation.mutate({ id: request.id, action: 'accept' })}>{t('rider.accept')}</Button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </ScrollArea>
              ) : (
                <div className="text-center py-12 text-muted-foreground">
                  <Navigation className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>{t('rider.noRequests')}</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="history">
          <Card>
            <CardHeader><CardTitle>Order History</CardTitle></CardHeader>
            <CardContent>
              <div className="text-center py-12 text-muted-foreground">
                <History className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Completed deliveries will appear here</p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="earnings">
          <Card>
            <CardHeader><CardTitle>Earnings Overview</CardTitle></CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                <Card>
                  <CardContent className="p-6 text-center">
                    <DollarSign className="h-8 w-8 mx-auto text-green-500 mb-2" />
                    <p className="text-3xl font-bold">{stats ? formatCurrency(stats.earnings_today) : formatCurrency(0)}</p>
                    <p className="text-sm text-muted-foreground">Today</p>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="p-6 text-center">
                    <TrendingUp className="h-8 w-8 mx-auto text-blue-500 mb-2" />
                    <p className="text-3xl font-bold">{stats ? formatCurrency(stats.weekly_earnings) : formatCurrency(0)}</p>
                    <p className="text-sm text-muted-foreground">This Week</p>
                  </CardContent>
                </Card>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="ratings">
          <Card>
            <CardHeader><CardTitle>Your Ratings</CardTitle></CardHeader>
            <CardContent>
              <div className="text-center py-12 text-muted-foreground">
                <Star className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Ratings from customers will appear here</p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

export default RiderDashboardPage
