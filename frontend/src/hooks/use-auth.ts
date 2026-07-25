import { useState, useEffect } from 'react'
import { api } from '@/lib/axios'

interface User {
  id: number
  email: string
  fullName: string
  phone: string
  role: string
  avatar: string
}

function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = sessionStorage.getItem('access_token')
    if (token) {
      api.get('/auth/me/')
        .then((res) => setUser(res.data))
        .catch(() => sessionStorage.removeItem('access_token'))
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (email: string, password: string) => {
    const response = await api.post('/auth/login/', { email, password })
    sessionStorage.setItem('access_token', response.data.access)
    sessionStorage.setItem('refresh_token', response.data.refresh)
    const userRes = await api.get('/auth/me/')
    setUser(userRes.data)
    return response.data
  }

  const register = async (data: Record<string, unknown>) => {
    const response = await api.post('/auth/register/', data)
    return response.data
  }

  const logout = () => {
    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('refresh_token')
    setUser(null)
  }

  return { user, loading, login, register, logout }
}

export { useAuth }
