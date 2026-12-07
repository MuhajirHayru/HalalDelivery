const env = import.meta.env

const gebetaEnabled = String(env.VITE_GEBETA_TILES ?? 'true') !== 'false'
const proxyTileUrl = env.VITE_MAP_TILE_URL || '/api/v1/locations/tiles/{z}/{x}/{y}.png'
const osmTileUrl =
  env.VITE_OPENSTREETMAP_URL || 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
const directGebetaKey = env.VITE_GEBETA_MAPS_API_KEY as string | undefined

const directGebetaUrl = directGebetaKey
  ? `https://tiles.gebeta.app/tiles/raster/{z}/{x}/{y}.png?apiKey=${directGebetaKey}`
  : null

export const MAP_TILE_URL = gebetaEnabled
  ? directGebetaUrl || proxyTileUrl
  : osmTileUrl

export const MAP_TILE_ATTRIBUTION = gebetaEnabled
  ? '&copy; <a href="https://gebeta.app" target="_blank" rel="noreferrer">Gebeta Maps</a>'
  : '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a> contributors'

export const MAP_TILE_MAX_ZOOM = gebetaEnabled ? 18 : 19

export const MAP_DEFAULT_CENTER: [number, number] = [9.0054, 38.7636]
