FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc libpq-dev postgresql-client redis-server \
    binutils gdal-bin libgdal32 libgdal-dev \
    libgeos-c1v5 libgeos-dev libproj25 libproj-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
RUN GDAL_VERSION="$(gdal-config --version)" \
    && pip install --no-cache-dir "GDAL==${GDAL_VERSION}" \
    && python -c "from subprocess import check_output; from osgeo import gdal, osr; version = check_output(['gdal-config', '--version'], text=True).strip(); assert gdal.VersionInfo('RELEASE_NAME') == version; spatial_ref = osr.SpatialReference(); assert spatial_ref.ImportFromEPSG(4326) == 0"

WORKDIR /app/backend

COPY backend/ .

RUN export DJANGO_SETTINGS_MODULE=config.settings \
    DJANGO_ENVIRONMENT=production \
    ALLOWED_HOSTS=localhost \
    DATABASE_URL=postgresql://localhost/halaldelivery_build_check \
    && python -c "import django; django.setup(); from django.conf import settings; from django.contrib.gis.gdal import DataSource; from django.contrib.gis.geos import Point; assert settings.HAS_GEODJANGO; assert settings.DATABASES['default']['ENGINE'] == 'django.contrib.gis.db.backends.postgis'; assert Point(0, 0).geom_type == 'Point'" \
    && python manage.py check

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["sh", "docker-entrypoint.sh"]