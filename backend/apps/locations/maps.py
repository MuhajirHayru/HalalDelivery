"""Gebeta Maps integration with OpenStreetMap fallbacks.

The Gebeta API key is only ever used server-side.  When Gebeta is unavailable
(missing key, plan without a given product, network error) the helpers fall
back to the public Nominatim/OSRM services so the platform keeps working.
"""
import json
import logging
import math
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings

logger = logging.getLogger(__name__)

USER_AGENT = 'HalalDelivery/1.0 (+https://halaldelivery.example)'
NOMINATIM_URL = 'https://nominatim.openstreetmap.org'
OSRM_URL = 'https://router.project-osrm.org'

HTTP_ERRORS = (
    HTTPError,
    URLError,
    TimeoutError,
    OSError,
    ValueError,
    TypeError,
    KeyError,
    AttributeError,
)


def _to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _finite_float(value):
    number = _to_float(value)
    return number if number is not None and math.isfinite(number) else None


def _gebeta_enabled():
    return bool(getattr(settings, 'GEBETA_MAPS_API_KEY', ''))


def _timeout():
    return getattr(settings, 'GEBETA_MAPS_TIMEOUT', 8) or 8


def _gebeta_url(path, params):
    base = getattr(settings, 'GEBETA_MAPS_BASE_URL', 'https://mapapi.gebeta.app').rstrip('/')
    query = urlencode({**params, 'apiKey': settings.GEBETA_MAPS_API_KEY})
    return f'{base}{path}?{query}'


def _http_get_json(url, timeout=None):
    request = Request(url, headers={'Accept': 'application/json', 'User-Agent': USER_AGENT})
    with urlopen(request, timeout=timeout or _timeout()) as response:
        return json.loads(response.read().decode('utf-8'))


def _normalize_gebeta_result(item):
    location = item.get('location') or {}
    lat = _to_float(location.get('lat'))
    lng = _to_float(location.get('lng'))
    return {
        'id': item.get('id'),
        'name': item.get('name') or item.get('display_name', ''),
        'display_name': item.get('display_name') or item.get('name', ''),
        'lat': lat,
        'lng': lng,
        'address': item.get('address') or {},
        'category': item.get('category'),
        'source': 'gebeta',
    }


def _normalize_nominatim_result(item):
    display_name = item.get('display_name', '')
    return {
        'id': str(item.get('place_id', '')),
        'name': display_name.split(',')[0].strip() if display_name else '',
        'display_name': display_name,
        'lat': _to_float(item.get('lat')),
        'lng': _to_float(item.get('lon')),
        'address': item.get('address') or {},
        'category': item.get('type'),
        'source': 'osm',
    }


def _valid_results(results):
    return [
        result for result in results
        if result.get('lat') is not None and result.get('lng') is not None
    ]


def geocode(query, limit=5, country='et', proximity=None, language=None):
    """Turn a text query into a list of places."""
    query = (query or '').strip()
    if not query:
        return []
    try:
        limit = max(1, min(int(limit or 5), 10))
    except (TypeError, ValueError):
        limit = 5

    if _gebeta_enabled():
        params = {'query': query, 'limit': limit}
        if country:
            params['country'] = country
        if proximity:
            params['proximity'] = proximity
        if language:
            params['language'] = language
        try:
            data = _http_get_json(_gebeta_url('/v2/search/geocode', params))
            results = (data.get('data') or {}).get('results') or []
            normalized = _valid_results([_normalize_gebeta_result(item) for item in results])
            if normalized:
                return normalized
            logger.info('Gebeta geocode returned no results for %r; using Nominatim', query)
        except HTTP_ERRORS as exc:
            logger.warning('Gebeta geocode failed (%s); using Nominatim', exc)

    return _nominatim_search(query, limit, country, language)


def _nominatim_search(query, limit, country='et', language=None):
    params = {'q': query, 'format': 'jsonv2', 'addressdetails': 1, 'limit': limit}
    if country:
        params['countrycodes'] = country
    if language:
        params['accept-language'] = language
    try:
        data = _http_get_json(f'{NOMINATIM_URL}/search?{urlencode(params)}')
    except HTTP_ERRORS as exc:
        logger.warning('Nominatim search failed: %s', exc)
        return []
    return _valid_results([_normalize_nominatim_result(item) for item in (data or [])])


def reverse_geocode(lat, lon, size=1):
    """Return the place(s) at a coordinate."""
    lat_value = _to_float(lat)
    lon_value = _to_float(lon)
    if lat_value is None or lon_value is None:
        raise ValueError('Valid lat and lon are required')
    try:
        size = max(1, min(int(size or 1), 5))
    except (TypeError, ValueError):
        size = 1

    if _gebeta_enabled():
        params = {'lat': lat_value, 'lon': lon_value, 'size': size}
        try:
            data = _http_get_json(_gebeta_url('/v2/search/reverse-geocoding', params))
            results = (data.get('data') or {}).get('results') or []
            normalized = _valid_results([_normalize_gebeta_result(item) for item in results])
            if normalized:
                return normalized
        except HTTP_ERRORS as exc:
            logger.warning('Gebeta reverse geocode failed (%s); using Nominatim', exc)

    params = {'lat': lat_value, 'lon': lon_value, 'format': 'jsonv2', 'addressdetails': 1}
    try:
        data = _http_get_json(f'{NOMINATIM_URL}/reverse?{urlencode(params)}')
    except HTTP_ERRORS as exc:
        logger.warning('Nominatim reverse geocode failed: %s', exc)
        return []
    item = _normalize_nominatim_result(data) if data else None
    return _valid_results([item]) if item else []


def _parse_point(value):
    if isinstance(value, (list, tuple)) and len(value) >= 2:
        latitude, longitude = float(value[0]), float(value[1])
    else:
        text = str(value or '')
        for char in '{}[]()':
            text = text.replace(char, '')
        parts = [part.strip() for part in text.replace(';', ',').split(',') if part.strip()]
        if len(parts) < 2:
            raise ValueError('Expected a point as "lat,lng"')
        latitude, longitude = float(parts[0]), float(parts[1])
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError('Latitude or longitude is out of range')
    return latitude, longitude


def directions(origin, destination, waypoints=None):
    """Return a driving route and normalized turn instructions."""
    origin_point = _parse_point(origin)
    destination_point = _parse_point(destination)

    if _gebeta_enabled():
        params = {
            'origin': _format_gebeta_point(origin_point),
            'destination': _format_gebeta_point(destination_point),
        }
        if waypoints:
            params['waypoints'] = _format_gebeta_waypoints(waypoints)
        result = _gebeta_directions(params)
        if result is not None:
            return result

    return _osrm_directions(origin_point, destination_point)


def _gebeta_directions(params):
    """GET /api/route/direction/ (https://docs.gebeta.app/direction).

    The documented request only returns the geometry, distance and time. The
    turn-by-turn maneuvers the driver navigation shows come from Gebeta's
    Valhalla-style response (``instruction=1&format=valhalla``), which is tried
    first; if that is ever rejected the documented plain request is used.
    """
    for extra in ({'instruction': 1, 'format': 'valhalla'}, {}):
        try:
            data = _http_get_json(_gebeta_url('/api/route/direction/', {**params, **extra}))
            result = _normalize_gebeta_route(data)
            if result is not None:
                return result
            logger.warning('Gebeta directions returned no usable route (params %r)', extra)
        except HTTP_ERRORS as exc:
            logger.warning('Gebeta directions failed (%s; params %r)', exc, extra)
    return None


def _decode_valhalla_shape(shape, precision=1e5):
    """Decode Valhalla's encoded polyline into [lat, lon] points at the given precision."""
    if not isinstance(shape, str):
        return []
    coordinates = []
    index = latitude = longitude = 0
    try:
        while index < len(shape):
            deltas = []
            for _ in range(2):
                result = shift = 0
                while True:
                    value = ord(shape[index]) - 63
                    index += 1
                    result |= (value & 0x1f) << shift
                    shift += 5
                    if value < 0x20:
                        break
                deltas.append(~(result >> 1) if result & 1 else result >> 1)
            latitude += deltas[0]
            longitude += deltas[1]
            coordinates.append([latitude / precision, longitude / precision])
    except (IndexError, TypeError, ValueError):
        return []
    return coordinates


def _decode_trip_shape(trip, leg):
    """Decode a leg's shape, detecting its precision.

    Gebeta encodes the shape with 1e6 precision while plain Valhalla uses 1e5;
    the decoding whose first point matches the reported origin is used.
    """
    shape = leg.get('shape')
    if not isinstance(shape, str):
        return []
    decoded = {
        precision: _valid_route_coordinates(_decode_valhalla_shape(shape, precision))
        for precision in (1e5, 1e6)
    }
    if not decoded[1e5]:
        return decoded[1e6]
    if not decoded[1e6]:
        return decoded[1e5]
    locations = trip.get('locations') or []
    origin = locations[0] if locations and isinstance(locations[0], dict) else {}
    lat, lon = _finite_float(origin.get('lat')), _finite_float(origin.get('lon'))
    if lat is None or lon is None:
        return decoded[1e5]
    return min(
        decoded.values(),
        key=lambda points: (points[0][0] - lat) ** 2 + (points[0][1] - lon) ** 2,
    )


def _valid_route_coordinates(coordinates):
    result = []
    for point in coordinates or []:
        if not isinstance(point, (list, tuple)) or len(point) < 2:
            return []
        latitude = _finite_float(point[0])
        longitude = _finite_float(point[1])
        if (
            latitude is not None
            and longitude is not None
            and -90 <= latitude <= 90
            and -180 <= longitude <= 180
        ):
            result.append([latitude, longitude])
        else:
            return []
    return result


def _length_scale_per_meter(units):
    """Factor converting a Valhalla trip length to meters.

    Gebeta's turn-by-turn response reports ``units: kilometers`` (``miles`` on
    request); when ``units`` is absent the value is taken as meters.
    """
    return {'kilometers': 1000.0, 'miles': 1609.344}.get(units, 1.0)


def _normalize_gebeta_route(data):
    if not isinstance(data, dict):
        return None

    trip = data.get('trip') or {}
    legs = trip.get('legs') or []
    leg = legs[0] if legs and isinstance(legs[0], dict) else {}
    length_scale = _length_scale_per_meter(trip.get('units'))
    coordinates = _decode_trip_shape(trip, leg)
    instructions = []
    for maneuver in leg.get('maneuvers') or []:
        if not isinstance(maneuver, dict):
            continue
        text = (
            maneuver.get('instruction')
            or maneuver.get('verbal_pre_transition_instruction')
            or maneuver.get('verbal_transition_alert_instruction')
            or maneuver.get('verbal_post_transition_instruction')
        )
        if not text:
            continue
        raw_shape_index = _finite_float(maneuver.get('begin_shape_index'))
        instructions.append({
            'instruction': str(text),
            'distance_meters': max(0, (_finite_float(maneuver.get('length')) or 0) * length_scale),
            'duration_seconds': max(0, _finite_float(maneuver.get('time')) or 0),
            'shape_index': max(
                0,
                int(raw_shape_index) if raw_shape_index is not None and math.isfinite(raw_shape_index) else 0,
            ),
        })

    if len(coordinates) < 2:
        coordinates = _valid_route_coordinates(data.get('direction'))
    if len(coordinates) < 2:
        return None

    summary = trip.get('summary') or leg.get('summary') or {}
    distance_meters = _finite_float(summary.get('length'))
    if distance_meters is not None:
        distance_meters *= length_scale
    duration_seconds = _finite_float(summary.get('time'))
    if distance_meters is None:
        # The plain documented response reports meters in "totalDistance".
        distance_meters = _finite_float(data.get('totalDistance'))
    if duration_seconds is None:
        duration_seconds = _finite_float(data.get('timetaken'))
    distance_meters = max(0, distance_meters or 0)
    duration_seconds = max(0, duration_seconds or 0)
    return {
        'distance': round(distance_meters / 1000, 3),
        'duration': round(duration_seconds / 60, 1),
        'distance_meters': distance_meters,
        'duration_seconds': duration_seconds,
        'coordinates': coordinates,
        'instructions': instructions,
        'source': 'gebeta',
    }


def _format_gebeta_point(point):
    """Format a (lat, lon) pair the way Gebeta documents it: ``{lat,lng}``."""
    return f'{{{point[0]},{point[1]}}}'


def _format_gebeta_waypoints(waypoints):
    formatted = [_format_gebeta_point(_parse_point(point)) for point in waypoints]
    return '[' + ','.join(formatted) + ']'


def _osrm_directions(origin, destination):
    coordinates = f'{origin[1]},{origin[0]};{destination[1]},{destination[0]}'
    params = {'overview': 'full', 'geometries': 'geojson', 'steps': 'true'}
    url = f'{OSRM_URL}/route/v1/driving/{coordinates}?{urlencode(params)}'
    try:
        data = _http_get_json(url)
        routes = data.get('routes') or []
        if not routes:
            return None
        route = routes[0]
        points = _valid_route_coordinates(
            [[point[1], point[0]] for point in (route.get('geometry') or {}).get('coordinates') or []]
        )
        if len(points) < 2:
            return None

        instructions = []
        legs = route.get('legs') or []
        steps = (legs[0].get('steps') or []) if legs and isinstance(legs[0], dict) else []
        for step in steps:
            if not isinstance(step, dict):
                continue
            maneuver = step.get('maneuver') or {}
            kind = maneuver.get('type') or 'continue'
            modifier = maneuver.get('modifier') or ''
            road = step.get('name') or ''
            action = {
                'depart': 'Head out',
                'turn': f'Turn {modifier}'.strip(),
                'continue': 'Continue',
                'new name': 'Continue',
                'merge': 'Merge',
                'on ramp': 'Take the ramp',
                'off ramp': 'Take the exit',
                'fork': f'Keep {modifier}'.strip(),
                'roundabout': 'Enter the roundabout',
                'rotary': 'Enter the rotary',
                'end of road': f'Turn {modifier}'.strip(),
                'arrive': 'Arrive at the destination',
                'notification': 'Continue',
            }.get(kind, 'Continue')
            instruction = f'{action} onto {road}' if road and kind not in ('arrive', 'depart') else action
            location = maneuver.get('location') or []
            if len(location) >= 2:
                step_point = [float(location[1]), float(location[0])]
                shape_index = min(
                    range(len(points)),
                    key=lambda index: (
                        (points[index][0] - step_point[0]) ** 2
                        + (points[index][1] - step_point[1]) ** 2
                    ),
                )
            else:
                shape_index = 0
            instructions.append({
                'instruction': instruction,
                'distance_meters': max(0, _finite_float(step.get('distance')) or 0),
                'duration_seconds': max(0, _finite_float(step.get('duration')) or 0),
                'shape_index': shape_index,
            })

        distance_meters = max(0, _finite_float(route.get('distance')) or 0)
        duration_seconds = max(0, _finite_float(route.get('duration')) or 0)
        return {
            'distance': round(distance_meters / 1000, 3),
            'duration': round(duration_seconds / 60, 1),
            'distance_meters': distance_meters,
            'duration_seconds': duration_seconds,
            'coordinates': points,
            'instructions': instructions,
            'source': 'osrm',
        }
    except (HTTP_ERRORS + (IndexError,)) as exc:
        logger.warning('OSRM directions failed: %s', exc)
        return None


def tile_url(z, x, y):
    """Build the upstream tile URL, preferring Gebeta when configured."""
    z = int(z)
    if z < 0 or z > 22:
        raise ValueError('Invalid tile zoom')
    max_index = (1 << z) - 1
    if not (0 <= int(x) <= max_index and 0 <= int(y) <= max_index):
        raise ValueError('Invalid tile coordinates')

    if _gebeta_enabled():
        base = getattr(settings, 'GEBETA_TILES_BASE_URL', 'https://tiles.gebeta.app').rstrip('/')
        style = getattr(settings, 'GEBETA_TILE_STYLE', 'raster') or 'raster'
        return f'{base}/tiles/{style}/{z}/{x}/{y}.png?apiKey={settings.GEBETA_MAPS_API_KEY}'

    fallback = getattr(
        settings, 'MAP_TILE_FALLBACK_URL',
        'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    )
    return fallback.format(z=z, x=x, y=y)


def fetch_tile(z, x, y):
    """Fetch a raster tile from the configured provider."""
    url = tile_url(z, x, y)
    request = Request(url, headers={'Accept': 'image/png,image/*', 'User-Agent': USER_AGENT})
    with urlopen(request, timeout=_timeout()) as response:
        content_type = response.headers.get('Content-Type', 'image/png')
        return response.read(), content_type
