import { Link, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { Button } from '@/components/ui/button'
import { Search, ShoppingCart, User, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

function Navbar() {
  const location = useLocation()
  const { t, i18n } = useTranslation()
  const { config } = usePlatformConfig()
  const [mobileOpen, setMobileOpen] = useState(false)

  const links = [
    { href: '/browse', label: t('common.explore') },
    { href: '/cart', label: t('common.cart') },
    { href: '/profile', label: t('common.profile') },
  ]

  const languageOptions = config.supported_languages.map((lng) => {
    const labels: Record<string, string> = { en: 'EN', ar: 'AR', fr: 'FR', am: 'AM', tr: 'TR', so: 'SO' }
    return { value: lng, label: labels[lng] || lng.toUpperCase() }
  })

  return (
    <nav className="sticky top-0 z-50 border-b border-border/40 bg-background/80 backdrop-blur-md">
      <div className="container">
        <div className="flex items-center justify-between h-14">
          <div className="flex items-center gap-6">
            <Link to="/" className="text-xl font-bold text-primary">
              {config.platform_name}
            </Link>
            <div className="hidden md:flex items-center gap-1">
              {links.map((link) => (
                <Button
                  key={link.href}
                  variant={location.pathname === link.href ? 'secondary' : 'ghost'}
                  size="sm"
                  asChild
                >
                  <Link to={link.href}>{link.label}</Link>
                </Button>
              ))}
            </div>
          </div>

          <div className="hidden md:flex items-center gap-2">
            <div className="relative">
              <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <input
                type="text"
                placeholder={t('common.search')}
                className="h-9 w-64 rounded-md border border-input bg-transparent pl-9 pr-3 text-sm focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              />
            </div>
            <select
              value={i18n.language}
              onChange={(e) => i18n.changeLanguage(e.target.value)}
              className="bg-transparent text-sm border border-border rounded-md px-2 py-1.5"
            >
              {languageOptions.map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <Button variant="ghost" size="icon" asChild>
              <Link to="/cart">
                <ShoppingCart className="h-5 w-5" />
              </Link>
            </Button>
            <Button variant="ghost" size="icon" asChild>
              <Link to="/profile">
                <User className="h-5 w-5" />
              </Link>
            </Button>
          </div>

          <Button
            variant="ghost"
            size="icon"
            className="md:hidden"
            onClick={() => setMobileOpen(!mobileOpen)}
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
        </div>

        <AnimatePresence>
          {mobileOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="md:hidden border-t border-border pb-4"
            >
              <div className="flex flex-col gap-2 pt-4">
                {links.map((link) => (
                  <Button
                    key={link.href}
                    variant={location.pathname === link.href ? 'secondary' : 'ghost'}
                    className="justify-start"
                    asChild
                    onClick={() => setMobileOpen(false)}
                  >
                    <Link to={link.href}>{link.label}</Link>
                  </Button>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </nav>
  )
}

export { Navbar }
