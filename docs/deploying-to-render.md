# Deploying to Render

This project runs as a Django API and a Vite static site. The API uses
PostgreSQL/PostGIS and Redis. Connect the GitHub repository to Render, then
create the services below in the same region.

## 1. Create the data services

1. Create a Render PostgreSQL database.
2. Connect to it using Render's PSQL shell and enable PostGIS:

   ```sql
   CREATE EXTENSION IF NOT EXISTS postgis;
   ```

3. Create a Render Key Value (Redis-compatible) instance. Use its **internal**
   connection URL for services in the same region.

Keep the database and Redis private; do not expose their connection URLs.

## 2. Create the Django API web service

Create a Web Service from the GitHub repository with:

- Runtime: **Docker**
- Root directory: repository root (leave blank)
- Dockerfile path: `backend/Dockerfile`
- Region: same as the database and Key Value service
- Start command: leave blank to use the Dockerfile command

The Docker build checks that the Python GDAL binding matches the installed
system GDAL, imports the GDAL/GEOS/PROJ libraries, and runs Django checks with
production settings. These build checks use a placeholder database URL and do
not connect to or modify the production database.

Set these environment variables on the API:

| Key | Value |
| --- | --- |
| `DJANGO_ENVIRONMENT` | `production` |
| `SECRET_KEY` | Generate a unique secret in Render |
| `ALLOWED_HOSTS` | The API's Render hostname, e.g. `halaldelivery-api.onrender.com` |
| `DATABASE_URL` | Internal URL for the PostGIS database |
| `REDIS_URL` | Internal URL for the Key Value service |
| `CELERY_BROKER_URL` | Same internal URL as `REDIS_URL` |
| `USE_S3` | `False` |
| `USE_CLOUDINARY` | `False` |

After creating the frontend service, update these API variables, replacing the
example domain with the frontend's actual Render hostname:

- `CORS_ALLOWED_ORIGINS=https://halaldelivery-web.onrender.com`
- `CSRF_TRUSTED_ORIGINS=https://halaldelivery-web.onrender.com`

Add credentials for any external integrations (email, payment providers, map
tiles, or object storage) in Render's environment settings, not in the repo.
Without S3 or Cloudinary, uploaded media is stored on the service's ephemeral
filesystem and should not be treated as persistent.

## 3. Create the frontend static site

Create a Static Site from the same GitHub repository:

- Root directory: `frontend`
- Build command: `npm ci && npm run build`
- Publish directory: `dist`

Set the following build-time environment variables, using the API's actual
Render hostname:

| Key | Value |
| --- | --- |
| `NODE_VERSION` | `20.19.0` |
| `VITE_API_BASE_URL` | `https://halaldelivery-api.onrender.com/api/v1` |
| `VITE_MAP_TILE_URL` | `https://halaldelivery-api.onrender.com/api/v1/locations/tiles/{z}/{x}/{y}.png` |

Add a rewrite rule so React Router routes load directly:

- Source: `/*`
- Destination: `/index.html`
- Action: `Rewrite`

Changing a `VITE_` variable requires a new frontend build/deploy.

The backend runs Django Channels over ASGI, but the current frontend socket
hook uses the Socket.IO protocol. Setting `VITE_WS_URL` alone will not make
those protocols compatible, so real-time socket features need a separate
frontend/backend integration change.

## 4. Optional Celery worker

If background tasks are needed, create a Background Worker from the same repo:

- Runtime: **Docker**
- Root directory: repository root
- Dockerfile path: `backend/Dockerfile`
- Start command: `celery -A config.celery_app worker --loglevel=info`

Copy the API's `DJANGO_ENVIRONMENT`, `SECRET_KEY`, `ALLOWED_HOSTS`,
`DATABASE_URL`, `REDIS_URL`, and `CELERY_BROKER_URL` environment variables to
the worker.

## 5. Verify deployment

After the API deploys, check `https://<api-host>/api/docs/` and the API service
logs for database, migrations, and static-files errors. Then open the frontend
site and test login and API requests. Never paste `.env` values or secret keys
into chat or commit them to GitHub.

## 6. One-time production superuser provisioning

The API uses the custom `accounts.User` model. Its login field is email; the
username is a separate unique field. To create a new superuser in the existing
Render PostgreSQL database without an interactive shell or one-off job:

1. In the Render API service's **Environment** settings, add:

   | Key | Value |
   | --- | --- |
   | `DJANGO_SUPERUSER_USERNAME` | `muhajiradmin` |
   | `DJANGO_SUPERUSER_EMAIL` | `mujje@gmail.com` |
   | `DJANGO_SUPERUSER_PASSWORD` | Set a strong password privately in Render |
   | `CREATE_INITIAL_SUPERUSER` | `true` |

   Do not put the password in GitHub, a source file, or a chat message. Keep
   the existing `DATABASE_URL` unchanged so the service continues using its
   current production database.

2. Commit and push the code changes to the GitHub branch connected to the
   Render API service. Render will deploy the updated Docker image. Startup
   still runs the existing `migrate --noinput` and `collectstatic` steps, then
   runs `create_production_admin` only when `CREATE_INITIAL_SUPERUSER` is
   `true` (or `1`). This change adds no migrations, database reset, or data
   deletion. If account creation fails, the container does not start and the
   Render logs show a password-free error.

3. Wait for the deployment to finish successfully. The command creates the
   account using the existing custom user model. If the matching superuser
   already exists, it makes no changes; if the username or email belongs to a
   different account, it refuses to proceed. It never changes an existing
   password. On a conflict, the service startup fails; disable the flag and
   remove the three credential variables, then redeploy to restore normal
   startup before resolving the conflict. Do not delete the existing account
   or change its password as part of this flow.

4. Open <https://halaldelivery.onrender.com/admin/> and sign in using
   `mujje@gmail.com` as the login name and the password configured privately
   in Render. The Django admin is mounted at `/admin/`.

5. Immediately after successful creation, return to the Render API service's
   **Environment** settings, set `CREATE_INITIAL_SUPERUSER` to `false` (or
   remove it), and delete `DJANGO_SUPERUSER_USERNAME`,
   `DJANGO_SUPERUSER_EMAIL`, and `DJANGO_SUPERUSER_PASSWORD`. Save the
   environment changes and allow the resulting normal deployment to finish.
   The password hash remains in PostgreSQL; removing the environment
   variables does not remove or change the account. With the flag disabled,
   future normal startups will not run the creation command.
