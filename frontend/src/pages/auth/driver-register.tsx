import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { Bike, User, Mail, Phone, Lock, ArrowLeft, ArrowRight, Check, Loader2 } from 'lucide-react'

const VEHICLE_TYPES = ['Bicycle', 'Motorcycle', 'Car']

function DriverRegisterPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const [step, setStep] = useState(1)
  const [form, setForm] = useState({
    full_name: '', email: '', phone: '', password: '', password_confirm: '',
    vehicle_type: '', license_number: '',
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
        role: 'DELIVERY_RIDER',
      })
    },
    onSuccess: () => {
      toast({ title: 'Registration successful! Your application is pending approval.' })
      navigate('/driver/login')
    },
    onError: (err: any) => {
      const data = err.response?.data
      const msg = data?.error?.message || data?.detail || data?.email?.[0] || 'Registration failed'
      toast({ title: typeof msg === 'string' ? msg : 'Registration failed' })
    },
  })

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-blue-100 dark:bg-blue-900/30">
          <Bike className="h-6 w-6 text-blue-600 dark:text-blue-400" />
        </div>
        <h1 className="text-2xl font-bold">Become a Driver</h1>
        <p className="text-sm text-muted-foreground">Deliver food and earn money on your own schedule</p>
      </div>
      <div className="flex items-center justify-center gap-2">
        {[1, 2].map((s) => (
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
            <Input type="email" placeholder="driver@email.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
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
          <h3 className="font-medium">Vehicle Information</h3>
          <div className="space-y-2">
            <label className="text-sm font-medium">Vehicle Type</label>
            <div className="grid grid-cols-3 gap-2">
              {VEHICLE_TYPES.map((v) => (
                <button key={v} type="button" onClick={() => setForm({ ...form, vehicle_type: v })}
                  className={`rounded-lg border p-3 text-sm font-medium transition-colors ${form.vehicle_type === v ? 'border-primary bg-primary text-primary-foreground' : 'border-border hover:border-primary/50'}`}>
                  {v}
                </button>
              ))}
            </div>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">License Number</label>
            <Input placeholder="ABC-1234" value={form.license_number} onChange={(e) => setForm({ ...form, license_number: e.target.value })} />
          </div>
          <div className="flex gap-3">
            <Button variant="outline" className="flex-1" onClick={() => setStep(1)}><ArrowLeft className="mr-1.5 h-4 w-4" /> Back</Button>
            <Button className="flex-1" onClick={() => mutation.mutate()} disabled={mutation.isPending}>
              {mutation.isPending && <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />}
              <Check className="mr-1.5 h-4 w-4" /> Apply Now
            </Button>
          </div>
        </div>
      )}
      <div className="text-center text-sm">
        <span className="text-muted-foreground">Already have an account? </span>
        <Link to="/driver/login" className="text-primary hover:underline">Login</Link>
      </div>
    </div>
  )
}

export default DriverRegisterPage
