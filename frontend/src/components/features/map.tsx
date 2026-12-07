import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import { MAP_TILE_ATTRIBUTION, MAP_TILE_MAX_ZOOM, MAP_TILE_URL } from '@/lib/map-config'

function MapView({ center, zoom = 13 }: { center: [number, number]; zoom?: number }) {
  const mapCenter = center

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
          attribution={MAP_TILE_ATTRIBUTION}
          url={MAP_TILE_URL}
          maxZoom={MAP_TILE_MAX_ZOOM}
        />
        <LocationMarker />
      </MapContainer>
    </div>
  )
}

export { MapView }
