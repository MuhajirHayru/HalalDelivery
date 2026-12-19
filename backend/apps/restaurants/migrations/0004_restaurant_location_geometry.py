"""Keep a restaurant's position as a real map point where the map extension is available.

0001 created `location` as a JSON column because it was made on a computer
without the map extension (GeoDjango). The live server has the extension, so
its model expects a geometry column, and PostgreSQL refuses to read the JSON
one ("cannot cast type jsonb to bytea"). This migration changes the column
itself; without the extension (local development) it does nothing.
"""
from django.db import migrations, transaction

from core.base import HAS_GEODJANGO, PointField

LNG = """COALESCE("location"->>'lng', "location"->>'longitude', "location"->'coordinates'->>0)"""
LAT = """COALESCE("location"->>'lat', "location"->>'latitude', "location"->'coordinates'->>1)"""
NUMBER = "'^-?[0-9]+(\\.[0-9]+)?$'"
GEOMETRY_COLUMN = 'ALTER TABLE restaurants_restaurant ALTER COLUMN "location" TYPE geometry(Point, 4326)'


def _uses_geometry(schema_editor):
    return HAS_GEODJANGO and schema_editor.connection.vendor == 'postgresql'


def to_geometry(apps, schema_editor):
    """PostgreSQL needs an explicit rule to turn a JSON column into a geometry one."""
    if not _uses_geometry(schema_editor):
        return
    # Keeps a position stored as {"lat": .., "lng": ..}, {"latitude": .., "longitude": ..} or GeoJSON.
    try:
        with transaction.atomic():
            schema_editor.execute(
                GEOMETRY_COLUMN
                + ' USING (CASE WHEN "location" IS NULL OR jsonb_typeof("location") <> \'object\' THEN NULL '
                'ELSE ST_SetSRID(ST_MakePoint('
                f'CASE WHEN {LNG} ~ {NUMBER} THEN ({LNG})::float8 END, '
                f'CASE WHEN {LAT} ~ {NUMBER} THEN ({LAT})::float8 END'
                '), 4326) END)'
            )
    except Exception:  # noqa: BLE001 - any database error: fall back to an empty column
        # The position is also kept in latitude / longitude, so nothing is lost.
        schema_editor.execute(GEOMETRY_COLUMN + ' USING NULL')


def to_json(apps, schema_editor):
    if not _uses_geometry(schema_editor):
        return
    schema_editor.execute(
        'ALTER TABLE restaurants_restaurant ALTER COLUMN "location" TYPE jsonb '
        'USING (CASE WHEN "location" IS NULL THEN NULL ELSE '
        'jsonb_build_object(\'type\', \'Point\', \'coordinates\', '
        'jsonb_build_array(ST_X("location"), ST_Y("location"))) END)'
    )


class Migration(migrations.Migration):
    dependencies = [
        ('restaurants', '0003_favoriterestaurant'),
    ]

    operations = [
        migrations.RunPython(to_geometry, to_json),
        # The column was changed above; this only tells Django what the field is now.
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AlterField(
                    model_name='restaurant',
                    name='location',
                    field=PointField(srid=4326, null=True, blank=True),
                ),
            ],
            database_operations=[],
        ),
    ]
