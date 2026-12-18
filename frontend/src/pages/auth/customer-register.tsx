import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { MapPicker } from '@/components/features/map-picker'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { User, Mail, Phone, Lock, MapPin, ArrowLeft, ArrowRight, Check, Loader2, ShoppingBag } from 'lucide-react'

function CustomerRegisterPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const [step, setStep] = useState(1)
  const [form, setForm] = useState({
    full_name: '', email: '', phone: '', password: '', password_confirm: '',
    latitude: null as number | null, longitude: null as number | null,
    street_address: '', city: '', address_label: 'Home',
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

  const mutation = useMutation({
    mutationFn: async () => {
      return api.post('/accounts/register/', {
        full_name: form.full_name, email: form.email, phone: form.phone,
        password: form.password, password_confirm: form.password_confirm,
        role: 'CUSTOMER', address: form.street_address, latitude: form.latitude,
        longitude: form.longitude, city: form.city, address_label: form.address_label,
      })
    },
    onSuccess: () => {
      toast({ title: 'Registration successful! Your account is waiting for admin approval — you can log in once it is approved.' })
      navigate('/customer/login')
    },
    onError: (err: any) => {
      const data = err.response?.data
      const msg = data?.error?.message || data?.detail || data?.email?.[0] || data?.phone?.[0] || 'Registration failed'
      toast({ title: typeof msg === 'string' ? msg : 'Registration failed' })
    },
  })

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-green-100 dark:bg-green-900/30">
          <ShoppingBag className="h-6 w-6 text-green-600 dark:text-green-400" />
        </div>
        <h1 className="text-2xl font-bold">Create Customer Account</h1>
        <p className="text-sm text-muted-foreground">Order halal food from the best restaurants</p>
      </div>
      <div className="flex items-center justify-center gap-2">
        {[1, 2, 3].map((s) => (
          <div key={s} className={`h-2 rounded-full transition-all ${s <= step ? 'bg-primary w-8' : 'bg-muted w-2'}`} />
        ))}
      </div>
      {step === 1 && (
        <div className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><User className="h-4 w-4" /> Full Name</label>
            <Input placeholder="John Doe" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            {errors.full_name && <p className="text-sm text-destructive">{errors.full_name}</p>}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium flex items-center gap-1.5"><Mail className="h-4 w-4" /> Email</label>
            <Input type="email" placeholder="you@email.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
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
          <h3 className="font-medium flex items-center gap-1.5"><MapPin className="h-4 w-4" /> Delivery Address (Optional)</h3>
          <p className="text-sm text-muted-foreground">You can skip this and add your address later.</p>
          <MapPicker onLocationSelect={(lat, lng) => setForm({ ...form, latitude: lat, longitude: lng })} />
          <Input placeholder="Address label (Home, Work)" value={form.address_label} onChange={(e) => setForm({ ...form, address_label: e.target.value })} />
          <Input placeholder="Street address" value={form.street_address} onChange={(e) => setForm({ ...form, street_address: e.target.value })} />
          <Input placeholder="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          <div className="flex gap-3">
            <Button variant="outline" className="flex-1" onClick={() => setStep(1)}><ArrowLeft className="mr-1.5 h-4 w-4" /> Back</Button>
            <Button className="flex-1" onClick={() => setStep(3)}>Next <ArrowRight className="ml-1.5 h-4 w-4" /></Button>
          </div>
        </div>
      )}
      {step === 3 && (
        <div className="space-y-4">
          <h3 className="font-medium">Review & Submit</h3>
          <div className="p-4 border rounded-xl space-y-2 text-sm">
            <p><span className="text-muted-foreground">Name:</span> {form.full_name}</p>
            <p><span className="text-muted-foreground">Email:</span> {form.email}</p>
            <p><span className="text-muted-foreground">Phone:</span> {form.phone}</p>
            {form.street_address && <p><span className="text-muted-foreground">Address:</span> {form.street_address}</p>}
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
        <Link to="/customer/login" className="text-primary hover:underline">Login</Link>
      </div>
    </div>
  )
}

export default CustomerRegisterPage
