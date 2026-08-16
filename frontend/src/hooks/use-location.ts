import { useState, useEffect } from 'react'

interface Location {
  latitude: number
  longitude: number
  address: string
}

function useLocation() {
  const [location, setLocation] = useState<Location | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported')
      return
    }

    const handleSuccess = (position: GeolocationPosition) => {
      setLocation({
        latitude: position.coords.latitude,
        longitude: position.coords.longitude,
        address: 'Current Location',
      })
    }

    const handleError = (err: GeolocationPositionError) => setError(err.message)

    if (navigator.permissions) {
      navigator.permissions.query({ name: 'geolocation' }).then((result) => {
        if (result.state === 'denied') {
          setError('Geolocation permission denied')
          return
        }
        navigator.geolocation.getCurrentPosition(handleSuccess, handleError)
      })
    } else {
      navigator.geolocation.getCurrentPosition(handleSuccess, handleError)
    }
  }, [])

  return { location, address: location?.address || null, error }
}

export { useLocation }
