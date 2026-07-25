import { create } from 'zustand'

interface AuthState {
  user: { id: number; email: string; fullName: string; role: string } | null
  token: string | null
  setAuth: (user: AuthState['user'], token: string) => void
  clearAuth: () => void
}

// Tokens stored in sessionStorage (shorter-lived than localStorage, cleared on tab close).
// For maximum security, migrate to httpOnly cookies served by the backend.
const TOKEN_KEY = 'access_token'
const REFRESH_KEY = 'refresh_token'

const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: sessionStorage.getItem(TOKEN_KEY),
  setAuth: (user, token) => {
    sessionStorage.setItem(TOKEN_KEY, token)
    set({ user, token })
  },
  clearAuth: () => {
    sessionStorage.removeItem(TOKEN_KEY)
    sessionStorage.removeItem(REFRESH_KEY)
    set({ user: null, token: null })
  },
}))

export { useAuthStore }
