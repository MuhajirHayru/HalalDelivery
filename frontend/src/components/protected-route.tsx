import { useEffect, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/store/auth-store'
import { api } from '@/lib/axios'
import { Loader2 } from 'lucide-react'

interface ProtectedRouteProps {
  children: React.ReactNode
  allowedRoles?: string[]
}

const ROLE_LOGIN_MAP: Record<string, string> = {
  SUPER_ADMIN: '/super-admin/login',
  ADMIN: '/admin/login',
  RESTAURANT_OWNER: '/restaurant/login',
  RESTAURANT_STAFF: '/restaurant/login',
  DELIVERY_RIDER: '/driver/login',
  SUPPORT_AGENT: '/support/login',
  CUSTOMER: '/customer/login',
}

const ROLE_HOME: Record<string, string> = {
  SUPER_ADMIN: '/super-admin',
  ADMIN: '/admin',
  RESTAURANT_OWNER: '/restaurant',
  RESTAURANT_STAFF: '/restaurant',
  DELIVERY_RIDER: '/driver',
  SUPPORT_AGENT: '/support-agent',
  CUSTOMER: '/browse',
}

function getLoginForPath(pathname: string): string {
  if (pathname.startsWith('/super-admin')) return ROLE_LOGIN_MAP.SUPER_ADMIN
  if (pathname.startsWith('/admin')) return ROLE_LOGIN_MAP.ADMIN
  if (pathname.startsWith('/restaurant')) return ROLE_LOGIN_MAP.RESTAURANT_OWNER
  if (pathname.startsWith('/driver')) return ROLE_LOGIN_MAP.DELIVERY_RIDER
  if (pathname.startsWith('/support-agent')) return ROLE_LOGIN_MAP.SUPPORT_AGENT
  return '/customer/login'
}

function getHomeForRole(role: string): string {
  return ROLE_HOME[role] || '/browse'
}

export function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, setAuth, clearAuth } = useAuthStore()
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    let cancelled = false

    const checkAuth = async () => {
      const token = sessionStorage.getItem('access_token')
      if (!token) {
        navigate(getLoginForPath(location.pathname))
        return
      }

      if (user) {
        if (allowedRoles && !allowedRoles.includes(user.role)) {
          navigate(getHomeForRole(user.role))
          return
        }
        if (!cancelled) setChecking(false)
        return
      }

      try {
        const res = await api.get('/accounts/users/me/')
        if (cancelled) return
        setAuth(res.data, token)
        if (allowedRoles && !allowedRoles.includes(res.data.role)) {
          navigate(getHomeForRole(res.data.role))
          return
        }
      } catch {
        if (cancelled) return
        clearAuth()
        sessionStorage.removeItem('access_token')
        sessionStorage.removeItem('refresh_token')
        navigate(getLoginForPath(location.pathname))
        return
      }
      if (!cancelled) setChecking(false)
    }

    checkAuth()
    return () => { cancelled = true }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  if (checking) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    )
  }

  return <>{children}</>
}
