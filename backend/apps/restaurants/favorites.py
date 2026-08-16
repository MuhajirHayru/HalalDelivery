from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Restaurant, FavoriteRestaurant
from .serializers import normalize_cuisine_types


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def favorites_list(request):
    favorites = FavoriteRestaurant.objects.filter(user=request.user).select_related('restaurant')
    results = []
    for favorite in favorites:
        restaurant = favorite.restaurant
        image = restaurant.logo.url if restaurant.logo else (restaurant.cover_image.url if restaurant.cover_image else '')
        cuisine = ', '.join(normalize_cuisine_types(restaurant.cuisine_types)) or restaurant.restaurant_type
        results.append({
            'id': restaurant.id,
            'name': restaurant.name,
            'image': image,
            'cuisine': cuisine,
            'rating': float(restaurant.rating),
            'deliveryTime': restaurant.estimated_prep_time,
            'is_open': restaurant.is_active,
            'favorited_at': favorite.created_at.isoformat(),
        })
    return Response({'results': results, 'count': len(results)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def favorites_add(request):
    restaurant_id = request.data.get('restaurant_id') or request.data.get('restaurant')
    if not restaurant_id:
        return Response({'error': 'restaurant_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    restaurant = Restaurant.objects.filter(id=restaurant_id, is_deleted=False).first()
    if restaurant is None:
        return Response({'error': 'Restaurant not found'}, status=status.HTTP_404_NOT_FOUND)
    favorite, created = FavoriteRestaurant.objects.get_or_create(
        user=request.user, restaurant=restaurant
    )
    return Response(
        {'detail': 'Added to favorites', 'restaurant_id': restaurant.id, 'created': created},
        status=status.HTTP_201_CREATED,
    )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def favorites_remove(request, pk=None):
    removed = FavoriteRestaurant.objects.filter(user=request.user, restaurant_id=pk).delete()[0]
    return Response(status=status.HTTP_204_NO_CONTENT)
