import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { RestaurantCard } from '@/components/features/restaurant-card'
import { Search, Clock, Users, ShieldCheck } from 'lucide-react'

const features = [
  {
    icon: Search,
    title: 'Discover',
    description: 'Browse hundreds of halal restaurants near you',
  },
  {
    icon: Clock,
    title: 'Fast Delivery',
    description: 'Get your food delivered in under 45 minutes',
  },
  {
    icon: ShieldCheck,
    title: '100% Halal',
    description: 'Every restaurant is verified for halal compliance',
  },
  {
    icon: Users,
    title: 'Support Local',
    description: 'Order from authentic local businesses',
  },
]

const steps = [
  { step: '01', title: 'Choose', description: 'Browse restaurants and select your favorites' },
  { step: '02', title: 'Order', description: 'Customize your meal and place your order' },
  { step: '03', title: 'Track', description: 'Watch your delivery in real-time on the map' },
  { step: '04', title: 'Enjoy', description: 'Receive and enjoy your halal meal' },
]

function LandingPage() {
  const { t, i18n } = useTranslation()
  const changeLanguage = (lng: string) => {
    i18n.changeLanguage(lng)
  }

  return (
    <div className="min-h-screen">
      <nav className="fixed top-0 left-0 right-0 z-50 border-b border-border/40 bg-background/80 backdrop-blur-md">
        <div className="container flex items-center justify-between h-14">
          <Link to="/" className="text-xl font-bold text-primary">
            {t('common.appName')}
            <span className="ml-2 text-[10px] font-bold uppercase tracking-wider bg-secondary text-secondary-foreground px-1.5 py-0.5 rounded">MVP</span>
          </Link>
          <div className="flex items-center gap-4">
            <select
              value={i18n.language}
              onChange={(e) => changeLanguage(e.target.value)}
              className="bg-transparent text-sm border border-border rounded-md px-2 py-1"
            >
              <option value="en">EN</option>
              <option value="ar">AR</option>
              <option value="fr">FR</option>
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
                <Link to="/browse">How It Works</Link>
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
          <h2 className="text-3xl font-bold text-center mb-12">Popular Restaurants</h2>
          <RestaurantCard restaurant={{
            id: 1,
            name: 'Sample Restaurant',
            image: '',
            cuisine: 'Halal',
            rating: 4.5,
            reviewCount: 120,
            deliveryTime: 30,
            distance: 2.5,
            isHalal: true,
          }} />
        </div>
      </section>

      <footer className="border-t border-border py-12">
        <div className="container text-center text-sm text-muted-foreground">
          <p>HalalDelivery. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

export default LandingPage
