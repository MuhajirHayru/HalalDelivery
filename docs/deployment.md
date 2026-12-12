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

## One-time Render superuser provisioning

The production user model is `accounts.User`: Django admin login uses the
email address, and `username` is a separate unique field. To provision a new
superuser on Render Free without an interactive shell or one-off job:

1. In the Render API service's **Environment** settings, add
   `DJANGO_SUPERUSER_USERNAME=muhajiradmin`,
   `DJANGO_SUPERUSER_EMAIL=mujje@gmail.com`,
   `DJANGO_SUPERUSER_PASSWORD` (set a strong value privately in Render), and
   `CREATE_INITIAL_SUPERUSER=true`. Keep the existing `DATABASE_URL` unchanged.
   Never put the password in GitHub, source files, or chat.
2. Push the code to the GitHub branch connected to the Render API service and
   wait for deployment. On startup, the container invokes
   `create_production_admin` only when the explicit flag is `true` or `1`.
   Startup does not run migrations as part of this account-creation mechanism.
   The command inserts only the new account row and does not reset or delete
   data. A failure stops startup with a password-free error.
3. If the deployment succeeds, sign in at
   `https://halaldelivery.onrender.com/admin/` using `mujje@gmail.com` and the
   password configured privately in Render. The username is not the admin
   login identifier.
4. Immediately set `CREATE_INITIAL_SUPERUSER=false` (or remove it), delete
   `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, and
   `DJANGO_SUPERUSER_PASSWORD`, save the settings, and wait for the redeploy.
   Removing these environment variables does not remove the account.

The command never overwrites an existing user. If either configured identity
is already attached to another account, startup fails without modifying that
account. Disable the flag and remove the three credential variables to restore
normal startup before resolving the conflict.

## Scaling

- Horizontal: Scale backend containers with `docker compose up --scale backend=3`
- Database: Use read replicas for PostgreSQL
- Redis: Use Redis Cluster for high availability
- Static files: Use CDN (Cloudflare, AWS CloudFront)