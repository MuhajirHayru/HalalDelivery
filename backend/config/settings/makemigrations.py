from .base import *
import os
from pathlib import Path

_osgeo = Path(os.__file__).parent / 'site-packages' / 'osgeo'

GDAL_LIBRARY_PATH = os.environ.get('GDAL_LIBRARY_PATH', str(_osgeo / 'gdal.dll'))
GEOS_LIBRARY_PATH = os.environ.get('GEOS_LIBRARY_PATH', str(_osgeo / 'geos_c.dll'))
PROJ_LIBRARY_PATH = os.environ.get('PROJ_LIBRARY_PATH', str(_osgeo / 'proj_9.dll'))
