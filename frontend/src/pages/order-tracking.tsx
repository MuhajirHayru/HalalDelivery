import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/axios'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { TrackingMap } from '@/components/features/tracking-map'
import { OrderTimeline } from '@/components/features/order-timeline'
import { useToast } from '@/components/ui/toast'
import { cn, formatCurrency, formatDistance } from '@/lib/utils'
import { Bike, Clock, MapPin, ChevronLeft } from 'lucide-react'
import { motion } from 'framer-motion'

interface TrackingResponse {
  id: number
  status: 'pending' | 'confirmed' | 'preparing' | 'ready' | 'picked_up' | 'delivered'
  estimated_arrival: string
  distance_remaining: string
  rider_latitude?: number
  rider_longitude?: number
  restaurant_latitude?: number
  restaurant_longitude?: number
  restaurant_name: string
}

const statusSteps = [
  { label: 'Order Confirmed', key: 'confirmed' },
  { label: 'Preparing', key: 'preparing' },
  { label: 'Ready for Pickup', key: 'ready' },
  { label: 'Picked Up', key: 'picked_up' },
  { label: 'Delivered', key: 'delivered' },
]

function OrderTrackingPage() {
  const { id } = useParams<{ id: string }>()
  const { toast } = useToast()

  const { data: order, isLoading, error } = useQuery({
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
        <p className="text-destructive">Failed to load order tracking.</p>
        <Button variant="outline" className="mt-4" asChild>
          <Link to="/orders">View All Orders</Link>
        </Button>
      </div>
    )
  }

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
            <h1 className="text-2xl font-bold">Order #{id}</h1>
            <p className="text-sm text-muted-foreground">{order?.restaurant_name || 'Loading...'}</p>
          </div>
        </div>
        <Badge variant={order?.status === 'delivered' ? 'default' : 'secondary'}>
          {order?.status?.replace('_', ' ') || 'Loading'}
        </Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div>
          <Card>
            <CardContent className="p-6">
              <h3 className="font-semibold mb-4">Order Status</h3>
              <OrderTimeline status={order?.status || ''} steps={timelineSteps} />
            </CardContent>
          </Card>

          <Card className="mt-6">
            <CardContent className="p-6">
              <h3 className="font-semibold mb-4">Delivery Details</h3>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <Clock className="h-5 w-5 text-primary" />
                  <div>
                    <p className="text-sm font-medium">Estimated Arrival</p>
                    <p className="text-sm text-muted-foreground">{order?.estimated_arrival || 'Calculating...'}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <MapPin className="h-5 w-5 text-primary" />
                  <div>
                    <p className="text-sm font-medium">Distance Remaining</p>
                    <p className="text-sm text-muted-foreground">{order?.distance_remaining || 'Calculating...'}</p>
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
