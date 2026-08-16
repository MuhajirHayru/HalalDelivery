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

const computeTotal = (items: CartItem[]) => items.reduce((sum, item) => sum + item.price * item.quantity, 0)
const computeCount = (items: CartItem[]) => items.reduce((sum, item) => sum + item.quantity, 0)

const useCartStore = create<CartState>()(
  persist(
    (set) => ({
      items: [],
      addItem: (item) =>
        set((state) => {
          const existing = state.items.find(
            (i) => i.foodItem === item.foodItem && i.restaurantId === item.restaurantId
          )
          const items = existing
            ? state.items.map((i) =>
                i.foodItem === item.foodItem && i.restaurantId === item.restaurantId
                  ? { ...i, quantity: i.quantity + 1 }
                  : i
              )
            : [...state.items, { ...item, quantity: 1 }]
          return { items, total: computeTotal(items), count: computeCount(items) }
        }),
      removeItem: (foodItemId) =>
        set((state) => {
          const items = state.items.filter((i) => i.foodItem !== foodItemId)
          return { items, total: computeTotal(items), count: computeCount(items) }
        }),
      updateQuantity: (foodItemId, quantity) =>
        set((state) => {
          const items =
            quantity <= 0
              ? state.items.filter((i) => i.foodItem !== foodItemId)
              : state.items.map((i) => (i.foodItem === foodItemId ? { ...i, quantity } : i))
          return { items, total: computeTotal(items), count: computeCount(items) }
        }),
      clearCart: () => set({ items: [], total: 0, count: 0 }),
      total: 0,
      count: 0,
    }),
    {
      name: 'halal-cart',
      merge: (persisted, current) => {
        const items = ((persisted as any)?.items ?? current.items) as CartItem[]
        return { ...current, ...(persisted as object), items, total: computeTotal(items), count: computeCount(items) }
      },
    }
  )
)

export { useCartStore }
