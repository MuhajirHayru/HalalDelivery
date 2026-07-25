import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'

function Footer() {
  const { t } = useTranslation()
  return (
    <footer className="border-t border-border bg-muted/30">
      <div className="container py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="space-y-3">
            <Link to="/" className="text-xl font-bold text-primary">
              HalalDelivery
            </Link>
            <p className="text-sm text-muted-foreground">
              {t('common.tagline') || 'Premium Halal Food Delivery'}
            </p>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">Company</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/about" className="hover:text-foreground">About</Link>
              <Link to="/careers" className="hover:text-foreground">Careers</Link>
              <Link to="/press" className="hover:text-foreground">Press</Link>
            </div>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">Support</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/support" className="hover:text-foreground">Help Center</Link>
              <Link to="/support" className="hover:text-foreground">Safety</Link>
              <Link to="/support" className="hover:text-foreground">Cancellation</Link>
            </div>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">Legal</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/terms" className="hover:text-foreground">Terms</Link>
              <Link to="/privacy" className="hover:text-foreground">Privacy</Link>
              <Link to="/cookies" className="hover:text-foreground">Cookies</Link>
            </div>
          </div>
        </div>
        <div className="border-t border-border mt-8 pt-8 text-center text-sm text-muted-foreground">
          HalalDelivery. All rights reserved.
        </div>
      </div>
    </footer>
  )
}

export { Footer }
