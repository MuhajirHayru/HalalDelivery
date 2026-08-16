import { useState, useMemo } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { FoodCard } from '@/components/features/food-card'
import { api } from '@/lib/axios'
import { useCartStore } from '@/store/cart-store'
import { Star, Clock, MapPin, Heart, Share2, ChevronLeft } from 'lucide-react'
import { cn } from '@/lib/utils'

interface Restaurant {
  id: number
  name: string
  image: string
  cuisine: string
  rating: number
  reviewCount: number
  deliveryTime: number
  distance: number
  isHalal: boolean
  description: string
  address: string
}

interface FoodItem {
  id: number
  name: string
  slug: string
  short_description: string
  base_price: string
  discount_price: string | null
  effective_price?: string | null
  category: { id: number; name: string } | null
  image: string | null
  status: string
  is_featured: boolean
  prep_time_minutes: number
}

function mapRestaurant(data: any): Restaurant {
  return {
    id: data.id,
    name: data.name,
    image: data.logo || data.cover_image || '',
    cuisine: data.cuisine_types || '',
    rating: parseFloat(data.rating) || 0,
    reviewCount: data.review_count || 0,
    deliveryTime: data.estimated_prep_time || 30,
    distance: data.delivery_radius_km || 5,
    isHalal: data.halal_certified || false,
    description: data.description || '',
    address: [data.street, data.city, data.zone].filter(Boolean).join(', ') || data.address || '',
  }
}

function RestaurantDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { items } = useCartStore()
  const [isFavorite, setIsFavorite] = useState(false)
  const [selectedCategory, setSelectedCategory] = useState<string>('All')

  const { data: restaurant, isLoading: restaurantLoading } = useQuery({
    queryKey: ['restaurant', id],
    queryFn: async () => {
      const response = await api.get(`/restaurants/${id}/`)
      return mapRestaurant(response.data)
    },
  })

  const { data: menu, isLoading: menuLoading } = useQuery({
    queryKey: ['menu', id],
    queryFn: async () => {
      const response = await api.get(`/restaurants/${id}/menu/`)
      return (response.data.foods || []) as FoodItem[]
    },
  })

  const categories = useMemo(() => {
    if (!menu) return []
    const cats: string[] = []
    menu.forEach((item) => {
      const name = item.category?.name
      if (name && !cats.includes(name)) cats.push(name)
    })
    return ['All', ...cats]
  }, [menu])

  const filteredMenu = useMemo(() => {
    if (!menu) return []
    if (selectedCategory === 'All') return menu
    return menu.filter((item) => item.category?.name === selectedCategory)
  }, [menu, selectedCategory])

  const categoryCounts = useMemo(() => {
    if (!menu) return {}
    const counts: Record<string, number> = { All: menu.length }
    menu.forEach((item) => {
      const name = item.category?.name || 'Uncategorized'
      counts[name] = (counts[name] || 0) + 1
    })
    return counts
  }, [menu])

  const cartItemCount = items.reduce((sum, item) => sum + item.quantity, 0)

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <Link to="/browse" className="inline-flex items-center text-sm text-muted-foreground hover:text-foreground mb-4">
        <ChevronLeft className="h-4 w-4 mr-1" />
        Back to browse
      </Link>

      {restaurantLoading ? (
        <div className="space-y-4">
          <Skeleton className="h-64 w-full rounded-2xl" />
          <Skeleton className="h-8 w-1/2" />
          <Skeleton className="h-4 w-1/3" />
        </div>
      ) : (
        <div>
          <div className="relative h-64 md:h-80 rounded-2xl overflow-hidden mb-6">
            <img
              src={restaurant?.image || '/placeholder-restaurant.jpg'}
              alt={restaurant?.name}
              className="w-full h-full object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
            <div className="absolute bottom-0 left-0 p-6 text-white">
              <div className="flex items-center gap-2 mb-2">
                <Badge variant="secondary" className="bg-white/20 text-white border-white/30">
                  {restaurant?.cuisine}
                </Badge>
                {restaurant?.isHalal && (
                  <Badge variant="secondary" className="bg-primary/90 text-white border-primary">
                    Halal
                  </Badge>
                )}
              </div>
              <h1 className="text-3xl font-bold mb-2">{restaurant?.name}</h1>
              <div className="flex items-center gap-4 text-sm">
                <span className="flex items-center gap-1">
                  <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                  {restaurant?.rating} ({restaurant?.reviewCount} reviews)
                </span>
                <span className="flex items-center gap-1">
                  <Clock className="h-4 w-4" />
                  {restaurant?.deliveryTime} min
                </span>
                <span className="flex items-center gap-1">
                  <MapPin className="h-4 w-4" />
                  {restaurant?.distance} km
                </span>
              </div>
            </div>
            <div className="absolute top-4 right-4 flex gap-2">
              <Button
                variant="ghost"
                size="icon"
                className="bg-white/20 hover:bg-white/30 text-white backdrop-blur-sm"
                onClick={() => setIsFavorite(!isFavorite)}
              >
                <Heart className={cn('h-5 w-5', isFavorite && 'fill-red-500 text-red-500')} />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="bg-white/20 hover:bg-white/30 text-white backdrop-blur-sm"
              >
                <Share2 className="h-5 w-5" />
              </Button>
            </div>
          </div>

          <div className="mb-8">
            <p className="text-muted-foreground">{restaurant?.description}</p>
            <p className="text-sm text-muted-foreground mt-2 flex items-center gap-1">
              <MapPin className="h-4 w-4" />
              {restaurant?.address}
            </p>
          </div>

          <div className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold mb-4">Menu</h2>
              {menuLoading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Array(6).fill(0).map((_, i) => (
                    <Skeleton key={i} className="h-48 w-full rounded-xl" />
                  ))}
                </div>
              ) : (
                <>
                  <div className="flex gap-2 overflow-x-auto pb-4 mb-4 scrollbar-hide">
                    {categories.map((category) => (
                      <Button
                        key={category}
                        variant={selectedCategory === category ? 'default' : 'outline'}
                        size="sm"
                        className={cn(
                          'shrink-0 rounded-full',
                          selectedCategory === category && 'shadow-md'
                        )}
                        onClick={() => setSelectedCategory(category)}
                      >
                        {category}
                        {categoryCounts[category] && (
                          <Badge variant="secondary" className="ml-2 h-5 min-w-5 text-xs">
                            {categoryCounts[category]}
                          </Badge>
                        )}
                      </Button>
                    ))}
                  </div>

                  {filteredMenu.length > 0 ? (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {filteredMenu.map((item) => (
                        <FoodCard
                          key={item.id}
                          food={{
                            id: item.id,
                            name: item.name,
                            description: item.short_description,
                            price: parseFloat(item.effective_price ?? (item.base_price || '0')),
                            image: item.image || '',
                            category: item.category?.name || '',
                            isHalal: false,
                            popular: item.is_featured,
                          }}
                          restaurantId={restaurant?.id}
                          restaurantName={restaurant?.name}
                        />
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-12 text-muted-foreground">
                      <p>No items in this category</p>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {cartItemCount > 0 && (
        <div className="fixed bottom-6 right-6 z-50">
          <Link to="/cart">
            <Button size="lg" className="shadow-lg gap-2">
              Cart ({cartItemCount})
            </Button>
          </Link>
        </div>
      )}
    </div>
  )
}

export default RestaurantDetailPage
