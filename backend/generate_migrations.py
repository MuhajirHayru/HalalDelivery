#!/usr/bin/env python
"""
Generate initial migrations for all HalalDelivery apps by monkey-patching GIS libraries.
"""
import os
import sys
import types

# ---------------------------------------------------------------------------
# 1. Mock native GIS libraries (GDAL, GEOS) before any Django GIS imports
# ---------------------------------------------------------------------------
class MockCDLL:
    def __init__(self, name):
        self._name = name
    def __getattr__(self, name):
        return lambda *a, **k: None

sys.modules['ctypes'] = types.ModuleType('ctypes')
sys.modules['ctypes'].cdll = types.SimpleNamespace(libgdal=MockCDLL('libgdal'), geos_c=MockCDLL('geos_c'))
sys.modules['ctypes'].c_int = int
sys.modules['ctypes'].c_void_p = type('c_void_p', (), {})
sys.modules['ctypes'].POINTER = lambda t: t
sys.modules['ctypes'].Structure = object
sys.modules['ctypes'].Union = object
sys.modules['ctypes'].c_char_p = str
sys.modules['ctypes'].c_ubyte = int
sys.modules['ctypes'].byref = lambda x: x
sys.modules['ctypes'].pointer = lambda x: x
sys.modules['ctypes'].cast = lambda x, t: x

# ---------------------------------------------------------------------------
# 2. Create mock GIS modules BEFORE any Django GIS imports happen
# ---------------------------------------------------------------------------
gis_db = types.ModuleType('django.contrib.gis.db')
gis_db_models = types.ModuleType('django.contrib.gis.db.models')
gis_forms = types.ModuleType('django.contrib.gis.forms')
gis_forms_fields = types.ModuleType('django.contrib.gis.forms.fields')
gis_gdal = types.ModuleType('django.contrib.gis.gdal')
gis_gdal_datasource = types.ModuleType('django.contrib.gis.gdal.datasource')
gis_gdal_driver = types.ModuleType('django.contrib.gis.gdal.driver')
gis_gdal_prototypes = types.ModuleType('django.contrib.gis.gdal.prototypes')
gis_gdal_prototypes_ds = types.ModuleType('django.contrib.gis.gdal.prototypes.ds')
gis_gdal_libgdal = types.ModuleType('django.contrib.gis.gdal.libgdal')
gis_geos = types.ModuleType('django.contrib.gis.geos')
gis_geos_collections = types.ModuleType('django.contrib.gis.geos.collections')
gis_geos_geometry = types.ModuleType('django.contrib.gis.geos.geometry')
gis_geos_prototypes = types.ModuleType('django.contrib.gis.geos.prototypes')
gis_geos_prototypes_io = types.ModuleType('django.contrib.gis.geos.prototypes.io')
gis_geos_libgeos = types.ModuleType('django.contrib.gis.geos.libgeos')
gis_geos_error = types.ModuleType('django.contrib.gis.geos.error')

from django.db.models import (
    CharField, TextField, IntegerField, PositiveIntegerField,
    PositiveSmallIntegerField, DecimalField, FloatField, BooleanField,
    DateField, DateTimeField, JSONField, ForeignKey, OneToOneField,
    ManyToManyField, EmailField, URLField, SlugField, ImageField,
    FileField, GenericIPAddressField, Model, Field
)

class GeometryField(Field):
    def __init__(self, *args, **kwargs):
        self.srid = kwargs.pop('srid', None)
        self.dim = kwargs.pop('dim', 2)
        super().__init__(*args, **kwargs)

class PointField(GeometryField):
    geom_type = 'POINT'
    pass

gis_db_models.PointField = PointField
gis_db_models.Index = __import__('django.db.models', fromlist=['Index']).Index
gis_db_models.CharField = CharField
gis_db_models.TextField = TextField
gis_db_models.IntegerField = IntegerField
gis_db_models.PositiveIntegerField = PositiveIntegerField
gis_db_models.PositiveSmallIntegerField = PositiveSmallIntegerField
gis_db_models.DecimalField = DecimalField
gis_db_models.FloatField = FloatField
gis_db_models.BooleanField = BooleanField
gis_db_models.DateField = DateField
gis_db_models.DateTimeField = DateTimeField
gis_db_models.JSONField = JSONField
gis_db_models.ForeignKey = ForeignKey
gis_db_models.OneToOneField = OneToOneField
gis_db_models.ManyToManyField = ManyToManyField
gis_db_models.EmailField = EmailField
gis_db_models.URLField = URLField
gis_db_models.SlugField = SlugField
gis_db_models.ImageField = ImageField
gis_db_models.FileField = FileField
gis_db_models.GenericIPAddressField = GenericIPAddressField
gis_db_models.Field = Field
gis_db_models.Model = Model

gis_db.models = gis_db_models

class Point:
    def __init__(self, x, y, srid=None):
        self.x = x
        self.y = y
        self.srid = srid
    def __str__(self):
        return f'POINT ({self.x} {self.y})'

gis_geos.Point = Point
gis_geos.GEOSGeometry = object

class GDALException(Exception):
    pass

class GEOSException(Exception):
    pass

gis_gdal.GDALException = GDALException
gis_gdal_datasource.DataSource = object
gis_gdal_driver.Driver = object
gis_gdal_prototypes.ds = types.SimpleNamespace(vcapi=None)
gis_gdal_prototypes_ds.vcapi = None
gis_gdal_libgdal.lgdal = None

gis_geos_error.GEOSException = GEOSException
gis_geos_libgeos.lgeos = types.SimpleNamespace(GEOSversion=lambda: b'3.11.1')
gis_geos_prototypes_io.IOBase = object
gis_geos_prototypes_io.ewkb_w = None
gis_geos_prototypes_io.wkb_r = None
gis_geos_prototypes_io.wkb_w = None
gis_geos_prototypes_io.wkt_r = None
gis_geos_prototypes_io.wkt_w = None
gis_geos_prototypes.io = types.SimpleNamespace()
gis_geos_prototypes.io.ewkb_w = None
gis_geos_prototypes.io.wkb_r = None
gis_geos_prototypes.io.wkb_w = None
gis_geos_prototypes.io.wkt_r = None
gis_geos_prototypes.io.wkt_w = None
gis_geos_geometry.GEOSGeometry = object
gis_geos_geometry.LinearGeometryMixin = object
gis_geos_collections.GEOSGeometryBase = object
gis_geos_collections.GEOSGeometry = object

# Register all mock modules in sys.modules
GIS_PATH = 'C:\\Users\\pc\\AppData\\Local\\Programs\\Python\\Python314\\Lib\\site-packages\\django\\contrib\\gis'
sys.modules['django.contrib.gis'] = types.ModuleType('django.contrib.gis')
sys.modules['django.contrib.gis'].__path__ = [GIS_PATH]
sys.modules['django.contrib.gis'].__file__ = os.path.join(GIS_PATH, '__init__.py')
sys.modules['django.contrib.gis.db'] = gis_db
sys.modules['django.contrib.gis.db.models'] = gis_db_models
sys.modules['django.contrib.gis.db.models.fields'] = types.ModuleType('django.contrib.gis.db.models.fields')
sys.modules['django.contrib.gis.db.models.functions'] = types.ModuleType('django.contrib.gis.db.models.functions')
sys.modules['django.contrib.gis.db.models.aggregates'] = types.ModuleType('django.contrib.gis.db.models.aggregates')
sys.modules['django.contrib.gis.db.models.lookups'] = types.ModuleType('django.contrib.gis.db.models.lookups')
sys.modules['django.contrib.gis.forms'] = gis_forms
sys.modules['django.contrib.gis.forms.fields'] = gis_forms_fields
sys.modules['django.contrib.gis.gdal'] = gis_gdal
sys.modules['django.contrib.gis.gdal.datasource'] = gis_gdal_datasource
sys.modules['django.contrib.gis.gdal.driver'] = gis_gdal_driver
sys.modules['django.contrib.gis.gdal.prototypes'] = gis_gdal_prototypes
sys.modules['django.contrib.gis.gdal.prototypes.ds'] = gis_gdal_prototypes_ds
sys.modules['django.contrib.gis.gdal.libgdal'] = gis_gdal_libgdal
sys.modules['django.contrib.gis.gdal.error'] = types.ModuleType('django.contrib.gis.gdal.error')
sys.modules['django.contrib.gis.gdal.prototype'] = types.ModuleType('django.contrib.gis.gdal.prototype')
sys.modules['django.contrib.gis.gdal.layer'] = types.ModuleType('django.contrib.gis.gdal.layer')
sys.modules['django.contrib.gis.gdal.feature'] = types.ModuleType('django.contrib.gis.gdal.feature')
sys.modules['django.contrib.gis.gdal.geomtype'] = types.ModuleType('django.contrib.gis.gdal.geomtype')
sys.modules['django.contrib.gis.gdal.spatialref'] = types.ModuleType('django.contrib.gis.gdal.spatialref')
sys.modules['django.contrib.gis.gdal.envelope'] = types.ModuleType('django.contrib.gis.gdal.envelope')
sys.modules['django.contrib.gis.gdal.srs'] = types.ModuleType('django.contrib.gis.gdal.srs')
sys.modules['django.contrib.gis.geos'] = gis_geos
sys.modules['django.contrib.gis.geos.collections'] = gis_geos_collections
sys.modules['django.contrib.gis.geos.geometry'] = gis_geos_geometry
sys.modules['django.contrib.gis.geos.prototypes'] = gis_geos_prototypes
sys.modules['django.contrib.gis.geos.prototypes.io'] = gis_geos_prototypes_io
sys.modules['django.contrib.gis.geos.libgeos'] = gis_geos_libgeos
sys.modules['django.contrib.gis.geos.error'] = gis_geos_error

# ---------------------------------------------------------------------------
# 3. Now safe to set Django settings and run makemigrations
# ---------------------------------------------------------------------------
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from django.core.management import call_command
call_command('makemigrations', verbosity=2)
