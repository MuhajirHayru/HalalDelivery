import { useState, useEffect } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Card, CardContent } from '@/components/ui/card'
import { MapPicker } from '@/components/features/map-picker'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import {
  ShoppingBag,
  Store,
  Bike,
  ArrowLeft,
  ArrowRight,
  Check,
  MapPin,
  User,
  Mail,
  Phone,
  Lock,
  Loader2,
} from 'lucide-react'

type Role = 'CUSTOMER' | 'RESTAURANT_OWNER' | 'DELIVERY_RIDER'

interface Step1 {
  role: Role | null
}

interface Step2 {
  full_name: string
  email: string
  phone: string
  password: string
  password_confirm: string
}

interface Step3Customer {
  latitude: number | null
  longitude: number | null
  address_label: string
  street_address: string
}

interface Step3Restaurant {
  latitude: number | null
  longitude: number | null
  restaurant_name: string
  restaurant_description: string
  cuisine_types: string[]
}

interface Step3Rider {
  vehicle_type: string
  license_number: string
}

const CUISINE_OPTIONS = [
  'Ethiopian', 'Eritrean', 'Somali', 'Lebanese', 'Turkish',
  'Indian', 'Chinese', 'Italian', 'American', 'Mediterranean',
  'Halal Grill', 'Biryani', 'Vegan', 'Seafood', 'Desserts',
]

const VEHICLE_TYPES = ['Bicycle', 'Motorcycle', 'Car']

const ROLE_OPTIONS = [
  { key: 'CUSTOMER' as Role, icon: ShoppingBag, title: 'I want to order food', subtitle: 'Browse restaurants and get food delivered' },
  { key: 'RESTAURANT_OWNER' as Role, icon: Store, title: 'I own a restaurant', subtitle: 'Manage your menu and orders' },
  { key: 'DELIVERY_RIDER' as Role, icon: Bike, title: 'I want to deliver', subtitle: 'Earn money by delivering food' },
]

function RegisterPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { toast } = useToast()

  const [step, setStep] = useState(1)

  const [step1, setStep1] = useState<Step1>({ role: null })
  const [step2, setStep2] = useState<Step2>({
    full_name: '',
    email: '',
    phone: '',
    password: '',
    password_confirm: '',
  })
  const [step3Customer, setStep3Customer] = useState<Step3Customer>({
    latitude: null,
    longitude: null,
    address_label: '',
    street_address: '',
  })
  const [step3Restaurant, setStep3Restaurant] = useState<Step3Restaurant>({
    latitude: null,
    longitude: null,
    restaurant_name: '',
    restaurant_description: '',
    cuisine_types: [],
  })
  const [step3Rider, setStep3Rider] = useState<Step3Rider>({
    vehicle_type: '',
    license_number: '',
  })

  const [errors, setErrors] = useState<Record<string, string>>({})

  useEffect(() => {
    const saved = localStorage.getItem('theme')
    if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
      document.documentElement.classList.add('dark')
    }
  }, [])

  const validateStep2 = (): boolean => {
    const errs: Record<string, string> = {}
    if (!step2.full_name.trim()) errs.full_name = 'Full name is required'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(step2.email)) errs.email = 'Invalid email address'
    if (step2.phone.length < 10) errs.phone = 'Valid phone number is required'
    if (step2.password.length < 8) errs.password = 'Password must be at least 8 characters'
    if (step2.password !== step2.password_confirm) errs.password_confirm = 'Passwords do not match'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const validateStep3 = (): boolean => {
    const errs: Record<string, string> = {}
    if (step1.role === 'CUSTOMER') {
      if (step3Customer.latitude === null) errs.latitude = 'Please select a location on the map'
      if (!step3Customer.street_address.trim()) errs.street_address = 'Street address is required'
    } else if (step1.role === 'RESTAURANT_OWNER') {
      if (step3Restaurant.latitude === null) errs.latitude = 'Please select a location on the map'
      if (!step3Restaurant.restaurant_name.trim()) errs.restaurant_name = 'Restaurant name is required'
      if (step3Restaurant.cuisine_types.length === 0) errs.cuisine_types = 'Select at least one cuisine type'
    } else if (step1.role === 'DELIVERY_RIDER') {
      if (!step3Rider.vehicle_type) errs.vehicle_type = 'Select a vehicle type'
      if (!step3Rider.license_number.trim()) errs.license_number = 'License number is required'
    }
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleNext = () => {
    if (step === 1) {
      if (!step1.role) {
        setErrors({ role: 'Please select a role' })
        return
      }
      setErrors({})
      setStep(2)
    } else if (step === 2) {
      if (validateStep2()) setStep(3)
    } else if (step === 3) {
      if (validateStep3()) setStep(4)
    }
  }

  const handleBack = () => {
    setErrors({})
    setStep((s) => s - 1)
  }

  const toggleCuisine = (cuisine: string) => {
    setStep3Restaurant((prev) => ({
      ...prev,
      cuisine_types: prev.cuisine_types.includes(cuisine)
        ? prev.cuisine_types.filter((c) => c !== cuisine)
        : [...prev.cuisine_types, cuisine],
    }))
  }

  const registerMutation = useMutation({
    mutationFn: async () => {
      const base = {
        full_name: step2.full_name,
        email: step2.email,
        phone: step2.phone,
        password: step2.password,
        password_confirm: step2.password_confirm,
        role: step1.role!,
      }

      let payload: Record<string, unknown> = base

      if (step1.role === 'CUSTOMER') {
        payload = {
          ...base,
          address: step3Customer.street_address,
          latitude: step3Customer.latitude,
          longitude: step3Customer.longitude,
          city: 'Addis Ababa',
          address_label: step3Customer.address_label || 'Home',
        }
      } else if (step1.role === 'RESTAURANT_OWNER') {
        payload = {
          ...base,
          restaurant_name: step3Restaurant.restaurant_name,
          restaurant_description: step3Restaurant.restaurant_description,
          cuisine_types: step3Restaurant.cuisine_types,
          restaurant_lat: step3Restaurant.latitude,
          restaurant_lng: step3Restaurant.longitude,
        }
      } else if (step1.role === 'DELIVERY_RIDER') {
        payload = {
          ...base,
          vehicle_type: step3Rider.vehicle_type,
          license_number: step3Rider.license_number,
        }
      }

      const response = await api.post('/accounts/register/', payload)
      return response.data
    },
    onSuccess: (data: { status?: string }) => {
      // Customers and drivers start as PENDING until a super admin approves them.
      toast.success(
        data?.status === 'PENDING'
          ? 'Registration successful! Your account is waiting for admin approval — you can log in once it is approved.'
          : 'Registration successful! Please login.'
      )
      navigate('/login')
    },
    onError: (error: any) => {
      const data = error.response?.data
      const msg =
        data?.error?.message?.email?.[0] ||
        data?.error?.message?.phone?.[0] ||
        data?.error?.message?.password?.[0] ||
        data?.error?.message?.full_name?.[0] ||
        data?.error?.message ||
        data?.email?.[0] ||
        data?.phone?.[0] ||
        data?.password?.[0] ||
        data?.full_name?.[0] ||
        data?.detail ||
        data?.non_field_errors?.[0] ||
        'Registration failed. Please try again.'
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg))
    },
  })

  const roleKey = step1.role || 'CUSTOMER'

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <h1 className="text-2xl font-bold">{t('auth.registerTitle')}</h1>
        <p className="text-sm text-muted-foreground">{t('auth.registerSubtitle')}</p>
      </div>

      {/* Step indicator */}
      <div className="flex items-center justify-center gap-2">
        {[1, 2, 3, 4].map((s) => (
          <div
            key={s}
            className={`h-2 rounded-full transition-all ${
              s <= step ? 'bg-primary w-8' : 'bg-muted w-2'
            }`}
          />
        ))}
      </div>
      <p className="text-center text-xs text-muted-foreground">Step {step} of 4</p>

      {/* Step 1: Role Selection */}
      {step === 1 && (
        <div className="space-y-3">
          {ROLE_OPTIONS.map((opt) => {
            const Icon = opt.icon
            return (
              <Card
                key={opt.key}
                className={`cursor-pointer transition-all hover:border-primary ${
                  step1.role === opt.key ? 'border-primary bg-primary/5' : ''
                }`}
                onClick={() => {
                  setStep1({ role: opt.key })
                  setErrors({})
                }}
              >
                <CardContent className="flex items-center gap-4 p-4">
                  <div
                    className={`flex h-12 w-12 items-center justify-center rounded-lg ${
                      step1.role === opt.key
                        ? 'bg-primary text-primary-foreground'
                        : 'bg-muted text-muted-foreground'
                    }`}
                  >
                    <Icon className="h-6 w-6" />
                  </div>
                  <div className="flex-1">
                    <p className="font-medium">{opt.title}</p>
                    <p className="text-sm text-muted-foreground">{opt.subtitle}</p>
                  </div>
                  {step1.role === opt.key && (
                    <div className="flex h-6 w-6 items-center justify-center rounded-full bg-primary text-primary-foreground">
                      <Check className="h-4 w-4" />
                    </div>
                  )}
                </CardContent>
              </Card>
            )
          })}
          {errors.role && <p className="text-sm text-destructive text-center">{errors.role}</p>}
        </div>
      )}

      {/* Step 2: Basic Info */}
      {step === 2 && (
        <div className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <User className="h-4 w-4" /> Full Name
            </label>
            <Input
              placeholder="John Doe"
              value={step2.full_name}
              onChange={(e) => setStep2({ ...step2, full_name: e.target.value })}
            />
            {errors.full_name && <p className="text-sm text-destructive">{errors.full_name}</p>}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <Mail className="h-4 w-4" /> Email
            </label>
            <Input
              type="email"
              placeholder="you@example.com"
              value={step2.email}
              onChange={(e) => setStep2({ ...step2, email: e.target.value })}
            />
            {errors.email && <p className="text-sm text-destructive">{errors.email}</p>}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <Phone className="h-4 w-4" /> Phone
            </label>
            <Input
              type="tel"
              placeholder="+251 9XX XXX XXX"
              value={step2.phone}
              onChange={(e) => setStep2({ ...step2, phone: e.target.value })}
            />
            {errors.phone && <p className="text-sm text-destructive">{errors.phone}</p>}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <Lock className="h-4 w-4" /> Password
            </label>
            <Input
              type="password"
              placeholder="••••••••"
              value={step2.password}
              onChange={(e) => setStep2({ ...step2, password: e.target.value })}
            />
            {errors.password && <p className="text-sm text-destructive">{errors.password}</p>}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <Lock className="h-4 w-4" /> Confirm Password
            </label>
            <Input
              type="password"
              placeholder="••••••••"
              value={step2.password_confirm}
              onChange={(e) => setStep2({ ...step2, password_confirm: e.target.value })}
            />
            {errors.password_confirm && (
              <p className="text-sm text-destructive">{errors.password_confirm}</p>
            )}
          </div>
        </div>
      )}

      {/* Step 3: Role-specific */}
      {step === 3 && (
        <div className="space-y-4">
          {roleKey === 'CUSTOMER' && (
            <>
              <h3 className="font-medium flex items-center gap-1.5">
                <MapPin className="h-4 w-4" /> Where should we deliver?
              </h3>
              <MapPicker
                onLocationSelect={(lat, lng) =>
                  setStep3Customer({ ...step3Customer, latitude: lat, longitude: lng })
                }
              />
              {errors.latitude && <p className="text-sm text-destructive">{errors.latitude}</p>}

              <div className="space-y-2">
                <label className="text-sm font-medium">Address Label</label>
                <Input
                  placeholder="Home, Work, etc."
                  value={step3Customer.address_label}
                  onChange={(e) =>
                    setStep3Customer({ ...step3Customer, address_label: e.target.value })
                  }
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Street Address</label>
                <Input
                  placeholder="Bole Road, Addis Ababa"
                  value={step3Customer.street_address}
                  onChange={(e) =>
                    setStep3Customer({ ...step3Customer, street_address: e.target.value })
                  }
                />
                {errors.street_address && (
                  <p className="text-sm text-destructive">{errors.street_address}</p>
                )}
              </div>
            </>
          )}

          {roleKey === 'RESTAURANT_OWNER' && (
            <>
              <h3 className="font-medium flex items-center gap-1.5">
                <MapPin className="h-4 w-4" /> Where is your restaurant?
              </h3>
              <MapPicker
                onLocationSelect={(lat, lng) =>
                  setStep3Restaurant({ ...step3Restaurant, latitude: lat, longitude: lng })
                }
              />
              {errors.latitude && <p className="text-sm text-destructive">{errors.latitude}</p>}

              <div className="space-y-2">
                <label className="text-sm font-medium">Restaurant Name</label>
                <Input
                  placeholder="My Restaurant"
                  value={step3Restaurant.restaurant_name}
                  onChange={(e) =>
                    setStep3Restaurant({ ...step3Restaurant, restaurant_name: e.target.value })
                  }
                />
                {errors.restaurant_name && (
                  <p className="text-sm text-destructive">{errors.restaurant_name}</p>
                )}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Description</label>
                <Textarea
                  placeholder="Tell us about your restaurant..."
                  value={step3Restaurant.restaurant_description}
                  onChange={(e) =>
                    setStep3Restaurant({
                      ...step3Restaurant,
                      restaurant_description: e.target.value,
                    })
                  }
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Cuisine Types</label>
                <div className="flex flex-wrap gap-2">
                  {CUISINE_OPTIONS.map((cuisine) => (
                    <button
                      key={cuisine}
                      type="button"
                      onClick={() => toggleCuisine(cuisine)}
                      className={`rounded-full border px-3 py-1 text-sm transition-colors ${
                        step3Restaurant.cuisine_types.includes(cuisine)
                          ? 'border-primary bg-primary text-primary-foreground'
                          : 'border-border hover:border-primary/50'
                      }`}
                    >
                      {cuisine}
                    </button>
                  ))}
                </div>
                {errors.cuisine_types && (
                  <p className="text-sm text-destructive">{errors.cuisine_types}</p>
                )}
              </div>
            </>
          )}

          {roleKey === 'DELIVERY_RIDER' && (
            <>
              <h3 className="font-medium">Your vehicle info</h3>

              <div className="space-y-2">
                <label className="text-sm font-medium">Vehicle Type</label>
                <div className="grid grid-cols-3 gap-2">
                  {VEHICLE_TYPES.map((v) => (
                    <button
                      key={v}
                      type="button"
                      onClick={() => setStep3Rider({ ...step3Rider, vehicle_type: v })}
                      className={`rounded-lg border p-3 text-sm font-medium transition-colors ${
                        step3Rider.vehicle_type === v
                          ? 'border-primary bg-primary text-primary-foreground'
                          : 'border-border hover:border-primary/50'
                      }`}
                    >
                      {v}
                    </button>
                  ))}
                </div>
                {errors.vehicle_type && (
                  <p className="text-sm text-destructive">{errors.vehicle_type}</p>
                )}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">License Number</label>
                <Input
                  placeholder="ABC-1234"
                  value={step3Rider.license_number}
                  onChange={(e) =>
                    setStep3Rider({ ...step3Rider, license_number: e.target.value })
                  }
                />
                {errors.license_number && (
                  <p className="text-sm text-destructive">{errors.license_number}</p>
                )}
              </div>
            </>
          )}
        </div>
      )}

      {/* Step 4: Review */}
      {step === 4 && (
        <div className="space-y-4">
          <h3 className="font-medium">Review your information</h3>

          <Card>
            <CardContent className="space-y-3 p-4">
              <div className="flex justify-between">
                <span className="text-sm text-muted-foreground">Role</span>
                <span className="text-sm font-medium">
                  {ROLE_OPTIONS.find((r) => r.key === step1.role)?.title}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-muted-foreground">Name</span>
                <span className="text-sm font-medium">{step2.full_name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-muted-foreground">Email</span>
                <span className="text-sm font-medium">{step2.email}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-muted-foreground">Phone</span>
                <span className="text-sm font-medium">{step2.phone}</span>
              </div>
            </CardContent>
          </Card>

          {roleKey === 'CUSTOMER' && (
            <Card>
              <CardContent className="space-y-3 p-4">
                <h4 className="text-sm font-medium">Delivery Address</h4>
                {step3Customer.address_label && (
                  <p className="text-sm text-muted-foreground">{step3Customer.address_label}</p>
                )}
                <p className="text-sm">{step3Customer.street_address}</p>
                {step3Customer.latitude && (
                  <p className="text-xs text-muted-foreground">
                    {step3Customer.latitude.toFixed(5)}, {step3Customer.longitude?.toFixed(5)}
                  </p>
                )}
              </CardContent>
            </Card>
          )}

          {roleKey === 'RESTAURANT_OWNER' && (
            <Card>
              <CardContent className="space-y-3 p-4">
                <h4 className="text-sm font-medium">Restaurant</h4>
                <p className="text-sm font-medium">{step3Restaurant.restaurant_name}</p>
                {step3Restaurant.restaurant_description && (
                  <p className="text-sm text-muted-foreground">
                    {step3Restaurant.restaurant_description}
                  </p>
                )}
                <div className="flex flex-wrap gap-1">
                  {step3Restaurant.cuisine_types.map((c) => (
                    <span key={c} className="rounded-full bg-muted px-2 py-0.5 text-xs">
                      {c}
                    </span>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {roleKey === 'DELIVERY_RIDER' && (
            <Card>
              <CardContent className="space-y-3 p-4">
                <h4 className="text-sm font-medium">Vehicle</h4>
                <p className="text-sm">{step3Rider.vehicle_type}</p>
                <p className="text-sm text-muted-foreground">
                  License: {step3Rider.license_number}
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* Navigation */}
      <div className="flex gap-3">
        {step > 1 && (
          <Button type="button" variant="outline" onClick={handleBack} className="flex-1">
            <ArrowLeft className="mr-1.5 h-4 w-4" /> Back
          </Button>
        )}
        {step < 4 ? (
          <Button type="button" onClick={handleNext} className="flex-1">
            Next <ArrowRight className="ml-1.5 h-4 w-4" />
          </Button>
        ) : (
          <Button
            type="button"
            onClick={() => registerMutation.mutate()}
            disabled={registerMutation.isPending}
            className="flex-1"
          >
            {registerMutation.isPending ? (
              <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
            ) : (
              <Check className="mr-1.5 h-4 w-4" />
            )}
            Create Account
          </Button>
        )}
      </div>

      <div className="text-center text-sm">
        <span className="text-muted-foreground">Already have an account? </span>
        <Link to="/login" className="text-primary hover:underline">
          Login
        </Link>
      </div>
    </div>
  )
}

export default RegisterPage
