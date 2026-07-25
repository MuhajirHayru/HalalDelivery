import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import LanguageDetector from 'i18next-browser-languagedetector'

const resources = {
  en: {
    translation: {
      common: {
        appName: 'HalalDelivery',
        tagline: 'Premium Halal Food Delivery',
        explore: 'Explore',
        search: 'Search...',
        login: 'Login',
        register: 'Register',
        logout: 'Logout',
        cart: 'Cart',
        checkout: 'Checkout',
        orders: 'Orders',
        profile: 'Profile',
        settings: 'Settings',
        notifications: 'Notifications',
        language: 'Language',
      },
      home: {
        hero_title: 'Discover the Best Halal Food',
        hero_subtitle: 'Order from top-rated halal restaurants near you',
        browse_restaurants: 'Browse Restaurants',
        how_it_works: 'How It Works',
        delivered_orders: 'Delivered Orders',
        happy_customers: 'Happy Customers',
      },
    },
  },
  ar: {
    translation: {
      common: {
        appName: 'حلال دليفري',
        tagline: 'توصيل الطعام الحلال المتميز',
        explore: 'استكشف',
        search: 'بحث...',
        login: 'تسجيل دخول',
        register: 'إنشاء حساب',
        logout: 'تسجيل الخروج',
        cart: 'السلة',
        checkout: 'الدفع',
        orders: 'الطلبات',
        profile: 'الملف الشخصي',
        settings: 'الإعدادات',
        notifications: 'الإشعارات',
        language: 'اللغة',
      },
      home: {
        hero_title: 'اكتشف أفضل الأطعمة الحلال',
        hero_subtitle: 'اطلب من أفضل المطاعم الحلال بالقرب منك',
        browse_restaurants: 'تصفح المطاعم',
        how_it_works: 'كيف يعمل',
        delivered_orders: 'الطلبات المسلمة',
        happy_customers: 'العملاء السعداء',
      },
    },
  },
  fr: {
    translation: {
      common: {
        appName: 'HalalDelivery',
        tagline: 'Livraison Halal Premium',
        explore: 'Explorer',
        search: 'Rechercher...',
        login: 'Connexion',
        register: 'Inscription',
        logout: 'Déconnexion',
        cart: 'Panier',
        checkout: 'Paiement',
        orders: 'Commandes',
        profile: 'Profil',
        settings: 'Paramètres',
        notifications: 'Notifications',
        language: 'Langue',
      },
      home: {
        hero_title: 'Découvrez la meilleure nourriture halal',
        hero_subtitle: 'Commandez chez les meilleurs restaurants halal près de chez vous',
        browse_restaurants: 'Parcourir les restaurants',
        how_it_works: 'Comment ça marche',
        delivered_orders: 'Commandes livrées',
        happy_customers: 'Clients satisfaits',
      },
    },
  },
}

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false,
    },
    detection: {
      order: ['querystring', 'cookie', 'navigator', 'htmlTag', 'path', 'subdomain'],
    },
  })

export default i18n