"""
Core base classes, mixins, and constants for HalalDelivery.
"""
from django.db import models
from django.contrib.auth import get_user_model
import uuid

try:
    from django.contrib.gis.db import models as gis_models
    HAS_GEODJANGO = True
except Exception:
    HAS_GEODJANGO = False
    gis_models = None

User = get_user_model()


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class BaseModel(TimestampedModel, SoftDeleteModel):
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        abstract = True


def PointField(*args, **kwargs):
    if HAS_GEODJANGO:
        return gis_models.PointField(*args, **kwargs)
    kwargs.pop('srid', None)
    return models.JSONField(*args, **kwargs)


class ActiveQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class ActiveManager(models.Manager):
    def get_queryset(self):
        return ActiveQuerySet(self.model, using=self._db).active()
