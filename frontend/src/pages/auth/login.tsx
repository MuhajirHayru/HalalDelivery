import { useState, useEffect } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { useAuthStore } from '@/store/auth-store'

const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
})

type LoginForm = z.infer<typeof loginSchema>

function LoginPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [, setIsDark] = useState(false)
  const { toast } = useToast()
  const { setAuth } = useAuthStore()

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
  })

  useEffect(() => {
    const saved = localStorage.getItem('theme')
    if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
      setIsDark(true)
      document.documentElement.classList.add('dark')
    }
  }, [])

  const loginMutation = useMutation({
    mutationFn: async (data: LoginForm) => {
      const response = await api.post('/accounts/login/', data)
      return response.data
    },
    onSuccess: async (data) => {
      const { access, refresh } = data
      sessionStorage.setItem('access_token', access)
      sessionStorage.setItem('refresh_token', refresh)

      try {
        const userRes = await api.get('/accounts/users/me/')
        setAuth(userRes.data, access, refresh)

        const role = userRes.data.role
        if (role === 'SUPER_ADMIN') {
          navigate('/super-admin-dashboard')
        } else if (role === 'ADMIN') {
          navigate('/admin-dashboard')
        } else if (role === 'RESTAURANT_OWNER' || role === 'RESTAURANT_STAFF') {
          navigate('/restaurant-dashboard')
        } else if (role === 'DELIVERY_RIDER') {
          navigate('/rider-dashboard')
        } else {
          navigate('/browse')
        }
      } catch {
        const role = data.role
        setAuth({ id: data.id || 0, email: data.email || '', role: role || 'CUSTOMER', full_name: data.full_name || '' }, access, refresh)
        if (role === 'SUPER_ADMIN') {
          navigate('/super-admin-dashboard')
        } else if (role === 'ADMIN') {
          navigate('/admin-dashboard')
        } else if (role === 'RESTAURANT_OWNER' || role === 'RESTAURANT_STAFF') {
          navigate('/restaurant-dashboard')
        } else if (role === 'DELIVERY_RIDER') {
          navigate('/rider-dashboard')
        } else {
          navigate('/browse')
        }
      }
    },
    onError: (error: any) => {
      const data = error.response?.data
      const msg = data?.error?.message?.detail
        || data?.error?.message?.email?.[0]
        || data?.error?.message
        || data?.detail
        || data?.email?.[0]
        || data?.non_field_errors?.[0]
        || 'Login failed. Please check your credentials.'
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg))
    },
  })

  const onSubmit = (data: LoginForm) => {
    loginMutation.mutate(data)
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <h1 className="text-2xl font-bold">{t('auth.loginTitle')}</h1>
        <p className="text-sm text-muted-foreground">
          {t('auth.loginSubtitle')}
        </p>
      </div>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="space-y-2">
          <label className="text-sm font-medium">{t('auth.email')}</label>
          <Input type="email" placeholder={t('auth.emailPlaceholder')} {...register('email')} />
          {errors.email && (
            <p className="text-sm text-destructive">{errors.email.message}</p>
          )}
        </div>
        <div className="space-y-2">
          <label className="text-sm font-medium">{t('auth.password')}</label>
          <Input type="password" placeholder="••••••••" {...register('password')} />
          {errors.password && (
            <p className="text-sm text-destructive">{errors.password.message}</p>
          )}
        </div>
        <Button type="submit" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? t('auth.signingIn') : t('common.login')}
        </Button>
      </form>
      <div className="text-center text-sm">
        <span className="text-muted-foreground">{t('auth.noAccount')} </span>
        <Link to="/register" className="text-primary hover:underline">
          {t('common.register')}
        </Link>
      </div>
    </div>
  )
}

export default LoginPage
