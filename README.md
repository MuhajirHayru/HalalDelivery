# HalalDelivery Platform

A world-class enterprise-level international Halal Food Delivery Platform built with Django, PostgreSQL + PostGIS, Redis, Celery, and React 19.

## Tech Stack

### Backend
- Django 5+
- Django REST Framework
- GeoDjango + PostGIS
- PostgreSQL
- Redis
- Celery
- Django Channels (WebSockets)
- JWT Authentication
- Swagger/OpenAPI (drf-spectacular)

### Frontend
- React 19 + TypeScript
- Vite 6
- TailwindCSS
- Framer Motion
- React Router v7
- React Query v5
- React Hook Form + Zod
- React Leaflet + OpenStreetMap
- Socket.IO Client
- i18next
- shadcn/ui (Radix Primitives)
- Lucide Icons

## Features

- Multi-role system (Super Admin, Admin, Restaurant Owner, Staff, Rider, Customer)
- Real-time order tracking
- GPS-powered location services
- Live delivery tracking with maps
- Multi-language support (English, Arabic, French, RTL)
- Payment integration (Stripe, PayPal, Cash on Delivery, Wallet)
- Push notifications (WebSockets + Firebase)
- Coupons, referrals, loyalty program
- Review and rating system
- Email, SMS, and OTP authentication
- 2FA support

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL + PostGIS extension
- Redis
- Docker (optional)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Docker

```bash
docker-compose up --build
```

## API Documentation

Available at `http://localhost:8000/api/docs/` when running locally.

## Project Structure

```
halaldelivery/
├── backend/
│   ├── apps/
│   │   ├── users/
│   │   ├── authentication/
│   │   ├── locations/
│   │   ├── restaurants/
│   │   ├── menu/
│   │   ├── orders/
│   │   ├── riders/
│   │   ├── delivery/
│   │   ├── payments/
│   │   ├── wallets/
│   │   ├── reviews/
│   │   ├── coupons/
│   │   ├── referrals/
│   │   ├── loyalty/
│   │   ├── notifications/
│   │   ├── chat/
│   │   ├── cms/
│   │   ├── content/
│   │   ├── analytics/
│   │   ├── settings/
│   │   ├── sessions/
│   │   ├── support/
│   │   └── audit/
│   ├── config/
│   ├── core/
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── i18n/
│   │   └── router.ts
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.ts
└── docker-compose.yml
```

## Environment Variables

See `backend/.env.example` and `frontend/.env.example`.

## License

MIT