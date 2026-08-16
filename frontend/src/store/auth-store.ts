import { create } from 'zustand'

interface User {
  id: string | number
  email: string
  full_name?: string
  name?: string
  phone?: string
  role: string
  status?: string
  is_verified?: boolean
  avatar?: string
}

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  setAuth: (user: User, token: string, refreshToken?: string) => void
  clearAuth: () => void
  updateUser: (updates: Partial<User>) => void
  isAdmin: () => boolean
  isSuperAdmin: () => boolean
  isRestaurantOwner: () => boolean
  isRider: () => boolean
  isCustomer: () => boolean
}

const TOKEN_KEY = 'access_token'
const REFRESH_KEY = 'refresh_token'

const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: sessionStorage.getItem(TOKEN_KEY),
  refreshToken: sessionStorage.getItem(REFRESH_KEY),

  setAuth: (user, token, refreshToken) => {
    sessionStorage.setItem(TOKEN_KEY, token)
    if (refreshToken) sessionStorage.setItem(REFRESH_KEY, refreshToken)
    set({ user, token, refreshToken: refreshToken || get().refreshToken })
  },

  clearAuth: () => {
    sessionStorage.removeItem(TOKEN_KEY)
    sessionStorage.removeItem(REFRESH_KEY)
    set({ user: null, token: null, refreshToken: null })
  },

  updateUser: (updates) => {
    const current = get().user
    if (current) set({ user: { ...current, ...updates } })
  },

  isAdmin: () => {
    const role = get().user?.role
    return role === 'SUPER_ADMIN' || role === 'ADMIN'
  },

  isSuperAdmin: () => get().user?.role === 'SUPER_ADMIN',
  isRestaurantOwner: () => get().user?.role === 'RESTAURANT_OWNER',
  isRider: () => get().user?.role === 'DELIVERY_RIDER',
  isCustomer: () => get().user?.role === 'CUSTOMER',
}))

export { useAuthStore }
export type { User }
