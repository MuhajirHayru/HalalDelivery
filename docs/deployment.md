# Deployment Guide

## Production Setup

### Prerequisites
- Ubuntu 22.04+ server
- Docker & Docker Compose
- PostgreSQL + PostGIS
- Redis
- Nginx
- SSL certificate (Let's Encrypt recommended)

### Environment Variables

Create `backend/.env`:

```bash
DEBUG=False
SECRET_KEY=<your-secret-key>
DATABASE_URL=postgres://user:pass@dbhost:5432/halaldelivery
REDIS_URL=redis://redis-host:6379/1
CELERY_BROKER_URL=redis://redis-host:6379/0
GOOGLE_MAPS_API_KEY=<your-key>
STRIPE_SECRET_KEY=<your-key>
PAYPAL_CLIENT_ID=<your-id>
PAYPAL_CLIENT_SECRET=<your-secret>
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
AWS_STORAGE_BUCKET_NAME=<your-bucket>
USE_S3=True
USE_CLOUDINARY=False
```

### Steps

1. Clone the repository
2. Copy environment files
3. Configure Nginx using `nginx.conf`
4. Build and run with Docker Compose
5. Run Django migrations
6. Configure SSL with Let's Encrypt

### SSL Configuration

```bash
nginx -t
systemctl reload nginx
```

## Monitoring

- Use Django Admin for database inspection
- Configure Sentry for error tracking
- Set up Prometheus + Grafana for metrics
- Use Celery Flower for task monitoring

## Scaling

- Horizontal: Scale backend containers with `docker compose up --scale backend=3`
- Database: Use read replicas for PostgreSQL
- Redis: Use Redis Cluster for high availability
- Static files: Use CDN (Cloudflare, AWS CloudFront)