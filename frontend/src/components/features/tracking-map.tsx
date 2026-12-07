import { useQuery } from '@tanstack/react-query'
import { MapView } from '@/components/features/map'
import { Skeleton } from '@/components/ui/skeleton'
import { api } from '@/lib/axios'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { Bike, Navigation } from 'lucide-react'

interface TrackingMapProps {
  orderId: number
}

function TrackingMap({ orderId }: TrackingMapProps) {
  const { config } = usePlatformConfig()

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

  const hasRiderPosition = tracking?.rider_latitude != null && tracking?.rider_longitude != null
  const locationIsFresh = hasRiderPosition && !tracking?.rider_location_is_stale
  const riderPosition: [number, number] = locationIsFresh
    ? [tracking.rider_latitude, tracking.rider_longitude]
    : [
        tracking?.restaurant_latitude ?? config.default_map_center.lat,
        tracking?.restaurant_longitude ?? config.default_map_center.lng,
      ]

  return (
    <div className="relative h-96 w-full rounded-xl overflow-hidden border border-border">
      <MapView center={riderPosition} zoom={14} />
      <div className="absolute top-4 left-4 z-[400] glass rounded-lg p-3 space-y-2">
        <div className="flex items-center gap-2 text-sm">
          <Bike className="h-4 w-4 text-primary" />
          <span className="font-medium">
            {locationIsFresh ? `Rider is ${tracking?.estimated_arrival || 'en route'}` : 'Location not updated'}
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <Navigation className="h-3 w-3" />
          <span>
            {tracking?.rider_location_updated_at
              ? `Last updated ${new Date(tracking.rider_location_updated_at).toLocaleString()}`
              : tracking?.distance_remaining || 'Waiting for first location update'}
          </span>
        </div>
      </div>
    </div>
  )
}

export { TrackingMap }
