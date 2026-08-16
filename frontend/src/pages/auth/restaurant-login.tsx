import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { useAuthStore } from '@/store/auth-store'
import { Store } from 'lucide-react'

const schema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
})

type Form = z.infer<typeof schema>

function RestaurantLoginPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const { setAuth } = useAuthStore()
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<Form>({ resolver: zodResolver(schema) })

  const mutation = useMutation({
    mutationFn: async (data: Form) => {
      const res = await api.post('/accounts/login/', data)
      return res.data
    },
    onSuccess: async (data) => {
      sessionStorage.setItem('access_token', data.access)
      sessionStorage.setItem('refresh_token', data.refresh)
      try {
        const userRes = await api.get('/accounts/users/me/')
        setAuth(userRes.data, data.access, data.refresh)
        if (userRes.data.role === 'RESTAURANT_OWNER' || userRes.data.role === 'RESTAURANT_STAFF') {
          navigate('/restaurant')
        } else if (userRes.data.role === 'SUPER_ADMIN') {
          navigate('/super-admin')
        } else if (userRes.data.role === 'ADMIN') {
          navigate('/admin')
        } else {
          navigate('/restaurant/login')
          toast({ title: 'Access denied. This is the Restaurant login.' })
        }
      } catch {
        sessionStorage.removeItem('access_token')
        sessionStorage.removeItem('refresh_token')
        toast({ title: 'Failed to load user profile. Please try again.' })
      }
    },
    onError: (err: any) => {
      const msg = err.response?.data?.detail || err.response?.data?.error?.message || 'Invalid credentials'
      toast({ title: typeof msg === 'string' ? msg : 'Login failed' })
    },
  })

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-orange-100 dark:bg-orange-900/30">
          <Store className="h-6 w-6 text-orange-600 dark:text-orange-400" />
        </div>
        <h1 className="text-2xl font-bold">Restaurant Login</h1>
        <p className="text-sm text-muted-foreground">Manage your restaurant dashboard</p>
      </div>
      <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="space-y-4">
        <div className="space-y-2">
          <label className="text-sm font-medium">Email</label>
          <Input type="email" placeholder="owner@restaurant.com" {...register('email')} />
          {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
        </div>
        <div className="space-y-2">
          <label className="text-sm font-medium">Password</label>
          <Input type="password" placeholder="••••••••" {...register('password')} />
          {errors.password && <p className="text-sm text-destructive">{errors.password.message}</p>}
        </div>
        <Button type="submit" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? 'Signing in...' : 'Sign In'}
        </Button>
      </form>
      <div className="text-center text-sm space-y-1">
        <p className="text-muted-foreground">
          Don't have a restaurant?{' '}
          <Link to="/restaurant/register" className="text-primary hover:underline">Register here</Link>
        </p>
      </div>
      <div className="mt-6 text-center text-sm text-muted-foreground space-x-2">
        <Link to="/super-admin/login" className="hover:text-primary">Super Admin</Link>
        <span>|</span>
        <Link to="/admin/login" className="hover:text-primary">Admin</Link>
        <span>|</span>
        <span className="text-primary font-medium">Restaurant</span>
        <span>|</span>
        <Link to="/driver/login" className="hover:text-primary">Driver</Link>
        <span>|</span>
        <Link to="/customer/login" className="hover:text-primary">Customer</Link>
      </div>
    </div>
  )
}

export default RestaurantLoginPage
