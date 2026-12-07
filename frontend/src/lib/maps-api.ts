import { api } from '@/lib/axios'

export interface PlaceResult {
  id?: string | number
  name: string
  display_name: string
  lat: number
  lng: number
  address?: Record<string, string>
  category?: string
  source?: string
}

export interface RouteResult {
  distance: number
  duration: number
  coordinates: [number, number][]
  source?: string
}

interface GeocodeOptions {
  limit?: number
  country?: string
  proximity?: string
  language?: string
}

async function geocode(query: string, options: GeocodeOptions = {}): Promise<PlaceResult[]> {
  const { data } = await api.get('/locations/geocode/', {
    params: {
      q: query,
      limit: options.limit ?? 5,
      country: options.country ?? 'et',
      proximity: options.proximity,
      language: options.language,
    },
  })
  return data.results || []
}

async function reverseGeocode(
  lat: number | string,
  lng: number | string,
  size = 1
): Promise<PlaceResult[]> {
  const { data } = await api.get('/locations/reverse-geocode/', {
    params: { lat, lon: lng, size },
  })
  return data.results || []
}

async function getDirections(
  origin: [number, number],
  destination: [number, number]
): Promise<RouteResult | null> {
  const { data } = await api.get('/locations/directions/', {
    params: {
      origin: `${origin[0]},${origin[1]}`,
      destination: `${destination[0]},${destination[1]}`,
    },
  })
  if (!data?.coordinates?.length) return null
  return data as RouteResult
}

export { geocode, reverseGeocode, getDirections }
