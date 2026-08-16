import { useMemo } from 'react'
import { useCartStore } from '@/store/cart-store'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { CartItem } from '@/components/features/cart-item'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter } from '@/components/ui/card'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Trash2, ShoppingBag } from 'lucide-react'
import { formatCurrency } from '@/lib/utils'

function CartPage() {
  const navigate = useNavigate()
  const { t } = useTranslation()
  const { items, total, clearCart } = useCartStore()
  const { config } = usePlatformConfig()

  const deliveryFee = useMemo(() => (total >= config.free_delivery_threshold ? 0 : config.delivery_fee_base), [total, config])
  const tax = useMemo(() => total * (config.tax_percentage / 100), [total, config])
  const grandTotal = total + deliveryFee + tax

  if (items.length === 0) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <ShoppingBag className="h-16 w-16 mx-auto mb-4 text-muted-foreground" />
        <h1 className="text-2xl font-bold mb-2">{t('cart.empty')}</h1>
        <p className="text-muted-foreground mb-6">{t('cart.emptyHint')}</p>
        <Button asChild>
          <Link to="/browse">{t('cart.browseRestaurants')}</Link>
        </Button>
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">{t('cart.title')}</h1>
        <Button variant="ghost" size="sm" onClick={clearCart}>
          <Trash2 className="h-4 w-4 mr-2" />
          {t('common.clearAll')}
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-4">
          {items.map((item) => (
            <CartItem
              key={item.id}
              item={item}
            />
          ))}
        </div>

        <div>
          <Card>
            <CardContent className="p-6 space-y-4">
              <h3 className="font-semibold text-lg">{t('cart.orderSummary')}</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">{t('common.subtotal')}</span>
                  <span>{formatCurrency(total)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">{t('cart.deliveryFee')}</span>
                  <span>{deliveryFee === 0 ? t('common.free') : formatCurrency(deliveryFee)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">{t('cart.tax', { rate: config.tax_percentage })}</span>
                  <span>{formatCurrency(tax)}</span>
                </div>
                <div className="border-t border-border pt-2 flex justify-between font-semibold text-base">
                  <span>{t('common.total')}</span>
                  <span>{formatCurrency(grandTotal)}</span>
                </div>
              </div>
              {total < config.free_delivery_threshold && (
                <p className="text-xs text-muted-foreground">
                  {t('cart.freeDeliveryHint', { amount: formatCurrency(config.free_delivery_threshold - total) })}
                </p>
              )}
            </CardContent>
            <CardFooter className="p-6 pt-0">
              <Button className="w-full" onClick={() => navigate('/checkout')}>
                {t('cart.proceedToCheckout')}
              </Button>
            </CardFooter>
          </Card>
        </div>
      </div>
    </div>
  )
}

export default CartPage
