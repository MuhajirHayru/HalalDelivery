import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/axios'

interface Order {
  id: number
  restaurant: { id: number; name: string; image: string }
  status: string
  total: number
  createdAt: string
  estimatedDelivery: string
  items: { name: string; quantity: number; price: number }[]
}

function useOrders() {
  const queryClient = useQueryClient()

  const { data: orders, isLoading } = useQuery({
    queryKey: ['orders'],
    queryFn: async () => {
      const response = await api.get('/orders/')
      return response.data.results as Order[]
    },
  })

  const createOrder = useMutation({
    mutationFn: async (data: Record<string, unknown>) => {
      const response = await api.post('/orders/', data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['orders'] })
    },
  })

  const cancelOrder = useMutation({
    mutationFn: async (orderId: number) => {
      const response = await api.post(`/orders/${orderId}/cancel/`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['orders'] })
    },
  })

  return { orders, isLoading, createOrder, cancelOrder }
}

export { useOrders }
