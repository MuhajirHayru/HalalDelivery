import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet'
import { Button } from '@/components/ui/button'
import { Navigation, Locate } from 'lucide-react'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

function MapView({ center, zoom = 13 }: { center: [number, number]; zoom?: number }) {
  const [mapCenter, setMapCenter] = useState<[number, number]>(center)

  const LocationMarker = () => {
    const [position, setPosition] = useState<[number, number] | null>(null)
    const map = useMap()

    useEffect(() => {
      map.locate({ setView: true, maxZoom: 16 })
      map.on('locationfound', (e) => {
        setPosition([e.latlng.lat, e.latlng.lng])
      })
    }, [map])

    return position === null ? null : (
      <Marker position={position}>
        <Popup>You are here</Popup>
      </Marker>
    )
  }

  return (
    <div className="relative h-96 w-full rounded-xl overflow-hidden border border-border">
      <MapContainer
        center={mapCenter}
        zoom={zoom}
        className="h-full w-full z-0"
        scrollWheelZoom={false}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <LocationMarker />
      </MapContainer>
    </div>
  )
}

export { MapView }
