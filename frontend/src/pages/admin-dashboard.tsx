import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { api } from '@/lib/axios'
import { useAuthStore } from '@/store/auth-store'
import { useToast } from '@/components/ui/toast'
import { formatCurrency, timeAgo } from '@/lib/utils'
import {
  Users, TrendingUp, DollarSign, AlertTriangle, ShieldCheck, Search,
  CheckCircle, XCircle, Ban, UserCheck, Store, Bike,
  RefreshCw, Plus, Loader2,
} from 'lucide-react'

function getApiError(err: any): string {
  if (err?.response?.data?.error?.message) return err.response.data.error.message
  if (err?.response?.data?.detail) return err.response.data.detail
  if (typeof err?.response?.data === 'string') return err.response.data
  return 'An error occurred'
}

function formatPhoneForApi(phone: string): string {
  if (!phone) return phone
  const cleaned = phone.replace(/[\s\-()]/g, '')
  if (cleaned.startsWith('+')) return cleaned
  if (cleaned.startsWith('251')) return `+${cleaned}`
  if (cleaned.startsWith('0')) return `+251${cleaned.slice(1)}`
  return cleaned
}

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
  recent_orders: Array<{ id: number; order_number: string; status: string; total: number; created_at: string; restaurant__name: string; customer__email: string }>
  recent_users: Array<{ id: number; email: string; full_name: string; role: string; status: string; is_verified: boolean; created_at: string }>
}

interface UserData {
  id: number
  email: string
  full_name: string
  phone: string
  role: string
  status: string
  is_verified: boolean
  created_at: string
  rider_status?: string
  current_location?: { latitude: number; longitude: number }
  last_location_updated_at?: string | null
  location_is_stale?: boolean
}

interface RestaurantData {
  id: number
  name: string
  status: string
  rating: number
  is_verified: boolean
  owner: number
  created_at: string
}

interface PaymentData {
  id: number
  user: number
  payment_method: string
  status: string
  amount: number
  currency: string
  transaction_id: string
  created_at: string
}

function AdminDashboardPage() {
  const { section } = useParams<{ section?: string }>()
  const navigate = useNavigate()
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const { isSuperAdmin } = useAuthStore()
  const [searchTerm, setSearchTerm] = useState('')
  const [userStatusFilter, setUserStatusFilter] = useState('')
  const [restaurantStatusFilter, setRestaurantStatusFilter] = useState('')
  const [roleFilter, setRoleFilter] = useState('')
  const [showCreateUser, setShowCreateUser] = useState(false)
  const [createForm, setCreateForm] = useState({
    full_name: '', email: '', phone: '', password: '', role: 'CUSTOMER', business_name: '',
  })

  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery({
    queryKey: ['admin-stats'],
    queryFn: async () => {
      const response = await api.get('/analytics/admin/dashboard/stats/')
      return response.data as AdminStats
    },
  })

  const { data: users, isLoading: usersLoading } = useQuery({
    queryKey: ['admin-users', searchTerm, roleFilter, userStatusFilter],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchTerm) params.set('search', searchTerm)
      if (roleFilter) params.set('role', roleFilter)
      if (userStatusFilter) params.set('status', userStatusFilter)
      const response = await api.get(`/accounts/admin/users/?${params.toString()}`)
      return response.data.results || response.data as UserData[]
    },
  })

  const { data: restaurants, isLoading: restaurantsLoading } = useQuery({
    queryKey: ['admin-restaurants', restaurantStatusFilter],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (restaurantStatusFilter) params.set('status', restaurantStatusFilter)
      const response = await api.get(`/restaurants/admin/restaurants/?${params.toString()}`)
      return response.data.results || response.data as RestaurantData[]
    },
  })

  const { data: payments, isLoading: paymentsLoading } = useQuery({
    queryKey: ['admin-payments'],
    queryFn: async () => {
      const response = await api.get('/payments/admin/payments/')
      return response.data.results || response.data as PaymentData[]
    },
  })

  const { data: riders, isLoading: ridersLoading } = useQuery({
    queryKey: ['admin-riders'],
    queryFn: async () => {
      const response = await api.get('/accounts/admin/users/riders/')
      return response.data as UserData[]
    },
    refetchInterval: 5000,
  })

  const suspendUser = useMutation({
    mutationFn: (userId: number) => api.post(`/accounts/admin/users/${userId}/suspend/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'User suspended' })
    },
  })

  const activateUser = useMutation({
    mutationFn: (userId: number) => api.post(`/accounts/admin/users/${userId}/activate/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'User activated' })
    },
  })

  const banUser = useMutation({
    mutationFn: (userId: number) => api.post(`/accounts/admin/users/${userId}/ban/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'User banned' })
    },
  })

  const verifyUser = useMutation({
    mutationFn: (userId: number) => api.post(`/accounts/admin/users/${userId}/verify/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'User verified' })
    },
  })

  const changeUserRole = useMutation({
    mutationFn: ({ userId, role }: { userId: number; role: string }) =>
      api.post(`/accounts/admin/users/${userId}/change_role/`, { role }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      toast({ title: 'User role updated' })
    },
    onError: () => {
      toast({ title: 'Failed to change user role' })
    },
  })

  const createUser = useMutation({
    mutationFn: (data: typeof createForm) => {
      const payload: Record<string, string> = {
        full_name: data.full_name,
        email: data.email,
        phone: data.phone,
        password: data.password,
        role: data.role,
      }
      if (data.role === 'RESTAURANT_OWNER' && data.business_name) {
        payload.business_name = data.business_name
      }
      return api.post('/accounts/admin/users/create-user/', payload)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'User created successfully' })
      setShowCreateUser(false)
      setCreateForm({ full_name: '', email: '', phone: '', password: '', role: 'CUSTOMER', business_name: '' })
    },
    onError: (err: any) => {
      toast({ title: 'Failed to create user', description: getApiError(err) })
    },
  })

  const approveRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/approve/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'Restaurant approved' })
    },
  })

  const rejectRestaurant = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) =>
      api.post(`/restaurants/admin/restaurants/${id}/reject/`, { reason }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'Restaurant rejected' })
    },
  })

  const verifyRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/verify_restaurant/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-restaurants'] })
      toast({ title: 'Restaurant verified' })
    },
  })

  const suspendRestaurant = useMutation({
    mutationFn: (id: number) => api.post(`/restaurants/admin/restaurants/${id}/suspend/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-restaurants'] })
      queryClient.invalidateQueries({ queryKey: ['admin-stats'] })
      toast({ title: 'Restaurant suspended' })
    },
  })

  const getStatusColor = (status: string) => {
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

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold">Admin Dashboard</h1>
          <p className="text-muted-foreground">Platform overview and management</p>
        </div>
        <Button variant="outline" onClick={() => refetchStats()} disabled={statsLoading}>
          <RefreshCw className={`h-4 w-4 mr-2 ${statsLoading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Users</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_users || 0}</p>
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
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_restaurants || 0}</p>
              </div>
              <Store className="h-6 w-6 text-secondary" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Orders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.total_orders || 0}</p>
              </div>
              <TrendingUp className="h-6 w-6 text-green-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Revenue</p>
                <p className="text-2xl font-bold">{stats ? formatCurrency(stats.monthly_revenue) : formatCurrency(0)}</p>
              </div>
              <DollarSign className="h-6 w-6 text-blue-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Riders</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.active_riders || 0}</p>
              </div>
              <Bike className="h-6 w-6 text-orange-500" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Pending</p>
                <p className="text-2xl font-bold">{statsLoading ? '...' : stats?.pending_verifications || 0}</p>
              </div>
              <AlertTriangle className="h-6 w-6 text-red-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-8">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground mb-1">Today</p>
            <p className="text-lg font-bold">{stats?.today_orders || 0} orders</p>
            <p className="text-sm text-green-600">{formatCurrency(stats?.today_revenue || 0)}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground mb-1">This Month</p>
            <p className="text-lg font-bold">{stats?.month_orders || 0} orders</p>
            <p className="text-sm text-green-600">{formatCurrency(stats?.monthly_revenue || 0)}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground mb-1">New Users Today</p>
            <p className="text-lg font-bold">{stats?.new_users_today || 0}</p>
            <p className="text-sm text-muted-foreground">{stats?.total_users || 0} total users</p>
          </CardContent>
        </Card>
      </div>

      <Tabs
        value={section || 'users'}
        onValueChange={(v) => navigate(v === 'users' ? '/admin' : `/admin/${v}`, { replace: true })}
        className="space-y-6"
      >
        <TabsList>
          <TabsTrigger value="users">Users ({stats?.total_users || 0})</TabsTrigger>
          <TabsTrigger value="restaurants">Restaurants ({stats?.total_restaurants || 0})</TabsTrigger>
          <TabsTrigger value="riders">Riders ({stats?.total_riders || 0})</TabsTrigger>
          <TabsTrigger value="payments">Payments</TabsTrigger>
          <TabsTrigger value="orders">Recent Orders</TabsTrigger>
        </TabsList>

        <TabsContent value="users">
          <Card>
            <CardHeader>
              <CardTitle>User Management</CardTitle>
              <div className="flex flex-wrap gap-2 mt-3">
                <div className="relative">
                  <Search className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
                  <Input
                    placeholder="Search users..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-9 w-64"
                  />
                </div>
                <select
                  value={roleFilter}
                  onChange={(e) => setRoleFilter(e.target.value)}
                  className="px-3 py-1 border border-border rounded-md bg-background text-sm"
                >
                  <option value="">All Roles</option>
                  <option value="CUSTOMER">Customer</option>
                  <option value="RESTAURANT_OWNER">Restaurant Owner</option>
                  <option value="DELIVERY_RIDER">Rider</option>
                  <option value="ADMIN">Admin</option>
                  <option value="SUPER_ADMIN">Super Admin</option>
                </select>
                <select
                  value={userStatusFilter}
                  onChange={(e) => setUserStatusFilter(e.target.value)}
                  className="px-3 py-1 border border-border rounded-md bg-background text-sm"
                >
                  <option value="">All Status</option>
                  <option value="ACTIVE">Active</option>
                  <option value="SUSPENDED">Suspended</option>
                  <option value="BANNED">Banned</option>
                </select>
                <Button size="sm" onClick={() => setShowCreateUser(!showCreateUser)}>
                  <Plus className="h-4 w-4 mr-1" />
                  Create User
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              {showCreateUser && (
                <div className="mb-4 p-4 border border-border rounded-xl bg-muted/30">
                  <h4 className="text-sm font-semibold mb-3">Create New User</h4>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                    <div>
                      <label className="text-xs text-muted-foreground">Role *</label>
                      <select
                        value={createForm.role}
                        onChange={(e) => setCreateForm({ ...createForm, role: e.target.value })}
                        className="w-full mt-1 px-3 py-1.5 border border-border rounded-md bg-background text-sm"
                      >
                        <option value="CUSTOMER">Customer</option>
                        <option value="RESTAURANT_OWNER">Restaurant Owner</option>
                        <option value="DELIVERY_RIDER">Rider</option>
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Full Name *</label>
                      <Input
                        value={createForm.full_name}
                        onChange={(e) => setCreateForm({ ...createForm, full_name: e.target.value })}
                        placeholder="John Doe"
                        className="mt-1"
                      />
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Email *</label>
                      <Input
                        type="email"
                        value={createForm.email}
                        onChange={(e) => setCreateForm({ ...createForm, email: e.target.value })}
                        placeholder="john@example.com"
                        className="mt-1"
                      />
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Phone (optional)</label>
                      <Input
                        value={createForm.phone}
                        onChange={(e) => setCreateForm({ ...createForm, phone: e.target.value })}
                        placeholder="+251 911 223 344 or 0911223344"
                        className="mt-1"
                      />
                      <p className="text-xs text-muted-foreground mt-1">Local numbers are auto-converted</p>
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Password *</label>
                      <Input
                        type="password"
                        value={createForm.password}
                        onChange={(e) => setCreateForm({ ...createForm, password: e.target.value })}
                        placeholder="Min 8 characters"
                        className="mt-1"
                      />
                      {createForm.password && createForm.password.length < 8 && (
                        <p className="text-xs text-destructive mt-1">Min 8 characters</p>
                      )}
                    </div>
                    {createForm.role === 'RESTAURANT_OWNER' && (
                      <div>
                        <label className="text-xs text-muted-foreground">Business Name *</label>
                        <Input
                          value={createForm.business_name}
                          onChange={(e) => setCreateForm({ ...createForm, business_name: e.target.value })}
                          placeholder="Restaurant name"
                          className="mt-1"
                        />
                      </div>
                    )}
                  </div>
                  <div className="flex justify-end gap-2 mt-3">
                    <Button size="sm" variant="outline" onClick={() => { setShowCreateUser(false); setCreateForm({ full_name: '', email: '', phone: '', password: '', role: 'CUSTOMER', business_name: '' }) }}>
                      Cancel
                    </Button>
                    <Button
                      size="sm"
                      onClick={() => createUser.mutate({ ...createForm, phone: formatPhoneForApi(createForm.phone) })}
                      disabled={createUser.isPending || !createForm.full_name || !createForm.email || !createForm.password || createForm.password.length < 8}
                    >
                      {createUser.isPending && <Loader2 className="h-4 w-4 mr-1 animate-spin" />}
                      Create
                    </Button>
                  </div>
                </div>
              )}
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {usersLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(users) ? users : []).map((user: UserData) => (
                      <div key={user.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <p className="font-medium truncate">{user.full_name || user.email}</p>
                            <Badge className={`text-xs ${getStatusColor(user.status)}`}>{user.status}</Badge>
                            <Badge variant="outline" className="text-xs">{user.role?.replace(/_/g, ' ')}</Badge>
                            {user.is_verified && <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>}
                          </div>
                          <p className="text-sm text-muted-foreground truncate">{user.email}</p>
                          <p className="text-xs text-muted-foreground">{timeAgo(user.created_at)}</p>
                        </div>
                        <div className="flex gap-1 items-center">
                          {isSuperAdmin() ? (
                          <select
                            value={user.role}
                            onChange={(e) => changeUserRole.mutate({ userId: user.id, role: e.target.value })}
                            disabled={user.role === 'SUPER_ADMIN' || changeUserRole.isPending}
                            className="px-2 py-0.5 border border-border rounded text-xs bg-background max-w-[120px]"
                            title="Change role"
                          >
                            <option value="CUSTOMER">Customer</option>
                            <option value="RESTAURANT_OWNER">Rest. Owner</option>
                            <option value="DELIVERY_RIDER">Rider</option>
                            <option value="ADMIN">Admin</option>
                            {user.role === 'SUPER_ADMIN' && <option value="SUPER_ADMIN">Super Admin</option>}
                          </select>
                          ) : (
                            <span className="px-2 py-0.5 text-xs text-muted-foreground border border-border rounded">{user.role?.replace(/_/g, ' ')}</span>
                          )}
                          {!user.is_verified && (
                            <Button size="sm" variant="outline" onClick={() => verifyUser.mutate(user.id)}>
                              <UserCheck className="h-3 w-3" />
                            </Button>
                          )}
                          {user.status === 'ACTIVE' ? (
                            <Button size="sm" variant="outline" onClick={() => suspendUser.mutate(user.id)}>
                              <Ban className="h-3 w-3" />
                            </Button>
                          ) : (
                            <Button size="sm" variant="outline" onClick={() => activateUser.mutate(user.id)}>
                              <CheckCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {user.status !== 'BANNED' && user.role !== 'SUPER_ADMIN' && (
                            <Button size="sm" variant="destructive" onClick={() => banUser.mutate(user.id)}>
                              <XCircle className="h-3 w-3" />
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
        </TabsContent>

        <TabsContent value="restaurants">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span>Restaurant Management</span>
                <select
                  value={restaurantStatusFilter}
                  onChange={(e) => setRestaurantStatusFilter(e.target.value)}
                  className="px-3 py-1 border border-border rounded-md bg-background text-sm"
                >
                  <option value="">All Status</option>
                  <option value="PENDING">Pending</option>
                  <option value="APPROVED">Approved</option>
                  <option value="REJECTED">Rejected</option>
                  <option value="SUSPENDED">Suspended</option>
                </select>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {restaurantsLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(restaurants) ? restaurants : []).map((rest: RestaurantData) => (
                      <div key={rest.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <p className="font-medium">{rest.name}</p>
                            <Badge className={`text-xs ${getStatusColor(rest.status)}`}>{rest.status}</Badge>
                            {rest.is_verified && <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>}
                          </div>
                          <p className="text-sm text-muted-foreground">Rating: {Number(rest.rating ?? 0).toFixed(1)} | {timeAgo(rest.created_at)}</p>
                        </div>
                        <div className="flex gap-1">
                          {rest.status === 'PENDING' && (
                            <>
                              <Button size="sm" onClick={() => approveRestaurant.mutate(rest.id)}>
                                <CheckCircle className="h-3 w-3" />
                              </Button>
                              <Button size="sm" variant="destructive" onClick={() => rejectRestaurant.mutate({ id: rest.id, reason: '' })}>
                                <XCircle className="h-3 w-3" />
                              </Button>
                            </>
                          )}
                          {!rest.is_verified && rest.status === 'APPROVED' && (
                            <Button size="sm" variant="outline" onClick={() => verifyRestaurant.mutate(rest.id)}>
                              <ShieldCheck className="h-3 w-3" />
                            </Button>
                          )}
                          {rest.status === 'APPROVED' && (
                            <Button size="sm" variant="outline" onClick={() => suspendRestaurant.mutate(rest.id)}>
                              <Ban className="h-3 w-3" />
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

        <TabsContent value="riders">
          <Card>
            <CardHeader>
              <CardTitle>Rider Management</CardTitle>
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
                    {(Array.isArray(riders) ? riders : []).map((rider: UserData) => (
                      <div key={rider.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <p className="font-medium">{rider.full_name || rider.email}</p>
                            <Badge className={`text-xs ${getStatusColor(rider.status)}`}>{rider.status}</Badge>
                            {rider.is_verified && <Badge className="text-xs bg-blue-100 text-blue-700">Verified</Badge>}
                          </div>
                          <p className="text-sm text-muted-foreground">{rider.email}</p>
                          <p className="text-xs text-muted-foreground">
                            {rider.rider_status === 'online' || rider.rider_status === 'on_delivery'
                              ? rider.location_is_stale || rider.current_location?.latitude == null || rider.current_location?.longitude == null
                                ? 'Location not updated'
                                : `Live location: ${rider.current_location.latitude.toFixed(5)}, ${rider.current_location.longitude.toFixed(5)}`
                              : `Location unavailable (${rider.rider_status || 'offline'})`}
                          </p>
                          {rider.last_location_updated_at && (
                            <p className="text-xs text-muted-foreground">
                              Last updated {new Date(rider.last_location_updated_at).toLocaleString()}
                            </p>
                          )}
                          <p className="text-xs text-muted-foreground">{timeAgo(rider.created_at)}</p>
                        </div>
                        <div className="flex gap-1">
                          {!rider.is_verified && (
                            <Button size="sm" onClick={() => verifyUser.mutate(rider.id)}>
                              <CheckCircle className="h-3 w-3" />
                            </Button>
                          )}
                          {rider.status === 'ACTIVE' ? (
                            <Button size="sm" variant="outline" onClick={() => suspendUser.mutate(rider.id)}>
                              <Ban className="h-3 w-3" />
                            </Button>
                          ) : (
                            <Button size="sm" variant="outline" onClick={() => activateUser.mutate(rider.id)}>
                              <CheckCircle className="h-3 w-3" />
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                    {(!Array.isArray(riders) || riders.length === 0) && (
                      <p className="text-center text-muted-foreground py-8">No riders found</p>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="payments">
          <Card>
            <CardHeader>
              <CardTitle>Payment Transactions</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                {paymentsLoading ? (
                  <div className="space-y-3">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <div key={i} className="h-16 bg-muted rounded animate-pulse" />
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {(Array.isArray(payments) ? payments : []).map((pay: PaymentData) => (
                      <div key={pay.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <p className="font-medium">#{pay.transaction_id?.slice(0, 8)}</p>
                            <Badge className={`text-xs ${getStatusColor(pay.status)}`}>{pay.status}</Badge>
                            <Badge variant="outline" className="text-xs">{pay.payment_method}</Badge>
                          </div>
                          <p className="text-sm text-muted-foreground">
                            {formatCurrency(pay.amount)} {pay.currency} | {timeAgo(pay.created_at)}
                          </p>
                        </div>
                      </div>
                    ))}
                    {(!Array.isArray(payments) || payments.length === 0) && (
                      <p className="text-center text-muted-foreground py-8">No payment transactions</p>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="orders">
          <Card>
            <CardHeader>
              <CardTitle>Recent Orders</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="min-h-[300px] max-h-[60vh]">
                <div className="space-y-3">
                  {stats?.recent_orders?.map((order) => (
                    <div key={order.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <p className="font-medium">{order.order_number}</p>
                          <Badge className={`text-xs ${getStatusColor(order.status)}`}>{order.status}</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">
                          {order.restaurant__name} | {order.customer__email}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="font-semibold">{formatCurrency(order.total)}</p>
                        <p className="text-xs text-muted-foreground">{timeAgo(order.created_at)}</p>
                      </div>
                    </div>
                  ))}
                  {(!stats?.recent_orders || stats.recent_orders.length === 0) && (
                    <p className="text-center text-muted-foreground py-8">No recent orders</p>
                  )}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

      </Tabs>
    </div>
  )
}

export default AdminDashboardPage
