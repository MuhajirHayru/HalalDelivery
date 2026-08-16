import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Avatar } from '@/components/ui/avatar'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/axios'
import { useToast } from '@/components/ui/toast'
import { Camera, MapPin } from 'lucide-react'

const profileSchema = z.object({
  full_name: z.string().min(2),
  phone: z.string().min(10),
})

type ProfileForm = z.infer<typeof profileSchema>

function ProfilePage() {
  const { t } = useTranslation()
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const { data: user } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const response = await api.get('/accounts/users/me/')
      return response.data
    },
  })

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: { full_name: '', phone: '' },
  })

  useEffect(() => {
    if (user) {
      reset({ full_name: user.full_name || '', phone: user.phone || '' })
    }
  }, [user, reset])

  const updateMutation = useMutation({
    mutationFn: async (data: ProfileForm) => {
      const response = await api.patch('/accounts/users/me/', data)
      return response.data
    },
    onSuccess: () => {
      toast.success(t('profile.updateSuccess'))
      queryClient.invalidateQueries({ queryKey: ['profile'] })
    },
  })

  const onSubmit = (data: ProfileForm) => {
    updateMutation.mutate(data)
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">{t('profile.title')}</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <Card>
          <CardContent className="p-6 text-center">
            <div className="relative inline-block">
              <Avatar className="h-24 w-24 mx-auto">
                {user?.avatar ? (
                  <img src={user.avatar} alt={user.full_name} />
                ) : (
                  <div className="h-full w-full flex items-center justify-center bg-primary/10 text-primary text-2xl">
                    {user?.full_name?.charAt(0) || 'U'}
                  </div>
                )}
              </Avatar>
              <Button
                size="icon"
                variant="secondary"
                className="absolute -bottom-2 -right-2 h-8 w-8 rounded-full"
              >
                <Camera className="h-4 w-4" />
              </Button>
            </div>
            <h2 className="mt-4 font-semibold text-lg">{user?.full_name}</h2>
            <p className="text-sm text-muted-foreground">{user?.email}</p>
            <Badge className="mt-2" variant="secondary">
              {user?.role}
            </Badge>
          </CardContent>
        </Card>

        <div className="md:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>{t('profile.personalInfo')}</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('profile.fullName')}</label>
                  <Input {...register('full_name')} />
                  {errors.full_name && (
                    <p className="text-sm text-destructive">{errors.full_name.message}</p>
                  )}
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('profile.phone')}</label>
                  <Input {...register('phone')} />
                  {errors.phone && (
                    <p className="text-sm text-destructive">{errors.phone.message}</p>
                  )}
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">{t('profile.email')}</label>
                  <Input value={user?.email || ''} disabled />
                </div>
                <Button type="submit" disabled={isSubmitting}>
                  {isSubmitting ? t('common.saving') : t('common.save')}
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card className="mt-6">
            <CardHeader>
              <CardTitle>{t('profile.savedAddresses')}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {user?.addresses?.map((address: { id: number; label: string; address: string }) => (
                  <div key={address.id} className="flex items-center justify-between p-4 rounded-xl border border-border">
                    <div className="flex items-center gap-3">
                      <MapPin className="h-5 w-5 text-primary" />
                      <div>
                        <p className="font-medium">{address.label}</p>
                        <p className="text-sm text-muted-foreground">{address.address}</p>
                      </div>
                    </div>
                    <Button variant="ghost" size="sm">{t('common.edit')}</Button>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

export default ProfilePage
