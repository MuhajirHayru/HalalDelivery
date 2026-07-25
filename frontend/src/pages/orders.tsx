import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { OrderTimeline } from '@/components/features/order-timeline'
import { api } from '@/lib/axios'
import { useTranslation } from 'react-i18next'
import { formatDistance, formatCurrency } from '@/lib/utils'
import { ClipboardList, ChevronRight } from 'lucide-react'

interface OrderItem {
  id: number
  restaurant: { id: number; name: string; image: string }
  status: string
  total: number
  createdAt: string
  estimatedDelivery: string
}

const statusSteps: { label: string; key: string }[] = [
  { label: 'Confirmed', key: 'confirmed' },
  { label: 'Preparing', key: 'preparing' },
  { label: 'Ready', key: 'ready' },
  { label: 'Picked Up', key: 'picked_up' },
  { label: 'Delivered', key: 'delivered' },
]

function OrdersPage() {
  const { t } = useTranslation()

  const { data: orders, isLoading } = useQuery({
    queryKey: ['orders'],
    queryFn: async () => {
      const response = await api.get('/orders/')
      return response.data.results as OrderItem[]
    },
  })

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">{t('common.orders')}</h1>

      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <Card key={i}>
              <CardContent className="p-6">
                <div className="animate-pulse space-y-3">
                  <div className="h-4 bg-muted rounded w-1/3" />
                  <div className="h-3 bg-muted rounded w-1/2" />
                  <div className="h-20 bg-muted rounded" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : orders && orders.length > 0 ? (
        <div className="space-y-4">
          {orders.map((order) => {
            const currentStatusIndex = statusSteps.findIndex((s) => s.key === order.status)
            const steps = statusSteps.map((step, index) => ({
              ...step,
              completed: index < currentStatusIndex,
              active: index === currentStatusIndex,
            }))

            return (
              <Card key={order.id} className="hover:shadow-lg transition-shadow">
                <CardContent className="p-0">
                  <Link to={`/order/${order.id}`} className="block">
                    <div className="flex items-start gap-4 p-6">
                      <div className="h-16 w-16 rounded-lg overflow-hidden bg-muted">
                        <img
                          src={order.restaurant.image || '/placeholder-restaurant.jpg'}
                          alt={order.restaurant.name}
                          className="h-full w-full object-cover"
                        />
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="font-semibold">{order.restaurant.name}</h3>
                            <p className="text-sm text-muted-foreground">
                              {formatDistance(new Date(order.createdAt).getTime() / 1000)}
                            </p>
                          </div>
                          <div className="text-right">
                            <p className="font-semibold">{formatCurrency(order.total)}</p>
                            <Badge variant={order.status === 'delivered' ? 'default' : 'secondary'}>
                              {order.status.replace('_', ' ')}
                            </Badge>
                          </div>
                        </div>
                        <div className="mt-4">
                          <OrderTimeline status={order.status} steps={steps} />
                        </div>
                      </div>
                      <ChevronRight className="h-5 w-5 text-muted-foreground shrink-0" />
                    </div>
                  </Link>
                </CardContent>
              </Card>
            )
          })}
        </div>
      ) : (
        <div className="text-center py-16">
          <ClipboardList className="h-16 w-16 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg font-semibold mb-2">No orders yet</h3>
          <p className="text-muted-foreground mb-6">Start by exploring restaurants near you</p>
          <Button asChild>
            <Link to="/browse">Browse Restaurants</Link>
          </Button>
        </div>
      )}
    </div>
  )
}

export default OrdersPage
