import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Separator } from '@/components/ui/separator'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { formatCurrency } from '@/lib/utils'
import {
  Package, DollarSign, Star, Clock, UtensilsCrossed, Plus, Pencil, Trash2,
  CheckCircle, XCircle, ChefHat, Store, ToggleLeft, ToggleRight,
  ImagePlus, X, Loader2
} from 'lucide-react'

const foodSchema = z.object({
  name: z.string().min(1, 'Name is required'),
  short_description: z.string().optional(),
  category_id: z.string().min(1, 'Category is required'),
  base_price: z.string().min(1, 'Price is required'),
  discount_price: z.string().optional(),
  prep_time_minutes: z.string().optional(),
  stock: z.string().optional(),
  is_halal: z.boolean().default(true),
  is_vegetarian: z.boolean().default(false),
  is_vegan: z.boolean().default(false),
  is_spicy: z.boolean().default(false),
  spice_level: z.number().default(0),
  is_featured: z.boolean().default(false),
  tags: z.string().optional(),
})

const categorySchema = z.object({
  name: z.string().min(1, 'Name is required'),
  description: z.string().optional(),
})

type FoodForm = z.infer<typeof foodSchema>
type CategoryForm = z.infer<typeof categorySchema>

interface RestaurantData {
  id: number
  name: string
  status: string
  is_open_now: boolean
  rating: string
  review_count: number
}

interface DashboardStats {
  restaurants: RestaurantData[]
  today_orders: number
  today_revenue: string
  average_rating: string
  active_orders: number
  menu_items: number
}

interface Category {
  id: number
  name: string
  description: string
  sort_order: number
}

interface FoodImage {
  id: number
  image: string
  is_primary: boolean
}

interface FoodItem {
  id: number
  name: string
  slug: string
  short_description: string
  base_price: string
  discount_price: string | null
  category: { id: number; name: string } | null
  images: FoodImage[]
  is_halal: boolean
  is_vegetarian: boolean
  is_vegan: boolean
  is_spicy: boolean
  spice_level: number
  status: string
  is_featured: boolean
  prep_time_minutes: number
  stock: number
  tags: string[]
}

interface OrderItem {
  id: number
  order_number: string
  customer_name?: string
  customer?: { full_name: string }
  customer_email?: string
  status: string
  total: string
  items_count: number
  created_at: string
  items?: { name: string; quantity: number }[]
}

function RestaurantDashboardPage() {
  const { section } = useParams<{ section?: string }>()
  const navigate = useNavigate()
  const { toast } = useToast()
  const [restaurantId, setRestaurantId] = useState<number | null>(null)
  const [selectedCategory, setSelectedCategory] = useState<number | null>(null)
  const [showFoodModal, setShowFoodModal] = useState(false)
  const [showCategoryModal, setShowCategoryModal] = useState(false)
  const [editingFood, setEditingFood] = useState<FoodItem | null>(null)
  const [editingCategory, setEditingCategory] = useState<Category | null>(null)
  const [orderFilter, setOrderFilter] = useState<string>('all')

  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery({
    queryKey: ['restaurant-stats'],
    queryFn: async () => {
      const res = await api.get('/restaurants/dashboard/stats/')
      return res.data as DashboardStats
    },
  })

  useEffect(() => {
    if (stats?.restaurants?.[0]) {
      setRestaurantId(stats.restaurants[0].id)
    }
  }, [stats])

  const { data: categories = [], refetch: refetchCategories } = useQuery({
    queryKey: ['menu-categories', restaurantId],
    queryFn: async () => {
      if (!restaurantId) return []
      const res = await api.get(`/menu/categories/?restaurant_id=${restaurantId}`)
      const data = res.data
      return Array.isArray(data) ? data : (data.results || [])
    },
    enabled: !!restaurantId,
  })

  const { data: foods = [], refetch: refetchFoods } = useQuery({
    queryKey: ['menu-foods', restaurantId],
    queryFn: async () => {
      if (!restaurantId) return []
      const res = await api.get(`/menu/foods/?restaurant_id=${restaurantId}`)
      const data = res.data
      return Array.isArray(data) ? data : (data.results || [])
    },
    enabled: !!restaurantId,
  })

  const { data: orders = [], refetch: refetchOrders } = useQuery({
    queryKey: ['restaurant-orders'],
    queryFn: async () => {
      const res = await api.get('/orders/restaurant/')
      const data = res.data
      return Array.isArray(data) ? data : (data.results || [])
    },
    refetchInterval: 5000,
  })

  const filteredFoods = selectedCategory
    ? foods.filter((f: FoodItem) => f.category?.id === selectedCategory)
    : foods

  const filteredOrders = orderFilter === 'all'
    ? orders
    : orders.filter((o: OrderItem) => o.status === orderFilter)

  const acceptOrder = useMutation({
    mutationFn: (id: number) => api.post(`/orders/restaurant/${id}/accept/`),
    onSuccess: () => {
      toast({ title: 'Order accepted' })
      refetchOrders()
    },
  })

  const updateOrderStatus = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      api.patch(`/orders/${id}/`, { status }),
    onSuccess: () => {
      toast({ title: 'Order updated' })
      refetchOrders()
    },
  })

  const rejectOrder = useMutation({
    mutationFn: (id: number) => api.post(`/orders/restaurant/${id}/reject/`),
    onSuccess: () => {
      toast({ title: 'Order rejected' })
      refetchOrders()
    },
  })

  const deleteFood = useMutation({
    mutationFn: (id: number) => api.delete(`/menu/foods/${id}/`),
    onSuccess: () => {
      toast({ title: 'Item deleted' })
      refetchFoods()
    },
  })

  const toggleFeatured = useMutation({
    mutationFn: (id: number) => api.patch(`/menu/foods/${id}/toggle_featured/`),
    onSuccess: () => {
      refetchFoods()
    },
  })

  const toggleAvailability = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      api.patch(`/menu/foods/${id}/`, { status: status === 'AVAILABLE' ? 'OUT_OF_STOCK' : 'AVAILABLE' }),
    onSuccess: () => {
      refetchFoods()
      toast({ title: 'Availability updated' })
    },
  })

  const deleteCategory = useMutation({
    mutationFn: (id: number) => api.delete(`/menu/categories/${id}/`),
    onSuccess: () => {
      toast({ title: 'Category deleted' })
      setSelectedCategory(null)
      refetchCategories()
      refetchFoods()
    },
  })

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      PENDING: 'bg-yellow-100 text-yellow-800 border-yellow-200 dark:bg-yellow-900/30 dark:text-yellow-400 dark:border-yellow-800',
      CONFIRMED: 'bg-blue-100 text-blue-800 border-blue-200 dark:bg-blue-900/30 dark:text-blue-400 dark:border-blue-800',
      PREPARING: 'bg-orange-100 text-orange-800 border-orange-200 dark:bg-orange-900/30 dark:text-orange-400 dark:border-orange-800',
      READY_FOR_PICKUP: 'bg-green-100 text-green-800 border-green-200 dark:bg-green-900/30 dark:text-green-400 dark:border-green-800',
      PICKED_UP: 'bg-purple-100 text-purple-800 border-purple-200 dark:bg-purple-900/30 dark:text-purple-400 dark:border-purple-800',
      DELIVERED: 'bg-green-100 text-green-800 border-green-200 dark:bg-green-900/30 dark:text-green-400 dark:border-green-800',
      CANCELLED: 'bg-red-100 text-red-800 border-red-200 dark:bg-red-900/30 dark:text-red-400 dark:border-red-800',
      AVAILABLE: 'bg-green-100 text-green-800 border-green-200 dark:bg-green-900/30 dark:text-green-400 dark:border-green-800',
      OUT_OF_STOCK: 'bg-red-100 text-red-800 border-red-200 dark:bg-red-900/30 dark:text-red-400 dark:border-red-800',
    }
    return colors[status] || 'bg-gray-100 text-gray-800 border-gray-200 dark:bg-gray-800/30 dark:text-gray-400 dark:border-gray-700'
  }

  const getTimeAgo = (dateStr: string) => {
    const diff = Date.now() - new Date(dateStr).getTime()
    const mins = Math.floor(diff / 60000)
    if (mins < 1) return 'just now'
    if (mins < 60) return `${mins}m ago`
    const hrs = Math.floor(mins / 60)
    if (hrs < 24) return `${hrs}h ago`
    return `${Math.floor(hrs / 24)}d ago`
  }

  const restaurant = stats?.restaurants?.[0]

  const toggleOpen = useMutation({
    mutationFn: (open: boolean) => api.patch(`/restaurants/owner/restaurants/${restaurantId}/`, { is_open_now: open }),
    onSuccess: (_, open) => {
      toast({ title: open ? 'Restaurant is now OPEN' : 'Restaurant is now CLOSED' })
      refetchStats()
    },
    onError: (err: any) => toast({ title: 'Status update failed', description: err.response?.data?.detail || 'Failed' }),
  })

  const onToggleOpen = () => {
    if (!restaurant || !restaurantId) return
    const target = !restaurant.is_open_now
    if (target === false && !window.confirm('Close Restaurant?\n\nYour restaurant will no longer accept new orders. Existing orders will continue normally.')) {
      return
    }
    toggleOpen.mutate(target)
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold flex items-center gap-2">
            <Store className="h-8 w-8 text-primary" />
            {restaurant?.name || 'Restaurant Dashboard'}
          </h1>
          <p className="text-muted-foreground">
            Manage your restaurant, menu, and orders
          </p>
        </div>
        {restaurant && (
          <Badge variant={restaurant.is_open_now ? 'default' : 'secondary'} className="text-sm">
            {restaurant.is_open_now ? 'Open' : 'Closed'}
          </Badge>
        )}
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4 mb-8">
        {[
          { label: "Today's Orders", value: stats?.today_orders ?? 0, icon: Package, color: 'text-blue-500' },
          { label: "Today's Revenue", value: formatCurrency(parseFloat(stats?.today_revenue || '0')), icon: DollarSign, color: 'text-green-500' },
          { label: 'Avg Rating', value: stats?.average_rating || '0.0', icon: Star, color: 'text-yellow-500' },
          { label: 'Active Orders', value: stats?.active_orders ?? 0, icon: Clock, color: 'text-orange-500' },
          { label: 'Menu Items', value: stats?.menu_items ?? 0, icon: UtensilsCrossed, color: 'text-purple-500' },
        ].map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{stat.label}</p>
                  <p className="text-xl font-bold">{statsLoading ? '...' : stat.value}</p>
                </div>
                <stat.icon className={`h-6 w-6 ${stat.color}`} />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {restaurant && restaurantId && (
        <RestaurantStatusCard
          open={restaurant.is_open_now}
          platformStatus={restaurant.status}
          pending={toggleOpen.isPending}
          onToggle={onToggleOpen}
        />
      )}

      <Tabs
        value={section || 'orders'}
        onValueChange={(v) => navigate(v === 'orders' ? '/restaurant' : `/restaurant/${v}`, { replace: true })}
        className="space-y-6"
      >
        <TabsList>
          <TabsTrigger value="orders">Orders</TabsTrigger>
          <TabsTrigger value="menu">Menu</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
        </TabsList>

        <TabsContent value="orders">
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Orders</CardTitle>
                <div className="flex gap-2">
                  {['all', 'PENDING', 'CONFIRMED', 'PREPARING', 'READY_FOR_PICKUP'].map((f) => (
                    <Button
                      key={f}
                      size="sm"
                      variant={orderFilter === f ? 'default' : 'outline'}
                      onClick={() => setOrderFilter(f)}
                    >
                      {f === 'all' ? 'All' : f.replace('_', ' ')}
                    </Button>
                  ))}
                </div>
              </div>
            </CardHeader>
            <CardContent>
              {filteredOrders.length === 0 ? (
                <p className="text-center text-muted-foreground py-12">No orders right now</p>
              ) : (
                <div className="space-y-4">
                  {filteredOrders.map((order: OrderItem) => (
                    <div key={order.id} className="p-4 rounded-xl border border-border hover:bg-accent/50 transition-colors">
                      <div className="flex items-start justify-between mb-3">
                        <div>
                          <div className="flex items-center gap-2">
                            <p className="font-semibold">#{order.order_number}</p>
                            <Badge className={getStatusColor(order.status)}>{order.status.replace('_', ' ')}</Badge>
                          </div>
                          <p className="text-sm text-muted-foreground">
                            {order.customer_email || 'Customer'} &middot; {getTimeAgo(order.created_at)}
                          </p>
                        </div>
                        <p className="font-bold">{formatCurrency(parseFloat(order.total || '0'))}</p>
                      </div>
                      {order.items && order.items.length > 0 && (
                        <p className="text-sm text-muted-foreground mb-3">
                          {order.items.slice(0, 2).map((i: any) => `${i.quantity}x ${i.name}`).join(', ')}
                          {order.items.length > 2 && ` +${order.items.length - 2} more`}
                        </p>
                      )}
                      <div className="flex gap-2">
                        {order.status === 'PENDING' && (
                          <>
                            <Button size="sm" className="bg-green-600 hover:bg-green-700" onClick={() => acceptOrder.mutate(order.id)}>
                              <CheckCircle className="h-4 w-4 mr-1" /> Accept
                            </Button>
                            <Button size="sm" variant="destructive" onClick={() => rejectOrder.mutate(order.id)}>
                              <XCircle className="h-4 w-4 mr-1" /> Reject
                            </Button>
                          </>
                        )}
                        {order.status === 'CONFIRMED' && (
                          <Button size="sm" onClick={() => updateOrderStatus.mutate({ id: order.id, status: 'PREPARING' })}>
                            <ChefHat className="h-4 w-4 mr-1" /> Start Preparing
                          </Button>
                        )}
                        {order.status === 'PREPARING' && (
                          <Button size="sm" className="bg-orange-600 hover:bg-orange-700" onClick={() => updateOrderStatus.mutate({ id: order.id, status: 'READY_FOR_PICKUP' })}>
                            <CheckCircle className="h-4 w-4 mr-1" /> Mark Ready
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="menu">
          <div className="space-y-6">
            <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-hide">
              <Button
                size="sm"
                variant={selectedCategory === null ? 'default' : 'outline'}
                className="shrink-0 rounded-full"
                onClick={() => setSelectedCategory(null)}
              >
                All ({foods.length})
              </Button>
              {categories.map((cat: Category) => {
                const count = foods.filter((f: FoodItem) => f.category?.id === cat.id).length
                return (
                  <div key={cat.id} className="flex items-center shrink-0">
                    <Button
                      size="sm"
                      variant={selectedCategory === cat.id ? 'default' : 'outline'}
                      className="rounded-full"
                      onClick={() => setSelectedCategory(cat.id)}
                    >
                      {cat.name} ({count})
                    </Button>
                    <button className="ml-1 text-muted-foreground hover:text-foreground" onClick={() => { setEditingCategory(cat); setShowCategoryModal(true) }}>
                      <Pencil className="h-3 w-3" />
                    </button>
                    <button className="ml-0.5 text-muted-foreground hover:text-destructive" onClick={() => { if (confirm('Delete this category?')) deleteCategory.mutate(cat.id) }}>
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </div>
                )
              })}
              <Button size="sm" variant="outline" className="shrink-0 rounded-full" onClick={() => { setEditingCategory(null); setShowCategoryModal(true) }}>
                <Plus className="h-4 w-4 mr-1" /> Add Category
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filteredFoods.map((food: FoodItem) => (
                <Card key={food.id} className="overflow-hidden hover:shadow-lg transition-shadow">
                  <div className="h-40 bg-gradient-to-br from-primary/20 to-primary/5 flex items-center justify-center">
                    {food.images?.[0]?.image ? (
                      <img src={food.images[0].image} alt={food.name} className="w-full h-full object-cover" />
                    ) : (
                      <UtensilsCrossed className="h-12 w-12 text-primary/30" />
                    )}
                  </div>
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <h3 className="font-semibold">{food.name}</h3>
                        <p className="text-sm text-muted-foreground line-clamp-1">{food.short_description}</p>
                      </div>
                      {food.is_featured && <Star className="h-4 w-4 fill-yellow-400 text-yellow-400 shrink-0" />}
                    </div>
                    <div className="flex flex-wrap gap-1 mb-3">
                      <Badge className={getStatusColor(food.status)}>{food.status === 'AVAILABLE' ? 'Active' : 'Out of Stock'}</Badge>
                      {food.is_halal && <Badge variant="outline" className="text-xs">Halal</Badge>}
                      {food.is_vegetarian && <Badge variant="outline" className="text-xs">Veg</Badge>}
                      {food.is_vegan && <Badge variant="outline" className="text-xs">Vegan</Badge>}
                      {food.is_spicy && <Badge variant="outline" className="text-xs">Spicy{'🔥'.repeat(Math.min(food.spice_level, 3))}</Badge>}
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        {food.discount_price ? (
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-primary">{formatCurrency(parseFloat(food.discount_price))}</span>
                            <span className="text-sm line-through text-muted-foreground">{formatCurrency(parseFloat(food.base_price))}</span>
                          </div>
                        ) : (
                          <span className="font-bold">{formatCurrency(parseFloat(food.base_price))}</span>
                        )}
                      </div>
                      <div className="flex gap-1">
                        <Button size="icon" variant="ghost" className="h-8 w-8" onClick={() => toggleAvailability.mutate({ id: food.id, status: food.status })}>
                          {food.status === 'AVAILABLE' ? <ToggleRight className="h-4 w-4 text-green-500" /> : <ToggleLeft className="h-4 w-4 text-red-500" />}
                        </Button>
                        <Button size="icon" variant="ghost" className="h-8 w-8" onClick={() => toggleFeatured.mutate(food.id)}>
                          <Star className={`h-4 w-4 ${food.is_featured ? 'fill-yellow-400 text-yellow-400' : 'text-muted-foreground'}`} />
                        </Button>
                        <Button size="icon" variant="ghost" className="h-8 w-8" onClick={() => { setEditingFood(food); setShowFoodModal(true) }}>
                          <Pencil className="h-4 w-4" />
                        </Button>
                        <Button size="icon" variant="ghost" className="h-8 w-8 text-destructive" onClick={() => { if (confirm('Delete this item?')) deleteFood.mutate(food.id) }}>
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
              <Card className="border-dashed border-2 hover:border-primary/50 transition-colors cursor-pointer" onClick={() => { setEditingFood(null); setShowFoodModal(true) }}>
                <CardContent className="p-6 flex flex-col items-center justify-center h-full min-h-[250px]">
                  <Plus className="h-12 w-12 text-muted-foreground mb-2" />
                  <p className="text-muted-foreground font-medium">Add Food Item</p>
                </CardContent>
              </Card>
            </div>
          </div>
        </TabsContent>

        <TabsContent value="settings">
          <RestaurantSettings restaurantId={restaurantId} />
        </TabsContent>
      </Tabs>

      {showFoodModal && (
        <FoodItemModal
          food={editingFood}
          categories={categories}
          restaurantId={restaurantId}
          onClose={() => { setShowFoodModal(false); setEditingFood(null) }}
          onSaved={() => { setShowFoodModal(false); setEditingFood(null); refetchFoods() }}
        />
      )}

      {showCategoryModal && (
        <CategoryModal
          category={editingCategory}
          restaurantId={restaurantId}
          onClose={() => { setShowCategoryModal(false); setEditingCategory(null) }}
          onSaved={() => { setShowCategoryModal(false); setEditingCategory(null); refetchCategories() }}
        />
      )}
    </div>
  )
}

function FoodItemModal({ food, categories, restaurantId, onClose, onSaved }: {
  food: FoodItem | null
  categories: Category[]
  restaurantId: number | null
  onClose: () => void
  onSaved: () => void
}) {
  const { toast } = useToast()
  const isEditing = !!food
  const [selectedImage, setSelectedImage] = useState<File | null>(null)
  const [imagePreview, setImagePreview] = useState<string>(food?.images?.[0]?.image || '')

  const { register, handleSubmit, watch, setValue, formState: { errors } } = useForm<FoodForm>({
    resolver: zodResolver(foodSchema),
    defaultValues: {
      name: food?.name || '',
      short_description: food?.short_description || '',
      category_id: food?.category?.id?.toString() || '',
      base_price: food?.base_price || '',
      discount_price: food?.discount_price || '',
      prep_time_minutes: food?.prep_time_minutes?.toString() || '30',
      stock: food?.stock?.toString() || '0',
      is_halal: food?.is_halal ?? true,
      is_vegetarian: food?.is_vegetarian ?? false,
      is_vegan: food?.is_vegan ?? false,
      is_spicy: food?.is_spicy ?? false,
      spice_level: food?.spice_level || 0,
      is_featured: food?.is_featured ?? false,
      tags: food?.tags?.join(', ') || '',
    },
  })

  const isSpicy = watch('is_spicy')

  const mutation = useMutation({
    mutationFn: async (data: FoodForm) => {
      const payload: any = {
        name: data.name,
        short_description: data.short_description,
        category: Number(data.category_id),
        restaurant: restaurantId,
        base_price: parseFloat(data.base_price),
        discount_price: data.discount_price ? parseFloat(data.discount_price) : null,
        prep_time_minutes: parseInt(data.prep_time_minutes || '30'),
        stock: parseInt(data.stock || '0'),
        is_halal: data.is_halal,
        is_vegetarian: data.is_vegetarian,
        is_vegan: data.is_vegan,
        is_spicy: data.is_spicy,
        spice_level: data.is_spicy ? (data.spice_level || 1) : 0,
        is_featured: data.is_featured,
        tags: data.tags ? data.tags.split(',').map((t: string) => t.trim()).filter(Boolean) : [],
        slug: data.name.toLowerCase().replace(/[^a-z0-9]+/g, '-'),
      }
      if (isEditing) {
        return api.patch(`/menu/foods/${food.id}/`, payload)
      }
      return api.post('/menu/foods/', payload)
    },
    onSuccess: async (res) => {
      toast({ title: isEditing ? 'Item updated' : 'Item created' })
      if (selectedImage) {
        const id = isEditing ? food.id : res.data?.id
        if (id) {
          const formData = new FormData()
          formData.append('image', selectedImage)
          try {
            await api.post(`/menu/foods/${id}/upload_image/`, formData, {
              headers: { 'Content-Type': 'multipart/form-data' },
            })
          } catch { /* image upload failed silently */ }
        }
      }
      onSaved()
    },
    onError: (err: any) => {
      toast({ title: 'Error', description: err.response?.data?.detail || 'Failed to save item' })
    },
  })

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50" onClick={onClose}>
      <div className="bg-background rounded-2xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto mx-4" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-bold">{isEditing ? 'Edit Food Item' : 'Add Food Item'}</h2>
          <Button variant="ghost" size="icon" onClick={onClose}><X className="h-5 w-5" /></Button>
        </div>
        <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="p-6 space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Name *</Label>
              <Input {...register('name')} placeholder="Food name" />
              {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
            </div>
            <div className="space-y-2">
              <Label>Category *</Label>
              <select {...register('category_id')} className="w-full h-10 rounded-md border border-input bg-transparent px-3 py-2 text-sm">
                <option value="">Select category</option>
                {categories.map((c: Category) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              {errors.category_id && <p className="text-sm text-destructive">{errors.category_id.message}</p>}
            </div>
          </div>
          <div className="space-y-2">
            <Label>Description</Label>
            <Input {...register('short_description')} placeholder="Short description" />
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label>Base Price *</Label>
              <Input type="number" step="0.01" {...register('base_price')} placeholder="0.00" />
              {errors.base_price && <p className="text-sm text-destructive">{errors.base_price.message}</p>}
            </div>
            <div className="space-y-2">
              <Label>Discount Price</Label>
              <Input type="number" step="0.01" {...register('discount_price')} placeholder="0.00" />
            </div>
            <div className="space-y-2">
              <Label>Prep Time (min)</Label>
              <Input type="number" {...register('prep_time_minutes')} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Stock</Label>
              <Input type="number" {...register('stock')} />
            </div>
            <div className="space-y-2">
              <Label>Tags</Label>
              <Input {...register('tags')} placeholder="spicy, popular, new" />
            </div>
          </div>
          <div className="space-y-2">
            <Label>Image</Label>
            <div className="flex items-center gap-4">
              {imagePreview && (
                <img src={imagePreview} alt="Preview" className="w-20 h-20 rounded-lg object-cover border" />
              )}
              <label className="flex items-center gap-2 px-4 py-2 border rounded-md cursor-pointer hover:bg-accent text-sm">
                <ImagePlus className="h-4 w-4" />
                {imagePreview ? 'Change Image' : 'Upload Image'}
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) {
                      setSelectedImage(file)
                      setImagePreview(URL.createObjectURL(file))
                    }
                  }}
                />
              </label>
              {selectedImage && (
                <Button type="button" variant="ghost" size="sm" onClick={() => { setSelectedImage(null); setImagePreview('') }}>
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          </div>
          <Separator />
          <div className="grid grid-cols-2 gap-4">
            <div className="flex items-center justify-between">
              <Label>Halal</Label>
              <Switch checked={watch('is_halal')} onCheckedChange={(v) => setValue('is_halal', v)} />
            </div>
            <div className="flex items-center justify-between">
              <Label>Vegetarian</Label>
              <Switch checked={watch('is_vegetarian')} onCheckedChange={(v) => setValue('is_vegetarian', v)} />
            </div>
            <div className="flex items-center justify-between">
              <Label>Vegan</Label>
              <Switch checked={watch('is_vegan')} onCheckedChange={(v) => setValue('is_vegan', v)} />
            </div>
            <div className="flex items-center justify-between">
              <Label>Spicy</Label>
              <Switch checked={watch('is_spicy')} onCheckedChange={(v) => setValue('is_spicy', v)} />
            </div>
            <div className="flex items-center justify-between">
              <Label>Featured</Label>
              <Switch checked={watch('is_featured')} onCheckedChange={(v) => setValue('is_featured', v)} />
            </div>
          </div>
          {isSpicy && (
            <div className="space-y-2">
              <Label>Spice Level</Label>
              <div className="flex gap-1">
                {[1, 2, 3, 4, 5].map((level) => (
                  <button key={level} type="button" onClick={() => setValue('spice_level', level)} className="text-2xl">
                    {level <= (watch('spice_level') || 0) ? '🌶️' : '○'}
                  </button>
                ))}
              </div>
            </div>
          )}
          <div className="flex gap-3 justify-end pt-4">
            <Button type="button" variant="outline" onClick={onClose}>Cancel</Button>
            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
              {isEditing ? 'Update' : 'Create'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}

function CategoryModal({ category, restaurantId, onClose, onSaved }: {
  category: Category | null
  restaurantId: number | null
  onClose: () => void
  onSaved: () => void
}) {
  const { toast } = useToast()
  const isEditing = !!category
  const { register, handleSubmit, formState: { errors } } = useForm<CategoryForm>({
    resolver: zodResolver(categorySchema),
    defaultValues: { name: category?.name || '', description: category?.description || '' },
  })

  const mutation = useMutation({
    mutationFn: async (data: CategoryForm) => {
      const payload = { ...data, restaurant: restaurantId }
      if (isEditing) return api.patch(`/menu/categories/${category.id}/`, payload)
      return api.post('/menu/categories/', payload)
    },
    onSuccess: () => {
      toast({ title: isEditing ? 'Category updated' : 'Category created' })
      onSaved()
    },
    onError: (err: any) => {
      toast({ title: 'Error', description: err.response?.data?.detail || 'Failed' })
    },
  })

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50" onClick={onClose}>
      <div className="bg-background rounded-2xl shadow-xl max-w-md w-full mx-4" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-bold">{isEditing ? 'Edit Category' : 'Add Category'}</h2>
          <Button variant="ghost" size="icon" onClick={onClose}><X className="h-5 w-5" /></Button>
        </div>
        <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="p-6 space-y-4">
          <div className="space-y-2">
            <Label>Name *</Label>
            <Input {...register('name')} placeholder="Category name" />
            {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
          </div>
          <div className="space-y-2">
            <Label>Description</Label>
            <Input {...register('description')} placeholder="Optional description" />
          </div>
          <div className="flex gap-3 justify-end pt-2">
            <Button type="button" variant="outline" onClick={onClose}>Cancel</Button>
            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
              {isEditing ? 'Update' : 'Create'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}

function RestaurantStatusCard({ open, platformStatus, pending, onToggle }: {
  open: boolean
  platformStatus: string
  pending: boolean
  onToggle: () => void
}) {
  return (
    <Card className="mb-6 border-l-4 overflow-hidden" style={{ borderLeftColor: open ? '#16a34a' : '#dc2626' }}>
      <CardContent className="p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className={`flex items-center justify-center h-16 w-16 rounded-2xl ${open ? 'bg-green-100' : 'bg-red-100'}`}>
              <span className="text-3xl">{open ? '🟢' : '🔴'}</span>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Restaurant Status</p>
              <p className={`text-2xl font-extrabold ${open ? 'text-green-600' : 'text-red-600'}`}>
                {open ? 'OPEN' : 'CLOSED'}
              </p>
              <p className="text-sm text-muted-foreground">
                {open
                  ? 'Customers can order from your restaurant.'
                  : 'Customers cannot place new orders.'}
              </p>
              <Badge variant="outline" className="mt-1 text-xs">
                Platform status: {platformStatus.replace('_', ' ')}
              </Badge>
            </div>
          </div>
          <Button
            size="lg"
            variant={open ? 'destructive' : 'default'}
            className={open ? '' : 'bg-green-600 hover:bg-green-700'}
            onClick={onToggle}
            disabled={pending}
          >
            {pending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
            {open ? <><XCircle className="h-5 w-5 mr-2" /> Close Restaurant</> : <><CheckCircle className="h-5 w-5 mr-2" /> Open Restaurant</>}
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

function RestaurantSettings({ restaurantId }: { restaurantId: number | null }) {
  const { toast } = useToast()
  const { data: restaurant, refetch: refetchRestaurant } = useQuery({
    queryKey: ['restaurant-owner', restaurantId],
    queryFn: async () => {
      if (!restaurantId) return null
      const res = await api.get(`/restaurants/owner/restaurants/${restaurantId}/`)
      return res.data
    },
    enabled: !!restaurantId,
  })

  const [form, setForm] = useState<any>({})
  useEffect(() => {
    if (restaurant) setForm(restaurant)
  }, [restaurant])

  const mutation = useMutation({
    mutationFn: (data: any) => api.patch(`/restaurants/owner/restaurants/${restaurantId}/`, data),
    onSuccess: () => toast({ title: 'Restaurant updated' }),
    onError: (err: any) => toast({ title: 'Error', description: err.response?.data?.detail || 'Failed' }),
  })

  const [logoFile, setLogoFile] = useState<File | null>(null)
  const [coverFile, setCoverFile] = useState<File | null>(null)

  const imageMutation = useMutation({
    mutationFn: async ({ field, file }: { field: 'logo' | 'cover_image'; file: File }) => {
      const fd = new FormData()
      fd.append(field, file)
      const res = await api.patch(`/restaurants/owner/restaurants/${restaurantId}/`, fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return res.data
    },
    onSuccess: (data: any) => {
      setForm((f: any) => ({ ...f, ...data }))
      setLogoFile(null)
      setCoverFile(null)
      refetchRestaurant()
      toast({ title: 'Image uploaded', description: 'The customer app will show the new image.' })
    },
    onError: (err: any) => toast({ title: 'Upload failed', description: err.response?.data?.detail || 'Failed' }),
  })

  const uploadImage = (field: 'logo' | 'cover_image', file: File) => imageMutation.mutate({ field, file })

  const [previewLogo, setPreviewLogo] = useState<string | null>(null)
  const [previewCover, setPreviewCover] = useState<string | null>(null)

  const pickFile = (field: 'logo' | 'cover_image', file: File) => {
    const reader = new FileReader()
    reader.onload = () => {
      if (field === 'logo') setPreviewLogo(reader.result as string)
      else setPreviewCover(reader.result as string)
    }
    reader.readAsDataURL(file)
    uploadImage(field, file)
  }

  const clearImage = useMutation({
    mutationFn: (field: string) => api.patch(`/restaurants/owner/restaurants/${restaurantId}/clear_image/`, { field }),
    onSuccess: (_, field) => {
      setForm((f: any) => ({ ...f, [field]: null }))
      setPreviewLogo(null)
      setPreviewCover(null)
      refetchRestaurant()
      toast({ title: field === 'logo' ? 'Logo removed' : 'Banner removed' })
    },
    onError: (err: any) => toast({ title: 'Remove failed', description: err.response?.data?.error || 'Failed' }),
  })

  const onRemoveImage = (field: 'logo' | 'cover_image') => {
    const label = field === 'logo' ? 'logo' : 'banner'
    if (!window.confirm(`Remove Restaurant ${label.charAt(0).toUpperCase() + label.slice(1)}?\n\nCustomers will see the default restaurant image instead.`)) return
    clearImage.mutate(field)
  }

  if (!restaurant) return <Card><CardContent className="p-6 text-center text-muted-foreground">Loading...</CardContent></Card>

  const mediaUrl = (path?: string | null) => {
    if (!path) return ''
    if (path.startsWith('http')) return path
    return `${window.location.origin}${path}`
  }

  return (
    <Card>
      <CardHeader><CardTitle>Restaurant Settings</CardTitle></CardHeader>
      <CardContent className="space-y-4">
        {/* Logo & Cover upload */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-2">
            <Label>Restaurant Logo</Label>
            <div className="h-24 w-24 rounded-full overflow-hidden border bg-muted flex items-center justify-center">
              {previewLogo || restaurant.logo ? (
                <img src={previewLogo || mediaUrl(restaurant.logo)} alt="logo" className="h-full w-full object-cover" />
              ) : (
                <Store className="h-10 w-10 text-muted-foreground" />
              )}
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <label className="cursor-pointer">
                <span className="inline-flex items-center gap-2 rounded-md border border-input px-3 py-2 text-sm font-medium hover:bg-accent">
                  <ImagePlus className="h-4 w-4" /> {logoFile ? logoFile.name : 'Change Logo'}
                </span>
                <input type="file" accept="image/*" className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) { setLogoFile(file); pickFile('logo', file) }
                  }} />
              </label>
              {restaurant.logo && (
                <Button size="sm" variant="ghost" className="text-destructive" onClick={() => onRemoveImage('logo')}>
                  <Trash2 className="h-4 w-4 mr-1" /> Remove Logo
                </Button>
              )}
              {imageMutation.isPending && <Loader2 className="h-4 w-4 animate-spin" />}
              {imageMutation.isError && <span className="text-xs text-destructive">Upload failed. Try a smaller image.</span>}
            </div>
          </div>
          <div className="space-y-2">
            <Label>Cover / Banner Image</Label>
            <div className="h-24 w-full rounded-md overflow-hidden border bg-muted flex items-center justify-center">
              {previewCover || restaurant.cover_image ? (
                <img src={previewCover || mediaUrl(restaurant.cover_image)} alt="cover" className="h-full w-full object-cover" />
              ) : (
                <ImagePlus className="h-10 w-10 text-muted-foreground" />
              )}
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <label className="cursor-pointer">
                <span className="inline-flex items-center gap-2 rounded-md border border-input px-3 py-2 text-sm font-medium hover:bg-accent">
                  <ImagePlus className="h-4 w-4" /> {coverFile ? coverFile.name : 'Change Banner'}
                </span>
                <input type="file" accept="image/*" className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) { setCoverFile(file); pickFile('cover_image', file) }
                  }} />
              </label>
              {restaurant.cover_image && (
                <Button size="sm" variant="ghost" className="text-destructive" onClick={() => onRemoveImage('cover_image')}>
                  <Trash2 className="h-4 w-4 mr-1" /> Remove Banner
                </Button>
              )}
            </div>
          </div>
        </div>
        <Separator />
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label>Restaurant Name</Label>
            <Input value={form.name || ''} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div className="space-y-2">
            <Label>Phone</Label>
            <Input value={form.phone || ''} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
        </div>
        <div className="space-y-2">
          <Label>Description</Label>
          <Input value={form.description || ''} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label>Cuisine / Category (comma separated)</Label>
            <Input
              value={Array.isArray(form.cuisine_types) ? form.cuisine_types.join(', ') : form.cuisine_types || ''}
              onChange={(e) => setForm({
                ...form,
                cuisine_types: e.target.value.split(',').map((s: string) => s.trim()).filter(Boolean),
              })}
            />
          </div>
          <div className="space-y-2">
            <Label>Phone</Label>
            <Input value={form.phone || ''} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
        </div>
        <div className="grid grid-cols-3 gap-4">
          <div className="space-y-2">
            <Label>Street</Label>
            <Input value={form.street || ''} onChange={(e) => setForm({ ...form, street: e.target.value })} />
          </div>
          <div className="space-y-2">
            <Label>City</Label>
            <Input value={form.city || ''} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          </div>
          <div className="space-y-2">
            <Label>Zone / Area</Label>
            <Input value={form.zone || ''} onChange={(e) => setForm({ ...form, zone: e.target.value })} />
          </div>
        </div>
        <div className="grid grid-cols-3 gap-4">
          <div className="space-y-2">
            <Label>Delivery Radius (km)</Label>
            <Input type="number" step="0.1" value={form.delivery_radius_km || ''} onChange={(e) => setForm({ ...form, delivery_radius_km: parseFloat(e.target.value) })} />
          </div>
          <div className="space-y-2">
            <Label>Delivery Fee</Label>
            <Input type="number" step="0.01" value={form.delivery_fee || ''} onChange={(e) => setForm({ ...form, delivery_fee: parseFloat(e.target.value) })} />
          </div>
          <div className="space-y-2">
            <Label>Minimum Order</Label>
            <Input type="number" step="0.01" value={form.minimum_order || ''} onChange={(e) => setForm({ ...form, minimum_order: parseFloat(e.target.value) })} />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label>Prep Time (min)</Label>
            <Input type="number" value={form.estimated_prep_time || ''} onChange={(e) => setForm({ ...form, estimated_prep_time: parseInt(e.target.value) })} />
          </div>
          <div className="flex items-center gap-3 pt-6">
            <Label>Open Now</Label>
            <Switch checked={form.is_open_now ?? true} onCheckedChange={(v) => setForm({ ...form, is_open_now: v })} />
          </div>
        </div>
        <Button onClick={() => mutation.mutate(form)} disabled={mutation.isPending}>
          {mutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
          Save Changes
        </Button>
      </CardContent>
    </Card>
  )
}

export default RestaurantDashboardPage
