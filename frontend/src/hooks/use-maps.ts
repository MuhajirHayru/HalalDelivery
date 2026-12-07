import { useCallback } from 'react'
import { getDirections as fetchDirections } from '@/lib/maps-api'

function useMaps() {
  const calculateDistance = useCallback(
    (lat1: number, lon1: number, lat2: number, lon2: number) => {
      const R = 6371
      const dLat = ((lat2 - lat1) * Math.PI) / 180
      const dLon = ((lon2 - lon1) * Math.PI) / 180
      const a =
        Math.sin(dLat / 2) * Math.sin(dLat / 2) +
        Math.cos((lat1 * Math.PI) / 180) *
          Math.cos((lat2 * Math.PI) / 180) *
          Math.sin(dLon / 2) *
          Math.sin(dLon / 2)
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
      return R * c
    },
    []
  )

  const getDirections = useCallback(
    async (origin: [number, number], destination: [number, number]) => {
      try {
        const route = await fetchDirections(origin, destination)
        if (route) {
          return {
            distance: route.distance,
            duration: route.duration,
            coordinates: route.coordinates,
          }
        }
      } catch {
        /* fall back to the public OSRM service below */
      }

      try {
        const response = await fetch(
          `https://router.project-osrm.org/route/v1/driving/${origin[1]},${origin[0]};${destination[1]},${destination[0]}?overview=full&geometries=geojson`
        )
        const data = await response.json()
        if (data.routes && data.routes[0]) {
          const coords = data.routes[0].geometry.coordinates.map(
            (c: [number, number]) => [c[1], c[0]] as [number, number]
          )
          return {
            distance: data.routes[0].distance / 1000,
            duration: Math.round(data.routes[0].duration / 60),
            coordinates: coords,
          }
        }
      } catch {
        /* routing is best-effort */
      }
      return null
    },
    []
  )

  return { calculateDistance, getDirections }
}

export { useMaps }
