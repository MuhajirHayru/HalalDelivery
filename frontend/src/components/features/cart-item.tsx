import { Minus, Plus, Trash2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useCartStore } from '@/store/cart-store'
import { formatCurrency } from '@/lib/utils'

interface CartItemProps {
  item: {
    id: number
    foodItem: number
    name: string
    price: number
    image: string
    quantity: number
    restaurantName: string
  }
}

function CartItem({ item }: CartItemProps) {
  const { updateQuantity, removeItem } = useCartStore()

  return (
    <div className="flex items-center gap-4 p-4 rounded-xl border border-border bg-card">
      <div className="h-16 w-16 rounded-lg overflow-hidden shrink-0 bg-muted">
        <img
          src={item.image || '/placeholder-food.jpg'}
          alt={item.name}
          className="h-full w-full object-cover"
        />
      </div>
      <div className="flex-1 min-w-0">
        <h4 className="font-medium text-sm truncate">{item.name}</h4>
        <p className="text-xs text-muted-foreground">{item.restaurantName}</p>
        <p className="text-sm font-semibold text-primary mt-1">
          {formatCurrency(item.price)}
        </p>
      </div>
      <div className="flex items-center gap-2">
        <Button
          size="icon"
          variant="outline"
          className="h-7 w-7"
          onClick={() => updateQuantity(item.foodItem, item.quantity - 1)}
        >
          <Minus className="h-3 w-3" />
        </Button>
        <span className="w-6 text-center text-sm">{item.quantity}</span>
        <Button
          size="icon"
          variant="outline"
          className="h-7 w-7"
          onClick={() => updateQuantity(item.foodItem, item.quantity + 1)}
        >
          <Plus className="h-3 w-3" />
        </Button>
        <Button
          size="icon"
          variant="ghost"
          className="h-7 w-7 text-destructive hover:text-destructive"
          onClick={() => removeItem(item.foodItem)}
        >
          <Trash2 className="h-3.5 w-3.5" />
        </Button>
      </div>
    </div>
  )
}

export { CartItem }
