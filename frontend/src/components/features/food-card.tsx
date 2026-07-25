import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Plus, Minus } from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { useCartStore } from '@/store/cart-store'

interface FoodCardProps {
  food: {
    id: number
    name: string
    description: string
    price: number
    image: string
    category: string
    isHalal: boolean
    popular: boolean
  }
  restaurantId?: number
  restaurantName?: string
}

function FoodCard({ food, restaurantId = 1, restaurantName = 'Restaurant' }: FoodCardProps) {
  const { items, addItem, updateQuantity, removeItem } = useCartStore()
  const cartItem = items.find((i) => i.foodItem === food.id)
  const quantity = cartItem?.quantity ?? 0

  const addToCart = () => {
    addItem({
      id: food.id,
      foodItem: food.id,
      name: food.name,
      price: food.price,
      image: food.image,
      restaurantName,
      restaurantId,
    })
  }

  const decreaseQuantity = () => {
    if (quantity <= 1) {
      removeItem(food.id)
    } else {
      updateQuantity(food.id, quantity - 1)
    }
  }

  return (
    <div className="rounded-xl border border-border bg-card overflow-hidden hover:shadow-lg transition-shadow">
      <div className="relative aspect-[4/3]">
        <img
          src={food.image || '/placeholder-food.jpg'}
          alt={food.name}
          className="h-full w-full object-cover"
        />
        {food.popular && (
          <Badge className="absolute top-2 left-2 bg-secondary text-secondary-foreground">
            Popular
          </Badge>
        )}
      </div>
      <div className="p-4">
        <div className="flex items-start justify-between gap-2 mb-1">
          <h3 className="font-semibold line-clamp-1">{food.name}</h3>
          {food.isHalal && (
            <Badge variant="outline" className="shrink-0 text-xs">
              Halal
            </Badge>
          )}
        </div>
        <p className="text-sm text-muted-foreground line-clamp-2 mb-3">
          {food.description}
        </p>
        <div className="flex items-center justify-between">
          <span className="font-bold text-primary">{formatCurrency(food.price)}</span>
          <div className="flex items-center gap-2">
            {quantity > 0 && (
              <>
                <Button
                  size="icon"
                  variant="outline"
                  className="h-8 w-8"
                  onClick={decreaseQuantity}
                >
                  <Minus className="h-3 w-3" />
                </Button>
                <span className="w-4 text-center text-sm">{quantity}</span>
              </>
            )}
            <Button
              size="icon"
              className="h-8 w-8"
              onClick={addToCart}
            >
              <Plus className="h-3 w-3" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}

export { FoodCard }
