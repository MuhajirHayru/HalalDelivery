import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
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
        <h1 className="text-2xl font-bold">Verify your email</h1>
        <p className="text-sm text-muted-foreground">
          Enter the 6-digit code sent to your email
        </p>
      </div>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="space-y-2">
          <label className="text-sm font-medium">OTP Code</label>
          <Input type="text" placeholder="123456" maxLength={6} {...register('otp')} />
          {errors.otp && (
            <p className="text-sm text-destructive">{errors.otp.message}</p>
          )}
        </div>
        <Button type="submit" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? 'Verifying...' : 'Verify'}
        </Button>
      </form>
      <div className="text-center text-sm">
        <span className="text-muted-foreground">Didn't receive the code? </span>
        <button type="button" className="text-primary hover:underline">
          Resend
        </button>
      </div>
    </div>
  )
}

export default VerifyOtpPage
