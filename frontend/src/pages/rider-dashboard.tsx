import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { formatCurrency, formatDistance, cn } from '@/lib/utils'
import { Bike, Clock, MapPin, DollarSign, Navigation, Power, TrendingUp } from 'lucide-react'
import { motion } from 'framer-motion'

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
  const [isOnline, setIsOnline] = useState(false)

  const { data: stats } = useQuery({
    queryKey: ['rider-stats'],
    queryFn: async () => {
      const response = await api.get('/riders/stats/')
      return response.data
    },
    enabled: isOnline,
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

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">Rider Dashboard</h1>
          <p className="text-muted-foreground">Manage your deliveries and earnings</p>
        </div>
        <div className="flex items-center gap-2">
          <Power className={cn('h-5 w-5', isOnline ? 'text-green-500' : 'text-muted-foreground')} />
          <Switch checked={isOnline} onCheckedChange={setIsOnline} />
          <span className="text-sm font-medium">{isOnline ? 'Online' : 'Offline'}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Today's Earnings</p>
                <p className="text-2xl font-bold">{stats ? formatCurrency(stats.today_earnings) : '$0.00'}</p>
              </div>
              <DollarSign className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Deliveries Today</p>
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
                <p className="text-sm text-muted-foreground">Weekly Earnings</p>
                <p className="text-2xl font-bold">{stats ? formatCurrency(stats.weekly_earnings) : '$0.00'}</p>
              </div>
              <TrendingUp className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Delivery Requests</CardTitle>
        </CardHeader>
        <CardContent>
          {!isOnline ? (
            <div className="text-center py-12 text-muted-foreground">
              <Power className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>Go online to see available delivery requests</p>
            </div>
          ) : isLoading ? (
            <div className="space-y-4">Loading...</div>
          ) : requests && requests.length > 0 ? (
            <ScrollArea className="h-96">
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
                          15-25 min
                        </span>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-green-600">{formatCurrency(request.earnings)}</p>
                      <div className="flex gap-2 mt-2">
                        <Button size="sm" variant="outline">Decline</Button>
                        <Button size="sm">Accept</Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          ) : (
            <div className="text-center py-12 text-muted-foreground">
              <Navigation className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>No delivery requests right now</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

export default RiderDashboardPage
