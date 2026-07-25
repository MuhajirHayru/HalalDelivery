import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useTranslation } from 'react-i18next'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { RestaurantCard } from '@/components/features/restaurant-card'
import { Skeleton } from '@/components/ui/skeleton'
import { api } from '@/lib/axios'
import { Search, SlidersHorizontal } from 'lucide-react'

const browseSchema = z.object({
  search: z.string().optional(),
  cuisine: z.string().optional(),
  rating: z.number().optional(),
  distance: z.number().optional(),
  halalOnly: z.boolean().optional(),
})

type BrowseForm = z.infer<typeof browseSchema>

interface Restaurant {
  id: number
  name: string
  image: string
  cuisine: string
  rating: number
  reviewCount: number
  distance: number
  deliveryTime: number
  isHalal: boolean
}

function BrowsePage() {
  const { t } = useTranslation()
  const [filters, setFilters] = useState<BrowseForm>({})
  const [showFilters, setShowFilters] = useState(false)

  const { data: restaurants, isLoading } = useQuery({
    queryKey: ['restaurants', filters],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (filters.search) params.append('search', filters.search)
      if (filters.cuisine) params.append('cuisine', filters.cuisine)
      if (filters.rating) params.append('rating', filters.rating.toString())
      if (filters.distance) params.append('distance', filters.distance.toString())
      if (filters.halalOnly) params.append('halalOnly', 'true')
      const response = await api.get(`/restaurants/?${params.toString()}`)
      return response.data.results as Restaurant[]
    },
  })

  const {
    register,
    watch,
  } = useForm<BrowseForm>({
    defaultValues: filters,
  })

  const searchValue = watch('search')

  const cuisines = ['All', 'Middle Eastern', 'South Asian', 'Turkish', 'Indonesian', 'Moroccan']

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Browse Restaurants</h1>
        <p className="text-muted-foreground">Discover the best halal restaurants near you</p>
      </div>

      <div className="flex gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            {...register('search')}
            placeholder="Search restaurants or cuisines..."
            className="pl-9"
          />
        </div>
        <Button
          variant="outline"
          onClick={() => setShowFilters(!showFilters)}
          className="gap-2"
        >
          <SlidersHorizontal className="h-4 w-4" />
          Filters
        </Button>
      </div>

      {showFilters && (
        <div className="glass rounded-xl p-4 mb-6 space-y-4">
          <div className="flex flex-wrap gap-2">
            {cuisines.map((cuisine) => (
              <Badge
                key={cuisine}
                variant={filters.cuisine === cuisine ? 'default' : 'outline'}
                className="cursor-pointer"
                onClick={() => setFilters({ ...filters, cuisine: cuisine === 'All' ? undefined : cuisine })}
              >
                {cuisine}
              </Badge>
            ))}
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="halal"
              checked={filters.halalOnly || false}
              onChange={(e) => setFilters({ ...filters, halalOnly: e.target.checked })}
              className="h-4 w-4 rounded border-border"
            />
            <label htmlFor="halal" className="text-sm">Halal Only</label>
          </div>
        </div>
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array(6).fill(0).map((_, i) => (
            <div key={i} className="space-y-3">
              <Skeleton className="h-48 w-full rounded-xl" />
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {restaurants?.map((restaurant) => (
            <RestaurantCard key={restaurant.id} restaurant={restaurant} />
          ))}
        </div>
      )}
    </div>
  )
}

export default BrowsePage
