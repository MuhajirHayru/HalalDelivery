import { useEffect, useRef, useState, useCallback } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

interface LocationPickerProps {
  latitude: string
  longitude: string
  onLocationChange: (lat: string, lng: string, address: string) => void
}

interface SearchResult {
  display_name: string
  lat: string
  lon: string
}

function LocationPicker({ latitude, longitude, onLocationChange }: LocationPickerProps) {
  const mapRef = useRef<HTMLDivElement>(null)
  const mapInstanceRef = useRef<L.Map | null>(null)
  const markerRef = useRef<L.Marker | null>(null)
  const searchTimeoutRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined)
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])
  const [showResults, setShowResults] = useState(false)
  const [searching, setSearching] = useState(false)

  const updateLocation = useCallback(async (lat: number, lng: number) => {
    const latStr = lat.toFixed(6)
    const lngStr = lng.toFixed(6)

    if (markerRef.current) {
      markerRef.current.setLatLng([lat, lng])
    } else if (mapInstanceRef.current) {
      markerRef.current = L.marker([lat, lng], { draggable: true }).addTo(mapInstanceRef.current)
    }

    mapInstanceRef.current?.setView([lat, lng], 15)

    let address = `${latStr}, ${lngStr}`
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lng}&format=json&addressdetails=1`
      )
      const data = await res.json()
      if (data.display_name) address = data.display_name
    } catch { /* reverse geocoding is best-effort */ }

    onLocationChange(latStr, lngStr, address)
  }, [onLocationChange])

  useEffect(() => {
    if (!mapRef.current || mapInstanceRef.current) return

    const defaultLat = parseFloat(latitude) || 9.03
    const defaultLng = parseFloat(longitude) || 38.74

    const map = L.map(mapRef.current, {
      center: [defaultLat, defaultLng],
      zoom: 13,
      zoomControl: true,
    })

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map)

    if (latitude && longitude) {
      markerRef.current = L.marker([defaultLat, defaultLng], { draggable: true }).addTo(map)
      markerRef.current.on('dragend', async () => {
        const pos = markerRef.current!.getLatLng()
        await updateLocation(pos.lat, pos.lng)
      })
    }

    map.on('click', async (e: L.LeafletMouseEvent) => {
      await updateLocation(e.latlng.lat, e.latlng.lng)
    })

    mapInstanceRef.current = map

    return () => {
      map.remove()
      mapInstanceRef.current = null
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleSearch = (query: string) => {
    setSearchQuery(query)
    if (searchTimeoutRef.current) clearTimeout(searchTimeoutRef.current)

    if (!query.trim()) {
      setSearchResults([])
      setShowResults(false)
      return
    }

    setSearching(true)
    searchTimeoutRef.current = setTimeout(async () => {
      try {
        const res = await fetch(
          `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query)}&format=json&limit=5&countrycodes=ET`
        )
        const data = await res.json()
        setSearchResults(data)
        setShowResults(true)
      } catch {
        setSearchResults([])
      }
      setSearching(false)
    }, 500)
  }

  const selectResult = async (result: SearchResult) => {
    setSearchQuery(result.display_name)
    setShowResults(false)
    const lat = parseFloat(result.lat)
    const lng = parseFloat(result.lon)
    await updateLocation(lat, lng)
  }

  return (
    <div className="space-y-2">
      <div className="relative">
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => handleSearch(e.target.value)}
          placeholder="Search for a location (e.g., Bahir Dar, Gondar, Amhara Region...)"
          className="w-full h-10 rounded-md border border-input bg-background px-3 py-2 text-sm"
        />
        {searching && (
          <div className="absolute right-3 top-2.5">
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          </div>
        )}
        {showResults && searchResults.length > 0 && (
          <div className="absolute z-50 w-full mt-1 bg-background border border-border rounded-md shadow-lg max-h-48 overflow-y-auto">
            {searchResults.map((r, i) => (
              <button
                key={i}
                type="button"
                onClick={() => selectResult(r)}
                className="w-full text-left px-3 py-2 text-sm hover:bg-accent border-b border-border last:border-0"
              >
                {r.display_name}
              </button>
            ))}
          </div>
        )}
      </div>
      <div
        ref={mapRef}
        className="w-full h-64 rounded-lg border border-border overflow-hidden"
        style={{ zIndex: 1 }}
      />
    </div>
  )
}

export { LocationPicker }
