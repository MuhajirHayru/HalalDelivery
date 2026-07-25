import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Label } from '@/components/ui/label'
import { useCartStore } from '@/store/cart-store'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { MapPin, CreditCard, Wallet, Truck } from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'

const checkoutSchema = z.object({
  addressId: z.string().min(1, 'Please select an address'),
  paymentMethod: z.enum(['card', 'cash', 'wallet']),
  deliveryType: z.enum(['standard', 'express']),
  notes: z.string().optional(),
})

type CheckoutForm = z.infer<typeof checkoutSchema>

function CheckoutPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const { total, clearCart } = useCartStore()
  const deliveryFee = total >= 50 ? 0 : 5.99
  const tax = total * 0.08
  const grandTotal = total + deliveryFee + tax

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<CheckoutForm>({
    resolver: zodResolver(checkoutSchema),
    defaultValues: {
      paymentMethod: 'card',
      deliveryType: 'standard',
    },
  })

  const paymentMethod = watch('paymentMethod')

  const placeOrderMutation = useMutation({
    mutationFn: async (data: CheckoutForm) => {
      const response = await api.post('/orders/', {
        ...data,
        addressId: parseInt(data.addressId),
      })
      return response.data
    },
    onSuccess: (data) => {
      clearCart()
      navigate(`/order/${data.id}`)
    },
    onError: () => {
      toast.error('Failed to place order. Please try again.')
    },
  })

  const onSubmit = (data: CheckoutForm) => {
    placeOrderMutation.mutate(data)
  }

  const addresses = [
    { id: '1', label: 'Home', address: '123 Main St, City' },
    { id: '2', label: 'Work', address: '456 Office Blvd, City' },
  ]

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Checkout</h1>

      <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-5 w-5" />
                Delivery Address
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <RadioGroup onValueChange={(v) => register('addressId').onChange({ target: { value: v } })} defaultValue="1">
                {addresses.map((addr) => (
                  <div key={addr.id} className="flex items-center space-x-3 border border-border rounded-lg p-4">
                    <RadioGroupItem value={addr.id} id={addr.id} />
                    <Label htmlFor={addr.id} className="flex-1 cursor-pointer">
                      <div className="font-medium">{addr.label}</div>
                      <div className="text-sm text-muted-foreground">{addr.address}</div>
                    </Label>
                  </div>
                ))}
              </RadioGroup>
              {errors.addressId && (
                <p className="text-sm text-destructive">{errors.addressId.message}</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="h-5 w-5" />
                Payment Method
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RadioGroup
                onValueChange={(v) => register('paymentMethod').onChange({ target: { value: v } })}
                defaultValue="card"
              >
                <div className="grid grid-cols-3 gap-4">
                  {[
                    { value: 'card', label: 'Card', icon: CreditCard },
                    { value: 'cash', label: 'Cash', icon: Wallet },
                    { value: 'wallet', label: 'Wallet', icon: Wallet },
                  ].map((method) => (
                    <div key={method.value} className="flex items-center space-x-2 border border-border rounded-lg p-4 cursor-pointer hover:bg-accent">
                      <RadioGroupItem value={method.value} id={`payment-${method.value}`} />
                      <Label htmlFor={`payment-${method.value}`} className="flex items-center gap-2 cursor-pointer">
                        <method.icon className="h-4 w-4" />
                        {method.label}
                      </Label>
                    </div>
                  ))}
                </div>
              </RadioGroup>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Truck className="h-5 w-5" />
                Delivery Type
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RadioGroup
                onValueChange={(v) => register('deliveryType').onChange({ target: { value: v } })}
                defaultValue="standard"
              >
                <div className="grid grid-cols-2 gap-4">
                  <div className="flex items-center space-x-2 border border-border rounded-lg p-4 cursor-pointer hover:bg-accent">
                    <RadioGroupItem value="standard" id="standard" />
                    <Label htmlFor="standard" className="cursor-pointer">
                      <div className="font-medium">Standard</div>
                      <div className="text-xs text-muted-foreground">30-45 min - Free</div>
                    </Label>
                  </div>
                  <div className="flex items-center space-x-2 border border-border rounded-lg p-4 cursor-pointer hover:bg-accent">
                    <RadioGroupItem value="express" id="express" />
                    <Label htmlFor="express" className="cursor-pointer">
                      <div className="font-medium">Express</div>
                      <div className="text-xs text-muted-foreground">15-20 min - $3.99</div>
                    </Label>
                  </div>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>
        </div>

        <div>
          <Card className="sticky top-24">
            <CardHeader>
              <CardTitle>Order Summary</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Subtotal</span>
                <span>{formatCurrency(total)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Delivery</span>
                <span>{deliveryFee === 0 ? 'Free' : formatCurrency(deliveryFee)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Tax</span>
                <span>{formatCurrency(tax)}</span>
              </div>
              <div className="border-t border-border pt-2 flex justify-between font-semibold text-base">
                <span>Total</span>
                <span>{formatCurrency(grandTotal)}</span>
              </div>
            </CardContent>
            <CardFooter className="flex flex-col gap-2">
              <Button type="submit" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? 'Placing Order...' : `Pay ${formatCurrency(grandTotal)}`}
              </Button>
              <Button variant="outline" asChild className="w-full">
                <Link to="/cart">Back to Cart</Link>
              </Button>
            </CardFooter>
          </Card>
        </div>
      </form>
    </div>
  )
}

export default CheckoutPage
