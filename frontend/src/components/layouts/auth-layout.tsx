import { Outlet } from 'react-router-dom'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'

function AuthLayout() {
  const { t } = useTranslation()

  return (
    <div className="min-h-screen flex">
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary/20 via-primary/10 to-secondary/20 relative overflow-hidden">
        <div className="absolute inset-0 bg-[url('data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%20200%20200%22%3E%3Ccircle%20cx%3D%2250%22%20cy%3D%2250%22%20r%3D%2230%22%20fill%3D%22rgba(16%2C185%2C129%2C0.1)%22/%3E%3Ccircle%20cx%3D%22150%22%20cy%3D%22150%22%20r%3D%2240%22%20fill%3D%22rgba(245%2C158%2C11%2C0.1)%22/%3E%3Ccircle%20cx%3D%22150%22%20cy%3D%2250%22%20r%3D%2220%22%20fill%3D%22rgba(16%2C185%2C129%2C0.08)%22/%3E%3C/svg%3E')] opacity-40" />
        <div className="relative z-10 flex flex-col justify-center items-center w-full p-12">
          <Link to="/" className="text-4xl font-bold text-primary mb-6">
            {t('common.appName')}
            <span className="ml-2 text-[10px] font-bold uppercase tracking-wider bg-secondary text-secondary-foreground px-1.5 py-0.5 rounded">MVP</span>
          </Link>
          <p className="text-lg text-muted-foreground text-center max-w-md">
            {t('common.tagline')}
          </p>
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          <div className="lg:hidden text-center mb-8">
            <Link to="/" className="text-3xl font-bold text-primary">
              {t('common.appName')}
              <span className="ml-2 text-[10px] font-bold uppercase tracking-wider bg-secondary text-secondary-foreground px-1.5 py-0.5 rounded">MVP</span>
            </Link>
          </div>
          <Outlet />
        </div>
      </div>
    </div>
  )
}

export default AuthLayout
