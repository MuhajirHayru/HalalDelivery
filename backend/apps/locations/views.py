import logging

from django.http import HttpResponse
from django.views.decorators.http import require_GET
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from . import maps
from .models import Address, City

logger = logging.getLogger(__name__)


def _resolve_city(value):
    """Resolve a city by numeric id or name; return None for invalid input."""
    if not value:
        return None
    if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
        return City.objects.filter(id=int(value), is_active=True).first()
    return City.objects.filter(name__iexact=str(value), is_active=True).first()


def _resolve_zone(value):
    """Resolve a zone by numeric id or name; return None for invalid input."""
    if not value:
        return None
    from .models import Zone
    if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
        return Zone.objects.filter(id=int(value), is_active=True).first()
    return Zone.objects.filter(name__iexact=str(value), is_active=True).first()


def _address_payload(address):
    return {
        'id': address.id,
        'label': address.label,
        'address': address.address_text,
        'street': address.street,
        'city': address.city.name if address.city_id else '',
        'city_id': address.city_id,
        'zone': address.zone.name if address.zone_id else '',
        'zone_id': address.zone_id,
        'postal_code': address.postal_code,
        'latitude': address.latitude,
        'longitude': address.longitude,
        'is_default': address.is_default,
    }


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def addresses_list(request):
    addresses = Address.objects.filter(user=request.user).order_by('-is_default', '-created_at')
    return Response({'results': [_address_payload(a) for a in addresses], 'count': addresses.count()})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def addresses_create(request):
    if request.user.role == 'DELIVERY_RIDER':
        return Response({'error': 'Riders do not manage delivery addresses'}, status=status.HTTP_403_FORBIDDEN)

    data = request.data
    city_id = data.get('city_id') or data.get('city')
    zone_id = data.get('zone_id') or data.get('zone')
    city = _resolve_city(city_id)
    zone = None
    if zone_id:
        from .models import Zone
        zone = _resolve_zone(zone_id)

    address = Address.objects.create(
        user=request.user,
        label=data.get('label', ''),
        street=data.get('street', '') or data.get('address', ''),
        city=city,
        zone=zone,
        postal_code=data.get('postal_code', ''),
        latitude=data.get('latitude'),
        longitude=data.get('longitude'),
        extra=data.get('extra', {}),
        is_default=bool(data.get('is_default', False)),
    )

    if address.is_default:
        Address.objects.filter(user=request.user).exclude(id=address.id).update(is_default=False)

    return Response(_address_payload(address), status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def addresses_detail(request, pk=None):
    address = Address.objects.filter(pk=pk, user=request.user).first()
    if address is None:
        return Response({'error': 'Address not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(_address_payload(address))

    if request.method == 'DELETE':
        address.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    data = request.data
    if 'label' in data:
        address.label = data['label']
    if 'street' in data:
        address.street = data['street']
    if 'city_id' in data:
        address.city = _resolve_city(data['city_id'])
    if 'zone_id' in data:
        address.zone = _resolve_zone(data['zone_id'])
    if 'postal_code' in data:
        address.postal_code = data['postal_code']
    if 'latitude' in data:
        address.latitude = data['latitude']
    if 'longitude' in data:
        address.longitude = data['longitude']
    if 'is_default' in data:
        address.is_default = bool(data['is_default'])
    address.save()

    if address.is_default:
        Address.objects.filter(user=request.user).exclude(id=address.id).update(is_default=False)

    return Response(_address_payload(address))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cities_list(request):
    cities = City.objects.filter(is_active=True).order_by('name')
    return Response({
        'results': [
            {'id': c.id, 'name': c.name, 'country': c.country, 'latitude': c.latitude, 'longitude': c.longitude}
            for c in cities
        ],
        'count': cities.count(),
    })


# ---------------------------------------------------------------------------
# Maps (Gebeta with OpenStreetMap fallback)
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([AllowAny])
def map_geocode(request):
    query = request.query_params.get('q') or request.query_params.get('query') or ''
    if not query.strip():
        return Response({'results': []})

    try:
        limit = int(request.query_params.get('limit', 5))
    except (TypeError, ValueError):
        limit = 5

    results = maps.geocode(
        query,
        limit=limit,
        country=request.query_params.get('country', 'et'),
        proximity=request.query_params.get('proximity'),
        language=request.query_params.get('language'),
    )
    return Response({'results': results})


@api_view(['GET'])
@permission_classes([AllowAny])
def map_reverse_geocode(request):
    lat = request.query_params.get('lat')
    lon = request.query_params.get('lon') or request.query_params.get('lng')
    if lat in (None, '') or lon in (None, ''):
        return Response(
            {'error': 'lat and lon query parameters are required'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        results = maps.reverse_geocode(lat, lon, size=request.query_params.get('size', 1))
    except ValueError as exc:
        return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'results': results})


@api_view(['GET'])
@permission_classes([AllowAny])
def map_directions(request):
    origin = request.query_params.get('origin')
    destination = request.query_params.get('destination')
    if not origin or not destination:
        return Response(
            {'error': 'origin and destination query parameters are required'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        route = maps.directions(origin, destination)
    except (TypeError, ValueError) as exc:
        return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    if route is None:
        return Response({'error': 'No route found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(route)


@require_GET
def map_tile(request, z, x, y):
    try:
        content, content_type = maps.fetch_tile(z, x, y)
    except ValueError:
        return HttpResponse(status=status.HTTP_404_NOT_FOUND)
    except maps.HTTP_ERRORS as exc:
        logger.warning('Map tile %s/%s/%s failed: %s', z, x, y, exc)
        return HttpResponse(status=status.HTTP_502_BAD_GATEWAY)

    response = HttpResponse(content, content_type=content_type)
    response['Cache-Control'] = 'public, max-age=86400'
    return response
