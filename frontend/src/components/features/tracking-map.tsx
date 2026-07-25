import { useQuery } from '@tanstack/react-query'
import { MapView } from '@/components/features/map'
import { Skeleton } from '@/components/ui/skeleton'
import { api } from '@/lib/axios'
import { Bike, Navigation } from 'lucide-react'

interface TrackingMapProps {
  orderId: number
}

function TrackingMap({ orderId }: TrackingMapProps) {
  const { data: tracking, isLoading } = useQuery({
    queryKey: ['tracking', orderId],
    queryFn: async () => {
      const response = await api.get(`/orders/${orderId}/tracking/`)
      return response.data
    },
    refetchInterval: 5000,
  })

  if (isLoading) {
    return <Skeleton className="h-96 w-full rounded-xl" />
  }

  const riderPosition: [number, number] = tracking?.rider_latitude && tracking?.rider_longitude
    ? [tracking.rider_latitude, tracking.rider_longitude]
    : [51.505, -0.09]

  const destination: [number, number] = tracking?.restaurant_latitude && tracking?.restaurant_longitude
    ? [tracking.restaurant_latitude, tracking.restaurant_longitude]
    : [51.51, -0.1]

  return (
    <div className="relative h-96 w-full rounded-xl overflow-hidden border border-border">
      <MapView center={riderPosition} zoom={14} />
      <div className="absolute top-4 left-4 z-[400] glass rounded-lg p-3 space-y-2">
        <div className="flex items-center gap-2 text-sm">
          <Bike className="h-4 w-4 text-primary" />
          <span className="font-medium">Rider is {tracking?.estimated_arrival || 'en route'}</span>
        </div>
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <Navigation className="h-3 w-3" />
          <span>{tracking?.distance_remaining || 'Calculating...'}</span>
        </div>
      </div>
    </div>
  )
}

export { TrackingMap }
