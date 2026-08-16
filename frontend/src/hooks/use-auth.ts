import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/axios'
import { useAuthStore } from '@/store/auth-store'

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

function useAuth() {
  const { user, setAuth, clearAuth } = useAuthStore()
  const [loading, setLoading] = useState(true)

  const fetchUser = useCallback(async () => {
    const storedToken = sessionStorage.getItem('access_token')
    if (storedToken) {
      try {
        const res = await api.get('/accounts/users/me/')
        const userData = res.data as User
        setAuth(userData, storedToken)
      } catch {
        clearAuth()
      } finally {
        setLoading(false)
      }
    } else {
      setLoading(false)
    }
  }, [setAuth, clearAuth])

  useEffect(() => {
    fetchUser()
  }, [fetchUser])

  const login = async (email: string, password: string) => {
    const response = await api.post('/accounts/login/', { email, password })
    const { access, refresh } = response.data
    sessionStorage.setItem('access_token', access)
    if (refresh) sessionStorage.setItem('refresh_token', refresh)

    const userRes = await api.get('/accounts/users/me/')
    const userData = userRes.data as User
    setAuth(userData, access, refresh)
    return { ...response.data, user: userData }
  }

  const register = async (data: Record<string, unknown>) => {
    const response = await api.post('/accounts/register/', data)
    return response.data
  }

  const logout = () => {
    api.post('/accounts/logout/').catch(() => {})
    clearAuth()
  }

  return { user: user as User | null, loading, login, register, logout }
}

export { useAuth }
