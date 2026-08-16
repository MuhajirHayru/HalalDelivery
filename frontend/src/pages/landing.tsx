import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { RestaurantCard } from '@/components/features/restaurant-card'
import { Search, Clock, Users, ShieldCheck } from 'lucide-react'
import { usePlatformConfig } from '@/hooks/use-platform-config'
import { api } from '@/lib/axios'

function LandingPage() {
  const { t, i18n } = useTranslation()
  const { config } = usePlatformConfig()

  const changeLanguage = (lng: string) => {
    i18n.changeLanguage(lng)
  }

  const mapRestaurant = (data: any) => ({
    id: data.id,
    name: data.name,
    image: data.logo || data.cover_image || '',
    cuisine: data.cuisine_types || '',
    rating: parseFloat(data.rating) || 0,
    reviewCount: data.review_count || 0,
    deliveryTime: data.estimated_prep_time || 30,
    distance: data.delivery_radius_km || 5,
    isHalal: data.halal_certified || false,
  })

  const { data: popularRestaurants } = useQuery({
    queryKey: ['restaurants'],
    queryFn: async () => {
      const response = await api.get('/restaurants/')
      const raw: any[] = response.data.results || []
      return raw.map(mapRestaurant)
    },
  })

  const features = [
    { icon: Search, title: t('home.features.discover.title'), description: t('home.features.discover.description') },
    { icon: Clock, title: t('home.features.fastDelivery.title'), description: t('home.features.fastDelivery.description') },
    { icon: ShieldCheck, title: t('home.features.halal.title'), description: t('home.features.halal.description') },
    { icon: Users, title: t('home.features.local.title'), description: t('home.features.local.description') },
  ]

  const steps = [
    { step: '01', title: t('home.steps.choose.title'), description: t('home.steps.choose.description') },
    { step: '02', title: t('home.steps.order.title'), description: t('home.steps.order.description') },
    { step: '03', title: t('home.steps.track.title'), description: t('home.steps.track.description') },
    { step: '04', title: t('home.steps.enjoy.title'), description: t('home.steps.enjoy.description') },
  ]

  const languageOptions = config.supported_languages.map((lng) => {
    const labels: Record<string, string> = { en: 'EN', ar: 'AR', fr: 'FR', am: 'AM', tr: 'TR', so: 'SO' }
    return { value: lng, label: labels[lng] || lng.toUpperCase() }
  })

  return (
    <div className="min-h-screen">
      <nav className="fixed top-0 left-0 right-0 z-50 border-b border-border/40 bg-background/80 backdrop-blur-md">
        <div className="container flex items-center justify-between h-14">
          <Link to="/" className="text-xl font-bold text-primary">
            {config.platform_name}
          </Link>
          <div className="flex items-center gap-4">
            <select
              value={i18n.language}
              onChange={(e) => changeLanguage(e.target.value)}
              className="bg-transparent text-sm border border-border rounded-md px-2 py-1"
            >
              {languageOptions.map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <Button variant="ghost" asChild>
              <Link to="/login">{t('common.login')}</Link>
            </Button>
            <Button asChild>
              <Link to="/register">{t('common.register')}</Link>
            </Button>
          </div>
        </div>
      </nav>

      <section className="relative pt-32 pb-20 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/10 via-transparent to-secondary/10" />
        <div className="container relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="max-w-3xl mx-auto text-center"
          >
            <h1 className="text-4xl md:text-6xl font-bold tracking-tight mb-6">
              {t('home.hero_title')}
            </h1>
            <p className="text-xl text-muted-foreground mb-8">
              {t('home.hero_subtitle')}
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button size="lg" asChild>
                <Link to="/browse">{t('home.browse_restaurants')}</Link>
              </Button>
              <Button size="lg" variant="outline" asChild>
                <Link to="/browse">{t('home.how_it_works')}</Link>
              </Button>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-20"
          >
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: 0.1 * index }}
                className="glass rounded-2xl p-6 text-center"
              >
                <feature.icon className="h-8 w-8 mx-auto mb-3 text-primary" />
                <h3 className="font-semibold mb-1">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      <section className="py-20 bg-muted/30">
        <div className="container">
          <h2 className="text-3xl font-bold text-center mb-12">{t('home.how_it_works')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            {steps.map((s, i) => (
              <motion.div
                key={s.step}
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.1 }}
                className="text-center"
              >
                <div className="text-4xl font-bold text-primary/20 mb-2">{s.step}</div>
                <h3 className="font-semibold mb-1">{s.title}</h3>
                <p className="text-sm text-muted-foreground">{s.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20">
        <div className="container">
          <h2 className="text-3xl font-bold text-center mb-12">{t('home.popularRestaurants')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {popularRestaurants?.slice(0, 3).map((restaurant: any) => (
              <RestaurantCard key={restaurant.id} restaurant={restaurant} />
            ))}
          </div>
        </div>
      </section>

      <footer className="border-t border-border py-12">
        <div className="container text-center text-sm text-muted-foreground">
          <p>{config.platform_name}. {t('footer.copyright')}</p>
        </div>
      </footer>
    </div>
  )
}

export default LandingPage
