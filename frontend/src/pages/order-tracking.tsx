import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/axios'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { TrackingMap } from '@/components/features/tracking-map'
import { OrderTimeline } from '@/components/features/order-timeline'
import { useTranslation } from 'react-i18next'
import { Clock, MapPin, ChevronLeft } from 'lucide-react'

function OrderTrackingPage() {
  const { id } = useParams<{ id: string }>()
  const { t } = useTranslation()

  const { data: order, error } = useQuery({
    queryKey: ['order-tracking', id],
    queryFn: async () => {
      const response = await api.get(`/orders/${id}/`)
      return response.data
    },
    refetchInterval: 5000,
  })

  if (error) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <p className="text-destructive">{t('orderTracking.failedToLoad')}</p>
        <Button variant="outline" className="mt-4" asChild>
          <Link to="/orders">{t('orderTracking.viewAllOrders')}</Link>
        </Button>
      </div>
    )
  }

  const statusSteps = [
    { label: t('orderTracking.status.confirmed'), key: 'CONFIRMED' },
    { label: t('orderTracking.status.preparing'), key: 'PREPARING' },
    { label: t('orderTracking.status.ready'), key: 'READY_FOR_PICKUP' },
    { label: t('orderTracking.status.picked_up'), key: 'PICKED_UP' },
    { label: t('orderTracking.status.delivered'), key: 'DELIVERED' },
  ]

  const currentStatusIndex = order
    ? statusSteps.findIndex((s) => s.key === order.status)
    : -1

  const timelineSteps = statusSteps.map((step, index) => ({
    ...step,
    completed: index < currentStatusIndex,
    active: index === currentStatusIndex,
  }))

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <Link to="/orders">
            <Button variant="ghost" size="icon">
              <ChevronLeft className="h-5 w-5" />
            </Button>
          </Link>
          <div>
            <h1 className="text-2xl font-bold">{t('orderTracking.orderNumber', { id })}</h1>
            <p className="text-sm text-muted-foreground">{order?.restaurant_name || t('common.loading')}</p>
          </div>
        </div>
        <Badge variant={order?.status === 'DELIVERED' ? 'default' : 'secondary'}>
          {order?.status ? String(t(`status.${order.status.toUpperCase()}`, order.status.replace('_', ' '))) : t('common.loading')}
        </Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <Card>
            <CardContent className="p-6">
              <h3 className="font-semibold mb-4">{t('orderTracking.orderStatus')}</h3>
              <OrderTimeline steps={timelineSteps} />
            </CardContent>
          </Card>

          <Card className="mt-6">
            <CardContent className="p-6">
              <h3 className="font-semibold mb-4">{t('orderTracking.deliveryDetails')}</h3>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <Clock className="h-5 w-5 text-primary" />
                  <div>
                    <p className="text-sm font-medium">{t('orderTracking.estimatedArrival')}</p>
                    <p className="text-sm text-muted-foreground">{order?.estimated_arrival ? new Date(order.estimated_arrival).toLocaleString() : t('orderTracking.calculating')}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <MapPin className="h-5 w-5 text-primary" />
                  <div>
                    <p className="text-sm font-medium">{t('orderTracking.distanceRemaining')}</p>
                    <p className="text-sm text-muted-foreground">{order?.distance_remaining || t('orderTracking.calculating')}</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div>
          <TrackingMap orderId={Number(id)} />
        </div>
      </div>
    </div>
  )
}

export default OrderTrackingPage
