import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQuery } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Label } from '@/components/ui/label'
import { useCartStore } from '@/store/cart-store'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { useTranslation } from 'react-i18next'
import { MapPin, CreditCard, Wallet, Truck, Smartphone, Navigation } from 'lucide-react'
import { cn, formatCurrency } from '@/lib/utils'
import { LocationPicker } from '@/components/features/location-picker'

const checkoutSchema = z.object({
  addressId: z.string().min(1, 'Please select or enter an address'),
  paymentMethod: z.enum(['chapa', 'cash', 'wallet']),
  deliveryType: z.enum(['standard', 'express']),
  notes: z.string().optional(),
})

type CheckoutForm = z.infer<typeof checkoutSchema>

function CheckoutPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const { t } = useTranslation()
  const { items, total, clearCart } = useCartStore()
  const { config } = usePlatformConfig()
  const [processing, setProcessing] = useState(false)
  const [newAddressMode, setNewAddressMode] = useState(false)
  const [newAddressLabel, setNewAddressLabel] = useState('Home')
  const [newAddressText, setNewAddressText] = useState('')
  const [newAddressLat, setNewAddressLat] = useState('')
  const [newAddressLng, setNewAddressLng] = useState('')
  const [locating, setLocating] = useState(false)

  const useMyLocation = () => {
    if (!navigator.geolocation) {
      toast.error('Geolocation is not supported by your browser')
      return
    }
    setLocating(true)
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const lat = pos.coords.latitude.toFixed(6)
        const lng = pos.coords.longitude.toFixed(6)
        setNewAddressLat(lat)
        setNewAddressLng(lng)
        setNewAddressMode(true)
        setValue('addressId', 'new')
        try {
          const res = await fetch(
            `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lng}&format=json&addressdetails=1`
          )
          const data = await res.json()
          const addr = data.display_name || `${lat}, ${lng}`
          setNewAddressText(addr)
        } catch {
          setNewAddressText(`${lat}, ${lng}`)
        }
        setLocating(false)
      },
      (err) => {
        setLocating(false)
        if (err.code === 1) toast.error('Location permission denied. Please enable location access.')
        else toast.error('Unable to get your location. Please type it manually.')
      },
      { enableHighAccuracy: true, timeout: 10000 }
    )
  }

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<CheckoutForm>({
    resolver: zodResolver(checkoutSchema),
    defaultValues: {
      paymentMethod: 'chapa',
      deliveryType: 'standard',
    },
  })

  const deliveryType = watch('deliveryType')
  const deliveryFee = total >= config.free_delivery_threshold ? 0 : config.delivery_fee_base
  const expressFee = deliveryType === 'express' ? config.express_delivery_fee : 0
  const tax = total * (config.tax_percentage / 100)
  const grandTotal = total + deliveryFee + expressFee + tax

  const paymentMethod = watch('paymentMethod')

  const { data: addresses, refetch: refetchAddresses } = useQuery({
    queryKey: ['addresses'],
    queryFn: async () => {
      const response = await api.get('/locations/addresses/')
      return response.data.results || response.data
    },
  })

  const createAddressMutation = useMutation({
    mutationFn: async () => {
      return api.post('/locations/addresses/create/', {
        label: newAddressLabel,
        address: newAddressText,
        latitude: newAddressLat || null,
        longitude: newAddressLng || null,
      })
    },
  })

  const placeOrderMutation = useMutation({
    mutationFn: async (data: CheckoutForm) => {
      let addressText = newAddressText
      let lat: string | undefined
      let lng: string | undefined
      if (newAddressMode) {
        addressText = newAddressText
        lat = newAddressLat
        lng = newAddressLng
      } else if (data.addressId) {
        const selected = (addresses || []).find((a: any) => String(a.id) === data.addressId)
        if (selected) {
          addressText = selected.street_address || selected.address || ''
          lat = selected.latitude
          lng = selected.longitude
        }
      }
      const restaurantId = items[0]?.restaurantId
      const orderResponse = await api.post('/orders/', {
        restaurant: restaurantId,
        order_type: 'DELIVERY',
        address: addressText,
        delivery_location: { latitude: lat, longitude: lng, address: addressText },
        payment_method: data.paymentMethod.toUpperCase(),
        delivery_type: data.deliveryType,
        notes: data.notes || '',
        items: items.map((item: any) => ({
          food: item.foodItem || item.id,
          quantity: item.quantity,
          size: item.size || '',
          notes: item.notes || '',
        })),
      })
      return orderResponse.data
    },
    onSuccess: async (orderData) => {
      if (paymentMethod === 'chapa') {
        try {
          const payResponse = await api.post('/payments/chapa/initialize/', {
            order_id: orderData.id,
            amount: grandTotal,
            currency: config.currency,
          })
          const { checkout_url } = payResponse.data
          if (checkout_url) {
            clearCart()
            window.location.href = checkout_url
            return
          }
        } catch (payError: any) {
          toast.error(payError.response?.data?.error || 'Payment initialization failed')
          setProcessing(false)
          return
        }
      } else if (paymentMethod === 'wallet') {
        try {
          const walletResponse = await api.get('/wallets/')
          const wallet = walletResponse.data.results?.[0]
          if (!wallet) {
            toast.error('Wallet not available')
            setProcessing(false)
            return
          }
          await api.post(`/wallets/${wallet.id}/pay/`, {
            amount: grandTotal,
            order_id: orderData.id,
            reference: `order-${orderData.id}`,
          })
          clearCart()
          navigate(`/order/${orderData.id}`)
          return
        } catch (payError: any) {
          toast.error(payError.response?.data?.error || 'Wallet payment failed')
          setProcessing(false)
          return
        }
      }

      clearCart()
      navigate(`/order/${orderData.id}`)
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.error || 'Failed to place order. Please try again.')
      setProcessing(false)
    },
  })

  const onSubmit = async (data: CheckoutForm) => {
    setProcessing(true)
    if (newAddressMode) {
      if (!newAddressText.trim()) {
        toast.error('Please enter your delivery address')
        setProcessing(false)
        return
      }
      try {
        await createAddressMutation.mutateAsync()
        await refetchAddresses()
      } catch { /* address save is best-effort */ }
    }
    placeOrderMutation.mutate(data)
  }

  const paymentMethods = [
    { value: 'chapa', label: t('checkout.paymentMethods.chapa.label'), icon: Smartphone, desc: t('checkout.paymentMethods.chapa.desc') },
    { value: 'cash', label: t('checkout.paymentMethods.cash.label'), icon: Wallet, desc: t('checkout.paymentMethods.cash.desc') },
    { value: 'wallet', label: t('checkout.paymentMethods.wallet.label'), icon: CreditCard, desc: t('checkout.paymentMethods.wallet.desc') },
  ]

  const displayAddresses = addresses || []

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">{t('checkout.title')}</h1>

      <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-5 w-5" />
                {t('checkout.deliveryAddress')}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <RadioGroup
                onValueChange={(v) => {
                  if (v === 'new') {
                    setNewAddressMode(true)
                    setValue('addressId', 'new')
                  } else {
                    setNewAddressMode(false)
                    setValue('addressId', v)
                  }
                }}
                defaultValue=""
              >
                {displayAddresses.map((addr: any) => (
                  <div key={addr.id} className="flex items-center space-x-3 border border-border rounded-lg p-4">
                    <RadioGroupItem value={String(addr.id)} id={`addr-${addr.id}`} />
                    <Label htmlFor={`addr-${addr.id}`} className="flex-1 cursor-pointer">
                      <div className="font-medium">{addr.label || addr.address_type || 'Address'}</div>
                      <div className="text-sm text-muted-foreground">
                        {addr.street_address || addr.address}, {addr.city_name || addr.city || ''}
                      </div>
                    </Label>
                  </div>
                ))}
                <div className="flex items-center space-x-3 border border-border rounded-lg p-4">
                  <RadioGroupItem value="new" id="addr-new" />
                  <Label htmlFor="addr-new" className="flex-1 cursor-pointer font-medium">
                    New Address
                  </Label>
                </div>
              </RadioGroup>

              <Button type="button" variant="outline" className="w-full gap-2" onClick={useMyLocation} disabled={locating}>
                <Navigation className={`h-4 w-4 ${locating ? 'animate-spin' : ''}`} />
                {locating ? 'Getting your location...' : 'Use My Location'}
              </Button>

              {newAddressMode && (
                <div className="border border-primary/50 rounded-lg p-4 space-y-3 bg-primary/5">
                  <div>
                    <Label>Label</Label>
                    <select
                      value={newAddressLabel}
                      onChange={(e) => setNewAddressLabel(e.target.value)}
                      className="w-full h-10 rounded-md border border-input bg-transparent px-3 py-2 text-sm mt-1"
                    >
                      <option value="Home">Home</option>
                      <option value="Work">Work</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                  <div>
                    <Label>Address *</Label>
                    <Input
                      value={newAddressText}
                      onChange={(e) => setNewAddressText(e.target.value)}
                      placeholder="Street, building, apartment number"
                    />
                  </div>
                  <div>
                    <Label className="mb-1 block">Pick on map</Label>
                    <LocationPicker
                      latitude={newAddressLat}
                      longitude={newAddressLng}
                      onLocationChange={(lat, lng, addr) => {
                        setNewAddressLat(lat)
                        setNewAddressLng(lng)
                        setNewAddressText(addr)
                      }}
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <Label>Latitude</Label>
                      <Input value={newAddressLat} onChange={(e) => setNewAddressLat(e.target.value)} placeholder="9.03" />
                    </div>
                    <div>
                      <Label>Longitude</Label>
                      <Input value={newAddressLng} onChange={(e) => setNewAddressLng(e.target.value)} placeholder="38.74" />
                    </div>
                  </div>
                </div>
              )}

              {!newAddressMode && errors.addressId && (
                <p className="text-sm text-destructive">{errors.addressId.message}</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="h-5 w-5" />
                {t('checkout.paymentMethod')}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RadioGroup
                onValueChange={(v) => register('paymentMethod').onChange({ target: { value: v } })}
                defaultValue="chapa"
              >
                <div className="grid grid-cols-3 gap-4">
                  {paymentMethods.map((method) => (
                    <div key={method.value} className={cn(
                      "flex flex-col items-center space-y-2 border rounded-lg p-4 cursor-pointer transition-colors",
                      paymentMethod === method.value
                        ? "border-primary bg-primary/5"
                        : "border-border hover:bg-accent"
                    )}>
                      <RadioGroupItem value={method.value} id={`payment-${method.value}`} className="sr-only" />
                      <Label htmlFor={`payment-${method.value}`} className="flex flex-col items-center gap-2 cursor-pointer">
                        <method.icon className={cn(
                          "h-6 w-6",
                          paymentMethod === method.value ? "text-primary" : "text-muted-foreground"
                        )} />
                        <div className="text-center">
                          <div className="font-medium text-sm">{method.label}</div>
                          <div className="text-xs text-muted-foreground">{method.desc}</div>
                        </div>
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
                {t('checkout.deliveryType')}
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
                      <div className="font-medium">{t('checkout.standard.label')}</div>
                      <div className="text-xs text-muted-foreground">
                        {t('checkout.standard.description', {
                          min: config.standard_delivery.min_minutes,
                          max: config.standard_delivery.max_minutes,
                        })}
                      </div>
                    </Label>
                  </div>
                  <div className="flex items-center space-x-2 border border-border rounded-lg p-4 cursor-pointer hover:bg-accent">
                    <RadioGroupItem value="express" id="express" />
                    <Label htmlFor="express" className="cursor-pointer">
                      <div className="font-medium">{t('checkout.expressLabel.label')}</div>
                      <div className="text-xs text-muted-foreground">
                        {t('checkout.expressLabel.description', {
                          min: config.express_delivery.min_minutes,
                          max: config.express_delivery.max_minutes,
                          fee: formatCurrency(config.express_delivery_fee),
                        })}
                      </div>
                    </Label>
                  </div>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>{t('checkout.orderNotes')}</CardTitle>
            </CardHeader>
            <CardContent>
              <textarea
                {...register('notes')}
                placeholder={t('checkout.orderNotesPlaceholder')}
                className="w-full p-3 border border-border rounded-lg bg-background text-foreground min-h-[80px]"
              />
            </CardContent>
          </Card>
        </div>

        <div>
          <Card className="sticky top-24">
            <CardHeader>
              <CardTitle>{t('checkout.orderSummary')}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t('common.subtotal')} ({items?.length || 0})</span>
                <span>{formatCurrency(total)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t('checkout.delivery')}</span>
                <span>{deliveryFee === 0 ? t('common.free') : formatCurrency(deliveryFee)}</span>
              </div>
              {expressFee > 0 && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">{t('checkout.express')}</span>
                  <span>{formatCurrency(expressFee)}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span className="text-muted-foreground">{t('cart.tax', { rate: config.tax_percentage })}</span>
                <span>{formatCurrency(tax)}</span>
              </div>
              <div className="border-t border-border pt-2 flex justify-between font-semibold text-base">
                <span>{t('common.total')}</span>
                <span>{formatCurrency(grandTotal)}</span>
              </div>
            </CardContent>
            <CardFooter className="flex flex-col gap-2">
              <Button type="submit" className="w-full" disabled={processing}>
                {processing ? t('common.processing') : t('checkout.pay', { amount: formatCurrency(grandTotal) })}
              </Button>
              <Button variant="outline" asChild className="w-full">
                <Link to="/cart">{t('checkout.backToCart')}</Link>
              </Button>
            </CardFooter>
          </Card>
        </div>
      </form>
    </div>
  )
}

export default CheckoutPage
