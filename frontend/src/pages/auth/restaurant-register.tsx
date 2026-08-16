import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { Store, User, Mail, Phone, Lock, ArrowLeft, ArrowRight, Check, Loader2 } from 'lucide-react'

const CUISINE_OPTIONS = [
  'Ethiopian', 'Eritrean', 'Somali', 'Lebanese', 'Turkish', 'Indian', 'Chinese',
  'Italian', 'American', 'Mediterranean', 'Halal Grill', 'Biryani', 'Vegan', 'Seafood', 'Desserts',
]

function RestaurantRegisterPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const [step, setStep] = useState(1)
  const [form, setForm] = useState({
    full_name: '', email: '', phone: '', password: '', password_confirm: '',
    restaurant_name: '', restaurant_description: '', cuisine_types: [] as string[],
    latitude: null as number | null, longitude: null as number | null,
  })
  const [errors, setErrors] = useState<Record<string, string>>({})

  const validateStep1 = () => {
    const errs: Record<string, string> = {}
    if (!form.full_name.trim()) errs.full_name = 'Full name is required'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) errs.email = 'Invalid email'
    if (form.phone.length < 10) errs.phone = 'Valid phone required'
    if (form.password.length < 8) errs.password = 'Min 8 characters'
    if (form.password !== form.password_confirm) errs.password_confirm = 'Passwords do not match'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const validateStep2 = () => {
    const errs: Record<string, string> = {}
    if (!form.restaurant_name.trim()) errs.restaurant_name = 'Restaurant name is required'
    if (form.cuisine_types.length === 0) errs.cuisine_types = 'Select at least one cuisine type'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const mutation = useMutation({
    mutationFn: async () => {
      return api.post('/accounts/register/', {
        full_name: form.full_name, email: form.email, phone: form.phone,
        password: form.password, password_confirm: form.password_confirm,
        role: 'RESTAURANT_OWNER', restaurant_name: form.restaurant_name,
        restaurant_description: form.restaurant_description,
        cuisine_types: form.cuisine_types,
      })
    },
    onSuccess: () => {
      toast({ title: 'Registration successful! Please login.' })
      navigate('/restaurant/login')
    },
    onError: (err: any) => {
      const data = err.response?.data
      const msg = data?.error?.message || data?.detail || data?.email?.[0] || 'Registration failed'
      toast({ title: typeof msg === 'string' ? msg : 'Registration failed' })
    },
  })

  const toggleCuisine = (c: string) => {
    setForm((prev) => ({
      ...prev,
      cuisine_types: prev.cuisine_types.includes(c)
        ? prev.cuisine_types.filter((x) => x !== c)
        : [...prev.cuisine_types, c],
    }))
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-orange-100 dark:bg-orange-900/30">
          <Store className="h-6 w-6 text-orange-600 dark:text-orange-400" />
        </div>
        <h1 className="text-2xl font-bold">Register Your Restaurant</h1>
        <p className="text-sm text-muted-foreground">Start receiving orders from thousands of customers</p>
      </div>
      <div className="flex items-center justify-center gap-2">
        {[1, 2, 3].map((s) => (
          <div key={s} className={`h-2 rounded-full transition-all ${s <= step ? 'bg-primary w-8' : 'bg-muted w-2'}`} />
        ))}
      </div>
      {step === 1 && (
        <div className="space-y-4">
          <h3 className="font-medium">Your Account</h3>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><User className="h-4 w-4" /> Full Name</label>
            <Input placeholder="John Doe" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            {errors.full_name && <p className="text-sm text-destructive">{errors.full_name}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><Mail className="h-4 w-4" /> Email</label>
            <Input type="email" placeholder="you@restaurant.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            {errors.email && <p className="text-sm text-destructive">{errors.email}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><Phone className="h-4 w-4" /> Phone</label>
            <Input type="tel" placeholder="+251 9XX XXX XXX" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            {errors.phone && <p className="text-sm text-destructive">{errors.phone}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><Lock className="h-4 w-4" /> Password</label>
            <Input type="password" placeholder="••••••••" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            {errors.password && <p className="text-sm text-destructive">{errors.password}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><Lock className="h-4 w-4" /> Confirm Password</label>
            <Input type="password" placeholder="••••••••" value={form.password_confirm} onChange={(e) => setForm({ ...form, password_confirm: e.target.value })} />
            {errors.password_confirm && <p className="text-sm text-destructive">{errors.password_confirm}</p>}
          </div>
          <Button className="w-full" onClick={() => { if (validateStep1()) setStep(2) }}>
            Next <ArrowRight className="ml-1.5 h-4 w-4" />
          </Button>
        </div>
      )}
      {step === 2 && (
        <div className="space-y-4">
          <h3 className="font-medium">Restaurant Details</h3>
          <div className="space-y-2">
            <label className="text-sm font-medium">Restaurant Name *</label>
            <Input placeholder="My Restaurant" value={form.restaurant_name} onChange={(e) => setForm({ ...form, restaurant_name: e.target.value })} />
            {errors.restaurant_name && <p className="text-sm text-destructive">{errors.restaurant_name}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Description</label>
            <Textarea placeholder="Tell us about your restaurant..." value={form.restaurant_description} onChange={(e) => setForm({ ...form, restaurant_description: e.target.value })} />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Cuisine Types *</label>
            <div className="flex flex-wrap gap-2">
              {CUISINE_OPTIONS.map((c) => (
                <button key={c} type="button" onClick={() => toggleCuisine(c)}
                  className={`rounded-full border px-3 py-1 text-sm transition-colors ${form.cuisine_types.includes(c) ? 'border-primary bg-primary text-primary-foreground' : 'border-border hover:border-primary/50'}`}>
                  {c}
                </button>
              ))}
            </div>
            {errors.cuisine_types && <p className="text-sm text-destructive">{errors.cuisine_types}</p>}
          </div>
          <div className="flex gap-3">
            <Button variant="outline" className="flex-1" onClick={() => setStep(1)}><ArrowLeft className="mr-1.5 h-4 w-4" /> Back</Button>
            <Button className="flex-1" onClick={() => { if (validateStep2()) setStep(3) }}>Next <ArrowRight className="ml-1.5 h-4 w-4" /></Button>
          </div>
        </div>
      )}
      {step === 3 && (
        <div className="space-y-4">
          <h3 className="font-medium">Review & Submit</h3>
          <div className="p-4 border rounded-xl space-y-2 text-sm">
            <p><span className="text-muted-foreground">Name:</span> {form.full_name}</p>
            <p><span className="text-muted-foreground">Email:</span> {form.email}</p>
            <p><span className="text-muted-foreground">Restaurant:</span> {form.restaurant_name}</p>
            {form.restaurant_description && <p><span className="text-muted-foreground">Description:</span> {form.restaurant_description}</p>}
            <div className="flex flex-wrap gap-1">{form.cuisine_types.map((c) => <span key={c} className="rounded-full bg-muted px-2 py-0.5 text-xs">{c}</span>)}</div>
          </div>
          <div className="flex gap-3">
            <Button variant="outline" className="flex-1" onClick={() => setStep(2)}><ArrowLeft className="mr-1.5 h-4 w-4" /> Back</Button>
            <Button className="flex-1" onClick={() => mutation.mutate()} disabled={mutation.isPending}>
              {mutation.isPending && <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />}
              <Check className="mr-1.5 h-4 w-4" /> Create Account
            </Button>
          </div>
        </div>
      )}
      <div className="text-center text-sm">
        <span className="text-muted-foreground">Already have an account? </span>
        <Link to="/restaurant/login" className="text-primary hover:underline">Login</Link>
      </div>
    </div>
  )
}

export default RestaurantRegisterPage
