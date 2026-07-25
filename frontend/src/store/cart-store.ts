import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface CartItem {
  id: number
  foodItem: number
  name: string
  price: number
  quantity: number
  image: string
  restaurantName: string
  restaurantId: number
}

interface CartState {
  items: CartItem[]
  addItem: (item: Omit<CartItem, 'quantity'>) => void
  removeItem: (foodItemId: number) => void
  updateQuantity: (foodItemId: number, quantity: number) => void
  clearCart: () => void
  total: number
  count: number
}

const useCartStore = create<CartState>()(
  persist(
    (set, get) => ({
      items: [],
      addItem: (item) =>
        set((state) => {
          const existing = state.items.find(
            (i) => i.foodItem === item.foodItem && i.restaurantId === item.restaurantId
          )
          if (existing) {
            return {
              items: state.items.map((i) =>
                i.foodItem === item.foodItem && i.restaurantId === item.restaurantId
                  ? { ...i, quantity: i.quantity + 1 }
                  : i
              ),
            }
          }
          return { items: [...state.items, { ...item, quantity: 1 }] }
        }),
      removeItem: (foodItemId) =>
        set((state) => ({
          items: state.items.filter((i) => i.foodItem !== foodItemId),
        })),
      updateQuantity: (foodItemId, quantity) =>
        set((state) => ({
          items:
            quantity <= 0
              ? state.items.filter((i) => i.foodItem !== foodItemId)
              : state.items.map((i) => (i.foodItem === foodItemId ? { ...i, quantity } : i)),
        })),
      clearCart: () => set({ items: [] }),
      get total() {
        return get().items.reduce((sum, item) => sum + item.price * item.quantity, 0)
      },
      get count() {
        return get().items.reduce((sum, item) => sum + item.quantity, 0)
      },
    }),
    {
      name: 'halal-cart',
    }
  )
)

export { useCartStore }
