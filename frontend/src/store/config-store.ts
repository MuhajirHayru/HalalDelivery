import { create } from 'zustand'
import { api } from '@/lib/axios'

interface PlatformConfig {
  currency: string
  tax_percentage: number
  delivery_fee_base: number
  service_fee_percentage: number
  minimum_order_amount: number
  free_delivery_threshold: number
  express_delivery_fee: number
  max_delivery_radius_km: number
  chapa_enabled: boolean
  cash_on_delivery_enabled: boolean
  wallet_topup_enabled: boolean
  platform_name: string
  platform_tagline: string
  default_map_center: { lat: number; lng: number }
  quick_topup_amounts: number[]
  supported_languages: string[]
  cuisine_types: string[]
  standard_delivery: { min_minutes: number; max_minutes: number }
  express_delivery: { min_minutes: number; max_minutes: number }
}

const DEFAULT_CONFIG: PlatformConfig = {
  currency: 'ETB',
  tax_percentage: 8,
  delivery_fee_base: 5.00,
  service_fee_percentage: 10,
  minimum_order_amount: 10.00,
  free_delivery_threshold: 50.00,
  express_delivery_fee: 3.99,
  max_delivery_radius_km: 30,
  chapa_enabled: true,
  cash_on_delivery_enabled: true,
  wallet_topup_enabled: true,
  platform_name: 'HalalDelivery',
  platform_tagline: 'Premium Halal Food Delivery',
  default_map_center: { lat: 9.0054, lng: 38.7636 },
  quick_topup_amounts: [50, 100, 200, 500],
  supported_languages: ['en', 'ar', 'fr'],
  cuisine_types: ['Ethiopian', 'Middle Eastern', 'South Asian', 'Turkish', 'Indonesian', 'Moroccan'],
  standard_delivery: { min_minutes: 30, max_minutes: 45 },
  express_delivery: { min_minutes: 15, max_minutes: 20 },
}

interface ConfigState {
  config: PlatformConfig
  isLoaded: boolean
  isLoading: boolean
  fetchConfig: () => Promise<void>
}

const useConfigStore = create<ConfigState>((set, get) => ({
  config: DEFAULT_CONFIG,
  isLoaded: false,
  isLoading: false,

  fetchConfig: async () => {
    if (get().isLoaded || get().isLoading) return
    set({ isLoading: true })
    try {
      const response = await api.get('/analytics/platform/config/')
      set({ config: { ...DEFAULT_CONFIG, ...response.data }, isLoaded: true, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },
}))

export { useConfigStore }
export type { PlatformConfig }
