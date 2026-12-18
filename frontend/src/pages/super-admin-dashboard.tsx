import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useAuthStore } from '@/store/auth-store'
import { useConfigStore } from '@/store/config-store'
import { formatCurrency, timeAgo } from '@/lib/utils'
import { useToast } from '@/components/ui/toast'
import {
  Users, TrendingUp, DollarSign, AlertTriangle, ShieldCheck, Search,
  CheckCircle, XCircle, Ban, UserCheck, Store, Bike, Clock,
  RefreshCw, Plus, Settings, BarChart3, UserPlus, X, Key,
} from 'lucide-react'

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface AdminStats {
  total_users: number
  customer_count: number
  restaurant_owner_count: number
  rider_count: number
  admin_count: number
  new_users_today: number
  total_restaurants: number
  approved_restaurants: number
  pending_restaurants: number
  total_orders: number
  today_orders: number
  month_orders: number
  total_revenue: number
  monthly_revenue: number
  today_revenue: number
  total_riders: number
  active_riders: number
  pending_rider_verifications: number
  pending_verifications: number
  top_restaurants: Array<{ id: number; name: string; rating: number; review_count: number }>
  recent_orders: Array<{
    id: number
    order_number: string
    status: string
    total: number
    created_at: string
    restaurant__name: string
    customer__email: string
  }>
  recent_users: Array<{
    id: number
    email: string
    full_name: string
    role: string
    status: string
    is_verified: boolean
    created_at: string
  }>
}

interface UserData {
  id: number
  email: string
  full_name: string
  phone: string
  role: string
  status: string
  is_verified: boolean
  department?: string
  created_at: string
}

interface RestaurantData {
  id: number
  name: string
  status: string
  rating: number
  is_verified: boolean
  owner: number
  owner_name?: string
  created_at: string
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function getApiError(err: any): string {
  if (err?.response?.data?.error?.message) return err.response.data.error.message
  if (err?.response?.data?.detail) return err.response.data.detail
  if (typeof err?.response?.data === 'string') return err.response.data
  return 'An error occurred'
}

function getApiFieldErrors(err: any): Record<string, string> {
  const fields: Record<string, string> = {}
  const data = err?.response?.data
  if (!data) return fields
  const msg = data?.error?.message || data?.detail || ''
  if (typeof msg === 'string') {
    msg.split('; ').forEach((part: string) => {
      const colonIdx = part.indexOf(':')
      if (colonIdx > 0) {
        const field = part.slice(0, colonIdx).trim()
        const message = part.slice(colonIdx + 1).trim()
        fields[field] = message
      }
    })
  }
  if (data?.error && typeof data.error === 'object') {
    Object.entries(data.error).forEach(([key, val]) => {
      if (key !== 'code' && key !== 'type' && key !== 'message' && typeof val === 'string') {
        fields[key] = val
      }
    })
  }
  // DRF validation errors: { field: ["msg"] } or { field: "msg" }
  Object.entries(data).forEach(([key, val]) => {
    if (key === 'detail' || key === 'error' || key === 'non_field_errors') return
    if (Array.isArray(val) && val.length > 0 && typeof val[0] === 'string') {
      fields[key] = val[0]
    } else if (typeof val === 'string') {
      fields[key] = val
    }
  })
  return fields
}

function formatPhoneForApi(phone: string): string {
  if (!phone) return phone
  const cleaned = phone.replace(/[\s\-()]/g, '')
  if (cleaned.startsWith('+')) return cleaned
  if (cleaned.startsWith('251')) return `+${cleaned}`
  if (cleaned.startsWith('0')) return `+251${cleaned.slice(1)}`
  return cleaned
}

function getStatusColor(status: string) {
  const map: Record<string, string> = {
    'APPROVED': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    'PENDING': 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400',
    'REJECTED': 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    'SUSPENDED': 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400',
    'ACTIVE': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    'INACTIVE': 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400',
    'AVAILABLE': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    'ON_DELIVERY': 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    'COMPLETED': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    'CANCELLED': 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    'DELIVERED': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
  }
  return map[status] || 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400'
}

function getRoleBadge(role: string) {
  const map: Record<string, string> = {
    'SUPER_ADMIN': 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
    'ADMIN': 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    'RESTAURANT_OWNER': 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400',
    'RESTAURANT_STAFF': 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    'DELIVERY_RIDER': 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
    'CUSTOMER': 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-400',
  }
  return map[role] || 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400'
}

// ---------------------------------------------------------------------------
// Modal component (simple overlay)
// ---------------------------------------------------------------------------

function Modal({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean
  onClose: () => void
  title: string
  children: React.ReactNode
}) {
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="fixed inset-0 bg-black/50" onClick={onClose} />
      <div className="relative bg-background rounded-lg border shadow-lg w-full max-w-md mx-4 max-h-[85vh] overflow-y-auto">
        <div className="flex items-center justify-between p-4 border-b">
          <h2 className="text-lg font-semibold">{title}</h2>
          <Button variant="ghost" size="sm" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        </div>
        <div className="p-4">{children}</div>
      </div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Main Component
// ---------------------------------------------------------------------------

export default function SuperAdminDashboard() {
  const { section } = useParams<{ section?: string }>()
  const navigate = useNavigate()
  const { user, isSuperAdmin } = useAuthStore()
  const { config } = useConfigStore()
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const superAdmin = isSuperAdmin()

  // UI state
  const [userSearch, setUserSearch] = useState('')
  const [userRoleFilter, setUserRoleFilter] = useState('')
  const [userStatusFilter, setUserStatusFilter] = useState('')
  const [restaurantSubTab, setRestaurantSubTab] = useState('PENDING')
  const [showCreateAdmin, setShowCreateAdmin] = useState(false)
  const [showCreateUser, setShowCreateUser] = useState(false)
  const [showRejectModal, setShowRejectModal] = useState(false)
  // The reject dialog is shared by restaurants and customer/driver accounts.
  const [rejectTarget, setRejectTarget] = useState<'restaurant' | 'user'>('restaurant')
  const [rejectReason, setRejectReason] = useState('')
  const [rejectingId, setRejectingId] = useState<number | null>(null)
  const [userFieldErrors, setUserFieldErrors] = useState<Record<string, string>>({})
  const [showResetPassword, setShowResetPassword] = useState(false)
  const [resetPasswordUserId, setResetPasswordUserId] = useState<number | null>(null)
  const [resetPasswordValue, setResetPasswordValue] = useState('')

  // Create admin form state
  const [adminForm, setAdminForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    password: '',
    department: '',
  })

  // Create user form state
  const [userForm, setUserForm] = useState({
    role: 'CUSTOMER' as string,
    full_name: '',
    email: '',
    phone: '',
    password: '',
  })

  // Platform settings form state
  const [settingsForm, setSettingsForm] = useState({
    platform_name: config.platform_name,
    platform_tagline: config.platform_tagline,
    currency: config.currency,
    tax_percentage: config.tax_percentage,
    delivery_fee_base: config.delivery_fee_base,
    free_delivery_threshold: config.free_delivery_threshold,
    express_delivery_fee: config.express_delivery_fee,
  })

  // Keep settings form synced with config
  useEffect(() => {
    if (config.platform_name) {
      setSettingsForm({
        platform_name: config.platform_name,
        platform_tagline: config.platform_tagline,
        currency: config.currency,
        tax_percentage: config.tax_percentage,
        delivery_fee_base: config.delivery_fee_base,
        free_delivery_threshold: config.free_delivery_threshold,
        express_delivery_fee: config.express_delivery_fee,
      })
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [config.platform_name])

  // -------------------------------------------------------------------------
  // Data Queries
  // -------------------------------------------------------------------------

  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery({
    queryKey: ['sa-stats'],
    queryFn: async () => {
      const response = await api.get('/analytics/admin/dashboard/stats/')
      return response.data as AdminStats
    },
  })

  const { data: userStats } = useQuery({
    queryKey: ['sa-user-stats'],
    queryFn: async () => {
      const response = await api.get('/accounts/admin/users/stats/')
      return response.data
    },
  })

  const { data: restaurantStats } = useQuery({
    queryKey: ['sa-restaurant-stats'],
    queryFn: async () => {
      const response = await api.get('/restaurants/admin/restaurants/stats/')
      return response.data
    },
  })

  const { data: admins, isLoading: adminsLoading } = useQuery({
    queryKey: ['sa-admins'],
    queryFn: async () => {
      const response = await api.get('/accounts/admin/users/?role=ADMIN')
      return (response.data.results || response.data) as UserData[]
    },
  })

  const { data: users, isLoading: usersLoading } = useQuery({
    queryKey: ['sa-users', userSearch, userRoleFilter, userStatusFilter],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (userSearch) params.set('search', userSearch)
      if (userRoleFilter) params.set('role', userRoleFilter)
      if (userStatusFilter) params.set('status', userStatusFilter)
      const response = await api.get(`/accounts/admin/users/?${params.toString()}`)
      return (response.data.results || response.data) as UserData[]
    },
  })

  const { data: restaurants, isLoading: restaurantsLoading } = useQuery({
    queryKey: ['sa-restaurants', restaurantSubTab],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (restaurantSubTab !== 'ALL') params.set('status', restaurantSubTab)
      const response = await api.get(`/restaurants/admin/restaurants/?${params.toString()}`)
      return (response.data.results || response.data) as RestaurantData[]
    },
  })

  const { data: riders, isLoading: ridersLoading } = useQuery({
    queryKey: ['sa-riders'],
    queryFn: async () => {
      const response = await api.get('/accounts/admin/users/riders/')
      return response.data as Array<{
        id: number; email: string; phone: string; full_name: string;
        status: string; is_verified: boolean; created_at: string;
        vehicle_type: string; license_number: string; rider_status: string;
        is_available: boolean; total_deliveries: number;
        rating_avg: number; rating_count: number;
        current_location: { latitude: number; longitude: number };
        last_location_updated_at: string | null; location_is_stale: boolean;
      }>
    },
    refetchInterval: 5000,
  })

  // -------------------------------------------------------------------------
  // Mutations
  // -------------------------------------------------------------------------

  const createAdmin = useMutation({
    mutationFn: (data: typeof adminForm) => api.post('/accounts/admin/users/create-admin/', data),
    onSuccess: () => {
      toast({ title: 'Admin created successfully' })
      queryClient.invalidateQueries({ queryKey: ['sa-admins'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
      setShowCreateAdmin(false)
      setAdminForm({ full_name: '', email: '', phone: '', password: '', department: '' })
    },
    onError: (err: any) => {
      toast({ title: 'Failed to create admin', description: getApiError(err) })
    },
  })

  const deactivateAdmin = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/suspend/`),
    onSuccess: () => {
      toast({ title: 'Admin deactivated' })
      queryClient.invalidateQueries({ queryKey: ['sa-admins'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
    onError: () => {
      toast({ title: 'Failed to deactivate admin' })
    },
  })

  const createUser = useMutation({
    mutationFn: (data: typeof userForm) => api.post('/accounts/admin/users/create-user/', data),
    onSuccess: () => {
      toast({ title: 'User created successfully' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
      setShowCreateUser(false)
      setUserForm({ role: 'CUSTOMER', full_name: '', email: '', phone: '', password: '' })
      setUserFieldErrors({})
    },
    onError: (err: any) => {
      const fieldErrors = getApiFieldErrors(err)
      setUserFieldErrors(fieldErrors)
      toast({ title: 'Failed to create user', description: getApiError(err) })
    },
  })

  const verifyUser = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/verify/`),
    onSuccess: () => {
      toast({ title: 'User verified' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
    },
  })

  const suspendUser = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/suspend/`),
    onSuccess: () => {
      toast({ title: 'User suspended' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  const activateUser = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/activate/`),
    onSuccess: () => {
      toast({ title: 'User activated' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  // Customers and drivers register as PENDING; the super admin approves or rejects them.
  const approveUser = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/approve/`),
    onSuccess: () => {
      toast({ title: 'Account approved', description: 'The user can now sign in.' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-riders'] })
      queryClient.invalidateQueries({ queryKey: ['sa-user-stats'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
    onError: (err: any) => {
      toast({ title: 'Failed to approve account', description: getApiError(err) })
    },
  })

  const rejectUser = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) =>
      api.post(`/accounts/admin/users/${id}/reject/`, { reason }),
    onSuccess: () => {
      toast({ title: 'Account rejected' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-riders'] })
      queryClient.invalidateQueries({ queryKey: ['sa-user-stats'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
      setShowRejectModal(false)
      setRejectReason('')
      setRejectingId(null)
    },
    onError: (err: any) => {
      toast({ title: 'Failed to reject account', description: getApiError(err) })
    },
  })

  const openRejectDialog = (target: 'restaurant' | 'user', id: number) => {
    setRejectTarget(target)
    setRejectingId(id)
    setRejectReason('')
    setShowRejectModal(true)
  }

  const banUser = useMutation({
    mutationFn: (id: number) => api.post(`/accounts/admin/users/${id}/ban/`),
    onSuccess: () => {
      toast({ title: 'User banned' })
      queryClient.invalidateQueries({ queryKey: ['sa-users'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  const resetPassword = useMutation({
    mutationFn: ({ id, new_password }: { id: number; new_password: string }) =>
      api.post(`/accounts/admin/users/${id}/reset-password/`, { new_password }),
    onSuccess: () => {
      toast({ title: 'Password reset successfully' })
      setShowResetPassword(false)
      setResetPasswordUserId(null)
      setResetPasswordValue('')
    },
    onError: (err: any) => {
      toast({ title: 'Failed to reset password', description: getApiError(err) })
    },
  })

  const approveRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/approve/`),
    onSuccess: () => {
      toast({ title: 'Restaurant approved' })
      queryClient.invalidateQueries({ queryKey: ['sa-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  const rejectRestaurant = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) =>
      api.post(`/restaurants/admin/restaurants/${id}/reject/`, { reason }),
    onSuccess: () => {
      toast({ title: 'Restaurant rejected' })
      queryClient.invalidateQueries({ queryKey: ['sa-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
      setShowRejectModal(false)
      setRejectReason('')
      setRejectingId(null)
    },
  })

  const verifyRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/verify_restaurant/`),
    onSuccess: () => {
      toast({ title: 'Restaurant verified' })
      queryClient.invalidateQueries({ queryKey: ['sa-restaurants'] })
    },
  })

  const suspendRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/suspend/`),
    onSuccess: () => {
      toast({ title: 'Restaurant suspended' })
      queryClient.invalidateQueries({ queryKey: ['sa-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  const activateRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/activate/`),
    onSuccess: () => {
      toast({ title: 'Restaurant activated' })
      queryClient.invalidateQueries({ queryKey: ['sa-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['sa-stats'] })
    },
  })

  const updateSettings = useMutation({
    mutationFn: (data: typeof settingsForm) => {
      const payload: Record<string, any> = {
        PLATFORM_NAME: data.platform_name,
        PLATFORM_TAGLINE: data.platform_tagline,
        PLATFORM_CURRENCY: data.currency,
        TAX_PERCENTAGE: data.tax_percentage,
        DELIVERY_FEE_BASE: data.delivery_fee_base,
        FREE_DELIVERY_THRESHOLD: data.free_delivery_threshold,
        EXPRESS_DELIVERY_FEE: data.express_delivery_fee,
      }
      return api.patch('/analytics/platform/config/update/', payload)
    },
    onSuccess: () => {
      toast({ title: 'Platform settings updated' })
      useConfigStore.setState({ isLoaded: false })
    },
    onError: (err: any) => {
      toast({ title: 'Failed to update settings', description: getApiError(err) })
    },
  })

  // -------------------------------------------------------------------------
  // Render
  // -------------------------------------------------------------------------

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold">Super Admin Dashboard</h1>
          <p className="text-muted-foreground">
            Welcome back, {user?.full_name || user?.email}
          </p>
        </div>
        <Button variant="outline" onClick={() => refetchStats()} disabled={statsLoading}>
          <RefreshCw className={`h-4 w-4 mr-2 ${statsLoading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* ----------------------------------------------------------------- */}
      {/* Overview Stats                                                     */}
      {/* ----------------------------------------------------------------- */}

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Total Users</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_users ?? userStats?.total ?? 0}</p>
              </div>
              <Users className="h-6 w-6 text-primary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Restaurants</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_restaurants ?? restaurantStats?.total ?? 0}</p>
              </div>
              <Store className="h-6 w-6 text-secondary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Active Orders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_orders ?? 0}</p>
              </div>
              <TrendingUp className="h-6 w-6 text-green-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Total Revenue</p>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : formatCurrency(stats?.total_revenue ?? 0)}
                </p>
              </div>
              <DollarSign className="h-6 w-6 text-blue-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Active Riders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.active_riders ?? 0}</p>
              </div>
              <Bike className="h-6 w-6 text-orange-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Pending Approvals</p>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : stats?.pending_verifications ?? 0}
                </p>
              </div>
              <AlertTriangle className="h-6 w-6 text-red-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* ----------------------------------------------------------------- */}
      {/* Tabbed Sections                                                    */}
      {/* ----------------------------------------------------------------- */}

      <Tabs
        value={section || 'users'}
        onValueChange={(v) => navigate(v === 'users' ? '/super-admin' : `/super-admin/${v}`, { replace: true })}
        className="space-y-6"
      >
        <TabsList>
          {superAdmin && <TabsTrigger value="admins">Admin Management</TabsTrigger>}
          <TabsTrigger value="users">User Management</TabsTrigger>
          <TabsTrigger value="drivers">Drivers</TabsTrigger>
          <TabsTrigger value="restaurants">Restaurant Management</TabsTrigger>
          {superAdmin && <TabsTrigger value="settings">Platform Settings</TabsTrigger>}
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>

        {/* ================================================================ */}
        {/* ADMIN MANAGEMENT TAB (SUPER_ADMIN ONLY)                          */}
        {/* ================================================================ */}

        {superAdmin && (
          <TabsContent value="admins">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Admin Management</span>
                  <Button size="sm" onClick={() => setShowCreateAdmin(true)}>
                    <UserPlus className="h-4 w-4 mr-2" />
                    Create Admin
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="min-h-[300px] max-h-[60vh]">
                  {adminsLoading ? (
                    <div className="space-y-3">
                      {Array.from({ length: 5 }).map((_, i) => (
                        <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                      ))}
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {(Array.isArray(admins) ? admins : []).map((admin) => (
                        <div key={admin.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <p className="font-medium truncate">{admin.full_name || admin.email}</p>
                              <Badge className={`text-xs ${getStatusColor(admin.status)}`}>{admin.status}</Badge>
                              {admin.department && (
                                <Badge variant="outline" className="text-xs">{admin.department}</Badge>
                              )}
                            </div>
                            <p className="text-sm text-muted-foreground truncate">{admin.email}</p>
                            <p className="text-xs text-muted-foreground">Created {timeAgo(admin.created_at)}</p>
                          </div>
                          <div className="flex gap-1">
                            {admin.status === 'ACTIVE' && admin.role !== 'SUPER_ADMIN' && (
                              <Button
                                size="sm"
                                variant="destructive"
                                onClick={() => deactivateAdmin.mutate(admin.id)}
                              >
                                Deactivate
                              </Button>
                            )}
                          </div>
                        </div>
                      ))}
                      {(!Array.isArray(admins) || admins.length === 0) && (
                        <p className="text-center text-muted-foreground py-8">No admins found</p>
                      )}
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>

            {/* Create Admin Modal */}
            <Modal open={showCreateAdmin} onClose={() => { setShowCreateAdmin(false); setAdminForm({ full_name: '', email: '', phone: '', password: '', department: '' }) }} title="Create Admin">
              <div className="space-y-4">
                <div>
                  <Label className="text-sm font-medium">Full Name *</Label>
                  <Input
                    value={adminForm.full_name}
                    onChange={(e) => setAdminForm({ ...adminForm, full_name: e.target.value })}
                    placeholder="Enter full name"
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label className="text-sm font-medium">Email *</Label>
                  <Input
                    type="email"
                    value={adminForm.email}
                    onChange={(e) => setAdminForm({ ...adminForm, email: e.target.value })}
                    placeholder="admin@example.com"
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label className="text-sm font-medium">Phone (optional)</Label>
                  <Input
                    value={adminForm.phone}
                    onChange={(e) => setAdminForm({ ...adminForm, phone: e.target.value })}
                    placeholder="+251 911 223 344 or 0911223344"
                    className="mt-1"
                  />
                  <p className="text-xs text-muted-foreground mt-1">Local numbers (0911...) are auto-converted</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Password *</Label>
                  <Input
                    type="password"
                    value={adminForm.password}
                    onChange={(e) => setAdminForm({ ...adminForm, password: e.target.value })}
                    placeholder="Minimum 8 characters"
                    className="mt-1"
                  />
                  {adminForm.password && adminForm.password.length < 8 && (
                    <p className="text-xs text-destructive mt-1">Password must be at least 8 characters</p>
                  )}
                </div>
                <div>
                  <Label className="text-sm font-medium">Department</Label>
                  <Input
                    value={adminForm.department}
                    onChange={(e) => setAdminForm({ ...adminForm, department: e.target.value })}
                    placeholder="e.g. Operations, Support"
                    className="mt-1"
                  />
                </div>
                <div className="flex gap-3 pt-2">
                  <Button
                    variant="outline"
                    className="flex-1"
                    onClick={() => { setShowCreateAdmin(false); setAdminForm({ full_name: '', email: '', phone: '', password: '', department: '' }) }}
                  >
                    Cancel
                  </Button>
                  <Button
                    className="flex-1"
                    onClick={() => createAdmin.mutate({ ...adminForm, phone: formatPhoneForApi(adminForm.phone) })}
                    disabled={createAdmin.isPending || !adminForm.email || !adminForm.password || !adminForm.full_name || adminForm.password.length < 8}
                  >
                    {createAdmin.isPending ? 'Creating...' : 'Create Admin'}
                  </Button>
                </div>
              </div>
          </Modal>

          {/* Reset Password Modal */}
          <Modal open={showResetPassword} onClose={() => { setShowResetPassword(false); setResetPasswordUserId(null); setResetPasswordValue('') }} title="Reset Password">
            <div className="space-y-4">
              <p className="text-sm text-muted-foreground">Enter a new password for this user. They will be required to change it on next login.</p>
              <div>
                <Label className="text-sm font-medium">New Password *</Label>
                <Input
                  type="password"
                  value={resetPasswordValue}
                  onChange={(e) => setResetPasswordValue(e.target.value)}
                  placeholder="Minimum 8 characters"
                  className="mt-1"
                />
                {resetPasswordValue && resetPasswordValue.length < 8 && (
                  <p className="text-xs text-destructive mt-1">Password must be at least 8 characters</p>
                )}
              </div>
              <div className="flex gap-3 pt-2">
                <Button
                  variant="outline"
                  className="flex-1"
                  onClick={() => { setShowResetPassword(false); setResetPasswordUserId(null); setResetPasswordValue('') }}
                >
                  Cancel
                </Button>
                <Button
                  className="flex-1"
                  onClick={() => {
                    if (resetPasswordUserId) {
                      resetPassword.mutate({ id: resetPasswordUserId, new_password: resetPasswordValue })
                    }
                  }}
                  disabled={resetPassword.isPending || !resetPasswordValue || resetPasswordValue.length < 8}
                >
                  {resetPassword.isPending ? 'Resetting...' : 'Reset Password'}
                </Button>
              </div>
            </div>
          </Modal>
        </TabsContent>
        )}

        {/* ================================================================ */}
        {/* USER MANAGEMENT TAB                                              */}
        {/* ================================================================ */}

        <TabsContent value="users">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-3">
                  User Management
                  {(userStats as { pending?: number } | undefined)?.pending ? (
                    <Badge
                      className={`cursor-pointer ${getStatusColor('PENDING')}`}
                      title="Accounts waiting for your approval"
                      onClick={() => setUserStatusFilter('PENDING')}
                    >
                      {(userStats as { pending: number }).pending} waiting for approval
                    </Badge>
                  ) : null}
                </span>
                <Button size="sm" onClick={() => setShowCreateUser(true)}>
                  <Plus className="h-4 w-4 mr-2" />
                  Create User
                </Button>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {/* Filters */}
              <div className="flex flex-wrap gap-3 mb-4">
                <div className="relative flex-1 min-w-[200px]">
                  <Search className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
                  <Input
                    placeholder="Search users..."
                    value={userSearch}
                    onChange={(e) => setUserSearch(e.target.value)}
                    className="pl-9"
                  />
                </div>
                <select
                  value={userRoleFilter}
                  onChange={(e) => setUserRoleFilter(e.target.value)}
                  className="px-3 py-2 border border-border rounded-md bg-background text-sm"
                >
                  <option value="">All Roles</option>
                  <option value="CUSTOMER">Customer</option>
                  <option value="RESTAURANT_OWNER">Restaurant Owner</option>
                  <option value="DELIVERY_RIDER">Rider</option>
                  <option value="ADMIN">Admin</option>
                  <option value="STAFF">Staff</option>
                </select>
                <select
                  value={userStatusFilter}
                  onChange={(e) => setUserStatusFilter(e.target.value)}
                  className="px-3 py-2 border border-border rounded-md bg-background text-sm"
                >
                  <option value="">All Status</option>
                  <option value="PENDING">Pending approval</option>
                  <option value="ACTIVE">Active</option>
                  <option value="SUSPENDED">Suspended</option>
                  <option value="BANNED">Banned</option>
                  <option value="REJECTED">Rejected</option>
                </select>
              </div>

              {/* Table */}
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {usersLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(users) ? users : []).map((u) => (
                      <div key={u.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
                            <p className="font-medium truncate">{u.full_name || u.email}</p>
                            <Badge className={`text-xs ${getStatusColor(u.status)}`}>{u.status}</Badge>
                            <Badge className={`text-xs ${getRoleBadge(u.role)}`}>
                              {u.role?.replace(/_/g, ' ')}
                            </Badge>
                            {u.is_verified && (
                              <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>
                            )}
                          </div>
                          <p className="text-sm text-muted-foreground truncate">{u.email}</p>
                          {u.phone && <p className="text-xs text-muted-foreground">{u.phone}</p>}
                          <p className="text-xs text-muted-foreground">{timeAgo(u.created_at)}</p>
                        </div>
                        <div className="flex gap-1 flex-shrink-0 ml-2">
                          {!u.is_verified && u.status !== 'PENDING' && (
                            <Button
                              size="sm"
                              variant="outline"
                              title="Verify"
                              onClick={() => verifyUser.mutate(u.id)}
                            >
                              <UserCheck className="h-3 w-3" />
                            </Button>
                          )}
                          {u.status === 'PENDING' ? (
                            <>
                              {superAdmin && (
                                <Button size="sm" title="Approve account" onClick={() => approveUser.mutate(u.id)}>
                                  <CheckCircle className="h-3 w-3" />
                                </Button>
                              )}
                              {superAdmin && (
                                <Button size="sm" variant="destructive" title="Reject account" onClick={() => openRejectDialog('user', u.id)}>
                                  <XCircle className="h-3 w-3" />
                                </Button>
                              )}
                            </>
                          ) : u.status === 'ACTIVE' ? (
                            <Button
                              size="sm"
                              variant="outline"
                              title="Suspend"
                              onClick={() => suspendUser.mutate(u.id)}
                            >
                              <Ban className="h-3 w-3" />
                            </Button>
                          ) : (
                            <Button
                              size="sm"
                              variant="outline"
                              title={u.status === 'REJECTED' ? 'Approve account' : 'Activate'}
                              onClick={() => (u.status === 'REJECTED' ? approveUser : activateUser).mutate(u.id)}
                            >
                              <CheckCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {u.status !== 'BANNED' && u.status !== 'PENDING' && u.role !== 'SUPER_ADMIN' && (
                            <Button
                              size="sm"
                              variant="destructive"
                              title="Ban"
                              onClick={() => banUser.mutate(u.id)}
                            >
                              <XCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {superAdmin && u.role !== 'SUPER_ADMIN' && (
                            <Button
                              size="sm"
                              variant="outline"
                              title="Reset Password"
                              onClick={() => { setResetPasswordUserId(u.id); setResetPasswordValue(''); setShowResetPassword(true) }}
                            >
                              <Key className="h-3 w-3" />
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                    {(!Array.isArray(users) || users.length === 0) && (
                      <p className="text-center text-muted-foreground py-8">No users found</p>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>

          {/* Create User Modal */}
          <Modal open={showCreateUser} onClose={() => { setShowCreateUser(false); setUserFieldErrors({}); setUserForm({ role: 'CUSTOMER', full_name: '', email: '', phone: '', password: '' }) }} title="Create User">
            <div className="space-y-4">
              <div>
                <Label className="text-sm font-medium">Role *</Label>
                <select
                  value={userForm.role}
                  onChange={(e) => setUserForm({ ...userForm, role: e.target.value })}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-md bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="CUSTOMER">Customer</option>
                  <option value="DELIVERY_RIDER">Delivery Rider</option>
                  <option value="RESTAURANT_OWNER">Restaurant Owner</option>
                </select>
              </div>
              <div>
                <Label className="text-sm font-medium">Full Name *</Label>
                <Input
                  value={userForm.full_name}
                  onChange={(e) => { setUserForm({ ...userForm, full_name: e.target.value }); setUserFieldErrors(prev => ({ ...prev, full_name: '' })) }}
                  placeholder="Enter full name"
                  className={userFieldErrors.full_name ? 'border-destructive mt-1' : 'mt-1'}
                />
                {userFieldErrors.full_name && <p className="text-xs text-destructive mt-1">{userFieldErrors.full_name}</p>}
              </div>
              <div>
                <Label className="text-sm font-medium">Email *</Label>
                <Input
                  type="email"
                  value={userForm.email}
                  onChange={(e) => { setUserForm({ ...userForm, email: e.target.value }); setUserFieldErrors(prev => ({ ...prev, email: '' })) }}
                  placeholder="user@example.com"
                  className={userFieldErrors.email ? 'border-destructive mt-1' : 'mt-1'}
                />
                {userFieldErrors.email && <p className="text-xs text-destructive mt-1">{userFieldErrors.email}</p>}
              </div>
              <div>
                <Label className="text-sm font-medium">Phone (optional)</Label>
                <Input
                  value={userForm.phone}
                  onChange={(e) => { setUserForm({ ...userForm, phone: e.target.value }); setUserFieldErrors(prev => ({ ...prev, phone: '' })) }}
                  placeholder="+251 911 223 344 or 0911223344"
                  className={userFieldErrors.phone ? 'border-destructive mt-1' : 'mt-1'}
                />
                {userFieldErrors.phone && <p className="text-xs text-destructive mt-1">{userFieldErrors.phone}</p>}
                <p className="text-xs text-muted-foreground mt-1">Local numbers (0911...) are auto-converted</p>
              </div>
              <div>
                <Label className="text-sm font-medium">Password *</Label>
                <Input
                  type="password"
                  value={userForm.password}
                  onChange={(e) => setUserForm({ ...userForm, password: e.target.value })}
                  placeholder="Minimum 8 characters"
                  className="mt-1"
                />
                {userForm.password && userForm.password.length < 8 && (
                  <p className="text-xs text-destructive mt-1">Password must be at least 8 characters</p>
                )}
              </div>
              <div className="flex gap-3 pt-2">
                <Button
                  variant="outline"
                  className="flex-1"
                  onClick={() => { setShowCreateUser(false); setUserFieldErrors({}); setUserForm({ role: 'CUSTOMER', full_name: '', email: '', phone: '', password: '' }) }}
                >
                  Cancel
                </Button>
                <Button
                  className="flex-1"
                  onClick={() => createUser.mutate({ ...userForm, phone: formatPhoneForApi(userForm.phone) })}
                  disabled={createUser.isPending || !userForm.email || !userForm.password || !userForm.full_name || userForm.password.length < 8}
                >
                  {createUser.isPending ? 'Creating...' : 'Create User'}
                </Button>
              </div>
            </div>
          </Modal>
        </TabsContent>

        {/* ================================================================ */}
        {/* DRIVERS TAB                                                      */}
        {/* ================================================================ */}

        <TabsContent value="drivers">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bike className="h-5 w-5" />
                Driver Management
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {ridersLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(riders) ? riders : []).map((r) => (
                      <div key={r.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
                            <p className="font-medium truncate">{r.full_name || r.email}</p>
                            <Badge className={`text-xs ${getStatusColor(r.status)}`}>{r.status}</Badge>
                            {r.is_verified && (
                              <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>
                            )}
                            <Badge className="text-xs bg-green-100 text-green-700">{r.rider_status}</Badge>
                          </div>
                          <p className="text-sm text-muted-foreground truncate">{r.email}</p>
                          {r.phone && <p className="text-xs text-muted-foreground">{r.phone}</p>}
                          <p className="text-xs text-muted-foreground">
                            {r.rider_status === 'online' || r.rider_status === 'on_delivery'
                              ? r.location_is_stale || r.current_location?.latitude == null || r.current_location?.longitude == null
                                ? 'Location not updated'
                                : `Live location: ${r.current_location.latitude.toFixed(5)}, ${r.current_location.longitude.toFixed(5)}`
                              : `Location unavailable (${r.rider_status || 'offline'})`}
                          </p>
                          {r.last_location_updated_at && (
                            <p className="text-xs text-muted-foreground">
                              Last updated {new Date(r.last_location_updated_at).toLocaleString()}
                            </p>
                          )}
                          <div className="flex items-center gap-4 mt-1">
                            {r.vehicle_type && <p className="text-xs text-muted-foreground">Vehicle: {r.vehicle_type}</p>}
                            {r.license_number && <p className="text-xs text-muted-foreground">License: {r.license_number}</p>}
                            <p className="text-xs text-muted-foreground">{r.total_deliveries} deliveries</p>
                            <p className="text-xs text-muted-foreground">{Number(r.rating_avg).toFixed(1)} ★ ({r.rating_count})</p>
                          </div>
                          <p className="text-xs text-muted-foreground">{timeAgo(r.created_at)}</p>
                        </div>
                        <div className="flex gap-1 flex-shrink-0 ml-2">
                          {r.status === 'PENDING' ? (
                            <>
                              {superAdmin && (
                                <Button size="sm" title="Approve driver" onClick={() => approveUser.mutate(r.id)}>
                                  <CheckCircle className="h-3 w-3" />
                                </Button>
                              )}
                              {superAdmin && (
                                <Button size="sm" variant="destructive" title="Reject driver" onClick={() => openRejectDialog('user', r.id)}>
                                  <XCircle className="h-3 w-3" />
                                </Button>
                              )}
                            </>
                          ) : r.status === 'ACTIVE' ? (
                            <Button
                              size="sm"
                              variant="outline"
                              title="Suspend"
                              onClick={() => suspendUser.mutate(r.id)}
                            >
                              <Ban className="h-3 w-3" />
                            </Button>
                          ) : (
                            <Button
                              size="sm"
                              variant="outline"
                              title={r.status === 'REJECTED' ? 'Approve driver' : 'Activate'}
                              onClick={() => (r.status === 'REJECTED' ? approveUser : activateUser).mutate(r.id)}
                            >
                              <CheckCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {r.status !== 'BANNED' && r.status !== 'PENDING' && (
                            <Button
                              size="sm"
                              variant="destructive"
                              title="Ban"
                              onClick={() => banUser.mutate(r.id)}
                            >
                              <XCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {superAdmin && (
                            <Button
                              size="sm"
                              variant="outline"
                              title="Reset Password"
                              onClick={() => { setResetPasswordUserId(r.id); setResetPasswordValue(''); setShowResetPassword(true) }}
                            >
                              <Key className="h-3 w-3" />
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                    {(!Array.isArray(riders) || riders.length === 0) && (
                      <p className="text-center text-muted-foreground py-8">No drivers found</p>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* ================================================================ */}
        {/* RESTAURANT MANAGEMENT TAB                                        */}
        {/* ================================================================ */}

        <TabsContent value="restaurants">
          <Card>
            <CardHeader>
              <CardTitle>Restaurant Management</CardTitle>
            </CardHeader>
            <CardContent>
              {/* Sub-tabs */}
              <div className="flex gap-2 mb-4">
                {(['PENDING', 'APPROVED', 'SUSPENDED', 'ALL'] as const).map((tab) => (
                  <Button
                    key={tab}
                    size="sm"
                    variant={restaurantSubTab === tab ? 'default' : 'outline'}
                    onClick={() => setRestaurantSubTab(tab)}
                  >
                    {tab === 'ALL' ? 'All' : tab.charAt(0) + tab.slice(1).toLowerCase()}
                  </Button>
                ))}
              </div>

              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {restaurantsLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(restaurants) ? restaurants : []).map((rest) => (
                      <div key={rest.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
                            <p className="font-medium">{rest.name}</p>
                            <Badge className={`text-xs ${getStatusColor(rest.status)}`}>{rest.status}</Badge>
                            {rest.is_verified && (
                              <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>
                            )}
                          </div>
                          {rest.owner_name && (
                            <p className="text-sm text-muted-foreground">Owner: {rest.owner_name}</p>
                          )}
                          <p className="text-sm text-muted-foreground">
                            Rating: {Number(rest.rating ?? 0).toFixed(1)} | {timeAgo(rest.created_at)}
                          </p>
                        </div>
                        <div className="flex gap-1 flex-shrink-0 ml-2">
                          {rest.status === 'PENDING' && (
                            <>
                              <Button
                                size="sm"
                                title="Approve"
                                onClick={() => approveRestaurant.mutate(rest.id)}
                              >
                                <CheckCircle className="h-3 w-3 mr-1" />
                                Approve
                              </Button>
                              <Button
                                size="sm"
                                variant="destructive"
                                title="Reject"
                                onClick={() => openRejectDialog('restaurant', rest.id)}
                              >
                                <XCircle className="h-3 w-3 mr-1" />
                                Reject
                              </Button>
                            </>
                          )}
                          {rest.status === 'APPROVED' && (
                            <>
                              {!rest.is_verified && (
                                <Button
                                  size="sm"
                                  variant="outline"
                                  title="Verify"
                                  onClick={() => verifyRestaurant.mutate(rest.id)}
                                >
                                  <ShieldCheck className="h-3 w-3" />
                                </Button>
                              )}
                              <Button
                                size="sm"
                                variant="outline"
                                title="Suspend"
                                onClick={() => suspendRestaurant.mutate(rest.id)}
                              >
                                <Ban className="h-3 w-3" />
                              </Button>
                            </>
                          )}
                          {rest.status === 'SUSPENDED' && (
                            <Button
                              size="sm"
                              title="Activate"
                              onClick={() => activateRestaurant.mutate(rest.id)}
                            >
                              <CheckCircle className="h-3 w-3 mr-1" />
                              Activate
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                    {(!Array.isArray(restaurants) || restaurants.length === 0) && (
                      <p className="text-center text-muted-foreground py-8">No restaurants found</p>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* ================================================================ */}
        {/* PLATFORM SETTINGS TAB (SUPER_ADMIN ONLY)                         */}
        {/* ================================================================ */}

        {superAdmin && (
          <TabsContent value="settings">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Settings className="h-5 w-5" />
                  Platform Settings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <Label>Platform Name</Label>
                    <Input
                      value={settingsForm.platform_name}
                      onChange={(e) => setSettingsForm({ ...settingsForm, platform_name: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Tagline</Label>
                    <Input
                      value={settingsForm.platform_tagline}
                      onChange={(e) => setSettingsForm({ ...settingsForm, platform_tagline: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Default Currency</Label>
                    <Input
                      value={settingsForm.currency}
                      onChange={(e) => setSettingsForm({ ...settingsForm, currency: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Tax Rate (%)</Label>
                    <Input
                      type="number"
                      step="0.1"
                      value={settingsForm.tax_percentage}
                      onChange={(e) =>
                        setSettingsForm({ ...settingsForm, tax_percentage: parseFloat(e.target.value) || 0 })
                      }
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Delivery Fee</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={settingsForm.delivery_fee_base}
                      onChange={(e) =>
                        setSettingsForm({ ...settingsForm, delivery_fee_base: parseFloat(e.target.value) || 0 })
                      }
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Free Delivery Threshold</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={settingsForm.free_delivery_threshold}
                      onChange={(e) =>
                        setSettingsForm({
                          ...settingsForm,
                          free_delivery_threshold: parseFloat(e.target.value) || 0,
                        })
                      }
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Express Delivery Fee</Label>
                    <Input
                      type="number"
                      step="0.01"
                      value={settingsForm.express_delivery_fee}
                      onChange={(e) =>
                        setSettingsForm({ ...settingsForm, express_delivery_fee: parseFloat(e.target.value) || 0 })
                      }
                    />
                  </div>
                </div>
                <div className="mt-6">
                  <Button
                    onClick={() => updateSettings.mutate(settingsForm)}
                    disabled={updateSettings.isPending}
                  >
                    {updateSettings.isPending ? 'Saving...' : 'Save Settings'}
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        )}

        {/* ================================================================ */}
        {/* ANALYTICS TAB                                                    */}
        {/* ================================================================ */}

        <TabsContent value="analytics">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                    <BarChart3 className="h-5 w-5 text-blue-600 dark:text-blue-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Total Orders</p>
                    <p className="text-2xl font-bold">{stats?.total_orders ?? 0}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-green-100 dark:bg-green-900/30 rounded-lg">
                    <DollarSign className="h-5 w-5 text-green-600 dark:text-green-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Total Revenue</p>
                    <p className="text-2xl font-bold">{formatCurrency(stats?.total_revenue ?? 0)}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-purple-100 dark:bg-purple-900/30 rounded-lg">
                    <Users className="h-5 w-5 text-purple-600 dark:text-purple-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">New Users Today</p>
                    <p className="text-2xl font-bold">{stats?.new_users_today ?? 0}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-orange-100 dark:bg-orange-900/30 rounded-lg">
                    <Clock className="h-5 w-5 text-orange-600 dark:text-orange-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Orders Today</p>
                    <p className="text-2xl font-bold">{stats?.today_orders ?? 0}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-teal-100 dark:bg-teal-900/30 rounded-lg">
                    <TrendingUp className="h-5 w-5 text-teal-600 dark:text-teal-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Orders This Week</p>
                    <p className="text-2xl font-bold">{stats?.month_orders ?? 0}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-yellow-100 dark:bg-yellow-900/30 rounded-lg">
                    <DollarSign className="h-5 w-5 text-yellow-600 dark:text-yellow-400" />
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Today's Revenue</p>
                    <p className="text-2xl font-bold">{formatCurrency(stats?.today_revenue ?? 0)}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* User breakdown */}
          <Card className="mt-4">
            <CardHeader>
              <CardTitle>User Breakdown</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-3xl font-bold">{stats?.customer_count ?? 0}</p>
                  <p className="text-sm text-muted-foreground mt-1">Customers</p>
                </div>
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-3xl font-bold">{stats?.restaurant_owner_count ?? 0}</p>
                  <p className="text-sm text-muted-foreground mt-1">Restaurant Owners</p>
                </div>
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-3xl font-bold">{stats?.rider_count ?? 0}</p>
                  <p className="text-sm text-muted-foreground mt-1">Riders</p>
                </div>
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-3xl font-bold">{stats?.admin_count ?? 0}</p>
                  <p className="text-sm text-muted-foreground mt-1">Admins</p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Top Restaurants */}
          {stats?.top_restaurants && stats.top_restaurants.length > 0 && (
            <Card className="mt-4">
              <CardHeader>
                <CardTitle>Top Restaurants</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {stats.top_restaurants.map((r, i) => (
                    <div key={r.id} className="flex items-center justify-between p-3 border rounded-lg">
                      <div className="flex items-center gap-3">
                        <span className="text-lg font-bold text-muted-foreground w-6">{i + 1}</span>
                        <div>
                          <p className="font-medium">{r.name}</p>
                          <p className="text-sm text-muted-foreground">{r.review_count} reviews</p>
                        </div>
                      </div>
                      <Badge variant="outline">{Number(r.rating ?? 0).toFixed(1)} ★</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      {/* Reject dialog, shared by restaurants and by customer/driver accounts */}
      <Modal
        open={showRejectModal}
        onClose={() => {
          setShowRejectModal(false)
          setRejectReason('')
          setRejectingId(null)
        }}
        title={rejectTarget === 'user' ? 'Reject Account' : 'Reject Restaurant'}
      >
        <div className="space-y-4">
          <div>
            <Label>Rejection Reason{rejectTarget === 'user' ? ' (optional)' : ''}</Label>
            <Textarea
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="Enter reason for rejection..."
              rows={4}
            />
          </div>
          <Button
            className="w-full"
            variant="destructive"
            onClick={() => {
              if (rejectingId) {
                if (rejectTarget === 'user') rejectUser.mutate({ id: rejectingId, reason: rejectReason })
                else rejectRestaurant.mutate({ id: rejectingId, reason: rejectReason })
              }
            }}
            disabled={
              rejectTarget === 'user'
                ? rejectUser.isPending
                : rejectRestaurant.isPending || !rejectReason.trim()
            }
          >
            {(rejectTarget === 'user' ? rejectUser.isPending : rejectRestaurant.isPending)
              ? 'Rejecting...'
              : rejectTarget === 'user' ? 'Reject Account' : 'Reject Restaurant'}
          </Button>
        </div>
      </Modal>
    </div>
  )
}
