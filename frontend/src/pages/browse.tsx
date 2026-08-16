import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { RestaurantCard } from '@/components/features/restaurant-card'
import { Skeleton } from '@/components/ui/skeleton'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { api } from '@/lib/axios'
import { Search, SlidersHorizontal, X } from 'lucide-react'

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
  }
}

function BrowsePage() {
  const { t } = useTranslation()
  const { config } = usePlatformConfig()
  const [searchQuery, setSearchQuery] = useState('')
  const [appliedSearch, setAppliedSearch] = useState('')
  const [selectedCuisine, setSelectedCuisine] = useState<string>('')
  const [halalOnly, setHalalOnly] = useState(false)
  const [showFilters, setShowFilters] = useState(false)

  const cuisines = ['All', ...config.cuisine_types]

  const { data: allRestaurants, isLoading } = useQuery({
    queryKey: ['restaurants'],
    queryFn: async () => {
      const response = await api.get('/restaurants/')
      const raw: any[] = response.data.results || []
      return raw.map(mapRestaurant)
    },
  })

  const filteredRestaurants = useMemo(() => {
    if (!allRestaurants) return []
    let result = allRestaurants

    if (appliedSearch) {
      const query = appliedSearch.toLowerCase()
      result = result.filter(
        (r) =>
          r.name.toLowerCase().includes(query) ||
          r.cuisine.toLowerCase().includes(query)
      )
    }

    if (selectedCuisine && selectedCuisine !== 'All') {
      result = result.filter((r) => r.cuisine.toLowerCase().includes(selectedCuisine.toLowerCase()))
    }

    if (halalOnly) {
      result = result.filter((r) => r.isHalal)
    }

    return result
  }, [allRestaurants, appliedSearch, selectedCuisine, halalOnly])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    setAppliedSearch(searchQuery)
  }

  const activeFilterCount = (selectedCuisine && selectedCuisine !== 'All' ? 1 : 0) + (halalOnly ? 1 : 0)

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">{t('browse.title')}</h1>
        <p className="text-muted-foreground">{t('browse.subtitle')}</p>
      </div>

      <form onSubmit={handleSearch} className="flex gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={t('common.searchPlaceholder')}
            className="pl-9"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => { setSearchQuery(''); setAppliedSearch('') }}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
        <Button type="submit" variant="default" className="gap-2">
          <Search className="h-4 w-4" />
          {t('browse.search')}
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => setShowFilters(!showFilters)}
          className="gap-2 relative"
        >
          <SlidersHorizontal className="h-4 w-4" />
          {t('browse.filters')}
          {activeFilterCount > 0 && (
            <span className="absolute -top-2 -right-2 h-5 w-5 rounded-full bg-primary text-primary-foreground text-xs flex items-center justify-center">
              {activeFilterCount}
            </span>
          )}
        </Button>
      </form>

      {showFilters && (
        <div className="glass rounded-xl p-4 mb-6 space-y-4">
          <div>
            <p className="text-sm font-medium mb-2">{t('browse.cuisine')}</p>
            <div className="flex flex-wrap gap-2">
              {cuisines.map((cuisine) => (
                <Badge
                  key={cuisine}
                  variant={(selectedCuisine || 'All') === cuisine ? 'default' : 'outline'}
                  className="cursor-pointer"
                  onClick={() => setSelectedCuisine(cuisine === 'All' ? '' : cuisine)}
                >
                  {cuisine}
                </Badge>
              ))}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="halal"
              checked={halalOnly}
              onChange={(e) => setHalalOnly(e.target.checked)}
              className="h-4 w-4 rounded border-border"
            />
            <label htmlFor="halal" className="text-sm">{t('browse.halalOnly')}</label>
          </div>
          {activeFilterCount > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => { setSelectedCuisine(''); setHalalOnly(false) }}
              className="text-destructive"
            >
              {t('common.clearFilters')}
            </Button>
          )}
        </div>
      )}

      {appliedSearch || selectedCuisine || halalOnly ? (
        <p className="text-sm text-muted-foreground mb-4">
          {t('browse.found', { count: filteredRestaurants.length })}
          {appliedSearch && <> for "{appliedSearch}"</>}
        </p>
      ) : null}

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
      ) : filteredRestaurants.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredRestaurants.map((restaurant) => (
            <RestaurantCard key={restaurant.id} restaurant={restaurant} />
          ))}
        </div>
      ) : (
        <div className="text-center py-16">
          <Search className="h-16 w-16 mx-auto mb-4 text-muted-foreground opacity-50" />
          <h3 className="text-lg font-semibold mb-2">{t('browse.noResults')}</h3>
          <p className="text-muted-foreground mb-4">{t('browse.noResultsHint')}</p>
          <Button variant="outline" onClick={() => { setSearchQuery(''); setAppliedSearch(''); setSelectedCuisine(''); setHalalOnly(false) }}>
            {t('common.clearFilters')}
          </Button>
        </div>
      )}
    </div>
  )
}

export default BrowsePage
