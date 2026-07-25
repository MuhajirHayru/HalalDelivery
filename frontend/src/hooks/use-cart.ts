import { useState, useEffect } from 'react'
import { api } from '@/lib/axios'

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

function useCart() {
  const [items, setItems] = useState<CartItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const saved = localStorage.getItem('cart')
    if (saved) {
      try {
        setItems(JSON.parse(saved))
      } catch {
        setItems([])
      }
    }
    setLoading(false)
  }, [])

  useEffect(() => {
    if (!loading) {
      localStorage.setItem('cart', JSON.stringify(items))
    }
  }, [items, loading])

  const addItem = (item: Omit<CartItem, 'quantity'>) => {
    setItems((prev) => {
      const existing = prev.find((i) => i.foodItem === item.foodItem && i.restaurantId === item.restaurantId)
      if (existing) {
        return prev.map((i) =>
          i.foodItem === item.foodItem && i.restaurantId === item.restaurantId
            ? { ...i, quantity: i.quantity + 1 }
            : i
        )
      }
      return [...prev, { ...item, quantity: 1 }]
    })
  }

  const updateQuantity = (foodItemId: number, quantity: number) => {
    if (quantity <= 0) {
      setItems((prev) => prev.filter((i) => i.foodItem !== foodItemId))
    } else {
      setItems((prev) => prev.map((i) => i.foodItem === foodItemId ? { ...i, quantity } : i))
    }
  }

  const removeItem = (foodItemId: number) => {
    setItems((prev) => prev.filter((i) => i.foodItem !== foodItemId))
  }

  const clearCart = () => setItems([])

  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0)
  const count = items.reduce((sum, item) => sum + item.quantity, 0)

  return { items, loading, addItem, updateQuantity, removeItem, clearCart, total, count }
}

export { useCart }
