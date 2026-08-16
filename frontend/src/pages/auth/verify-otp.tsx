import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'

const otpSchema = z.object({
  otp: z.string().length(6, 'OTP must be 6 digits'),
})

type OtpForm = z.infer<typeof otpSchema>

function VerifyOtpPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { toast } = useToast()

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<OtpForm>({
    resolver: zodResolver(otpSchema),
  })

  const verifyMutation = useMutation({
    mutationFn: async (data: OtpForm) => {
      const response = await api.post('/auth/verify-otp/', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Email verified successfully!')
      navigate('/browse')
    },
    onError: () => {
      toast.error('Invalid OTP. Please try again.')
    },
  })

  const onSubmit = (data: OtpForm) => {
    verifyMutation.mutate(data)
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2 text-center">
        <h1 className="text-2xl font-bold">{t('auth.verifyTitle')}</h1>
        <p className="text-sm text-muted-foreground">
          {t('auth.verifySubtitle')}
        </p>
      </div>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="space-y-2">
          <label className="text-sm font-medium">{t('auth.otpCode')}</label>
          <Input type="text" placeholder={t('auth.otpPlaceholder')} maxLength={6} {...register('otp')} />
          {errors.otp && (
            <p className="text-sm text-destructive">{errors.otp.message}</p>
          )}
        </div>
        <Button type="submit" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? t('auth.verifying') : t('auth.verify')}
        </Button>
      </form>
      <div className="text-center text-sm">
        <span className="text-muted-foreground">{t('auth.resendQuestion')}</span>
        <button type="button" className="text-primary hover:underline">
          {t('auth.resend')}
        </button>
      </div>
    </div>
  )
}

export default VerifyOtpPage
