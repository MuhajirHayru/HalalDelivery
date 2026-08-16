import { useEffect } from 'react'
import { useConfigStore } from '@/store/config-store'

function usePlatformConfig() {
  const { config, isLoaded, isLoading, fetchConfig } = useConfigStore()

  useEffect(() => {
    if (!isLoaded && !isLoading) {
      fetchConfig()
    }
  }, [isLoaded, isLoading, fetchConfig])

  return { config, isLoaded, isLoading }
}

export { usePlatformConfig }
