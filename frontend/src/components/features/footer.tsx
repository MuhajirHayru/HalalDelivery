import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { usePlatformConfig } from '@/hooks/use-platform-config'

function Footer() {
  const { t } = useTranslation()
  const { config } = usePlatformConfig()

  return (
    <footer className="border-t border-border bg-muted/30">
      <div className="container py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="space-y-3">
            <Link to="/" className="text-xl font-bold text-primary">
              {config.platform_name}
            </Link>
            <p className="text-sm text-muted-foreground">
              {config.platform_tagline}
            </p>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">{t('footer.company')}</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/about" className="hover:text-foreground">{t('footer.about')}</Link>
              <Link to="/careers" className="hover:text-foreground">{t('footer.careers')}</Link>
              <Link to="/press" className="hover:text-foreground">{t('footer.press')}</Link>
            </div>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">{t('footer.support')}</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/support" className="hover:text-foreground">{t('footer.helpCenter')}</Link>
              <Link to="/support" className="hover:text-foreground">{t('footer.safety')}</Link>
              <Link to="/support" className="hover:text-foreground">{t('footer.cancellation')}</Link>
            </div>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold">{t('footer.legal')}</h4>
            <div className="flex flex-col gap-2 text-sm text-muted-foreground">
              <Link to="/terms" className="hover:text-foreground">{t('footer.terms')}</Link>
              <Link to="/privacy" className="hover:text-foreground">{t('footer.privacy')}</Link>
              <Link to="/cookies" className="hover:text-foreground">{t('footer.cookies')}</Link>
            </div>
          </div>
        </div>
        <div className="border-t border-border mt-8 pt-8 text-center text-sm text-muted-foreground">
          {config.platform_name}. {t('footer.copyright')}
        </div>
      </div>
    </footer>
  )
}

export { Footer }
