import { Link } from 'react-router-dom'
import { Star, Clock, MapPin } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Rating } from '@/components/features/rating'
import { useTranslation } from 'react-i18next'
import { motion } from 'framer-motion'

interface RestaurantCardProps {
  restaurant: {
    id: number
    name: string
    image: string
    cuisine: string
    rating: number
    reviewCount: number
    deliveryTime: number
    distance: number
    isHalal: boolean
  }
}

function RestaurantCard({ restaurant }: RestaurantCardProps) {
  if (!restaurant) return null
  const { t } = useTranslation()

  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ duration: 0.2 }}
      className="group"
    >
      <Link to={`/restaurant/${restaurant.id}`} className="block">
        <div className="rounded-xl border border-border bg-card overflow-hidden transition-all hover:shadow-lg">
          <div className="relative aspect-[4/3] overflow-hidden">
            <img
              src={restaurant.image || '/placeholder-restaurant.jpg'}
              alt={restaurant.name}
              className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
            />
            {restaurant.isHalal && (
              <Badge className="absolute top-2 left-2 bg-primary text-white">
                Halal
              </Badge>
            )}
          </div>
          <div className="p-4">
            <h3 className="font-semibold text-lg mb-1 line-clamp-1">{restaurant.name}</h3>
            <p className="text-sm text-muted-foreground mb-2">{restaurant.cuisine}</p>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1">
                <Rating value={restaurant.rating} />
                <span className="text-sm text-muted-foreground ml-1">
                  ({restaurant.reviewCount})
                </span>
              </div>
              <div className="flex items-center gap-3 text-sm text-muted-foreground">
                <span className="flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5" />
                  {restaurant.deliveryTime}m
                </span>
                <span className="flex items-center gap-1">
                  <MapPin className="h-3.5 w-3.5" />
                  {restaurant.distance}km
                </span>
              </div>
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  )
}

export { RestaurantCard }
