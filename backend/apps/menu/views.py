from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from .models import MenuCategory, Food, FoodImage, FoodVideo, Size, Addon, AddonCategory, Meal, Combo, SpecialOffer
from .serializers import MenuCategorySerializer, FoodSerializer, FoodImageSerializer, FoodVideoSerializer, SizeSerializer, AddonSerializer, AddonCategorySerializer, MealSerializer, ComboSerializer, SpecialOfferSerializer
from ..restaurants.permissions import CanManageMenu


class MenuCategoryViewSet(viewsets.ModelViewSet):
    queryset = MenuCategory.objects.all().prefetch_related('foods')
    serializer_class = MenuCategorySerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return MenuCategory.objects.filter(restaurant_id=restaurant_id, is_active=True, restaurant__status='APPROVED')
        if self.request.user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF', 'ADMIN', 'SUPER_ADMIN'):
            return MenuCategory.objects.filter(restaurant__owner=self.request.user)
        return MenuCategory.objects.none()

    def get_serializer_class(self):
        if hasattr(self, 'action') and self.action in ('create',):
            return MenuCategorySerializer
        return MenuCategorySerializer


class FoodViewSet(viewsets.ModelViewSet):
    serializer_class = FoodSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]
    filterset_fields = ['category', 'status', 'is_featured']

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return Food.objects.filter(restaurant_id=restaurant_id, restaurant__status='APPROVED', is_deleted=False)
        if self.request.user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF', 'ADMIN', 'SUPER_ADMIN'):
            return Food.objects.filter(restaurant__owner=self.request.user, is_deleted=False)
        return Food.objects.filter(restaurant__status='APPROVED', is_deleted=False)

    @action(detail=True, methods=['patch'])
    def toggle_featured(self, request, pk=None):
        food = self.get_object()
        food.is_featured = not food.is_featured
        food.save()
        return Response({'is_featured': food.is_featured})

    @action(detail=True, methods=['post'])
    def upload_image(self, request, pk=None):
        food = self.get_object()
        image = request.FILES.get('image')
        if not image:
            return Response({'error': 'image is required'}, status=status.HTTP_400_BAD_REQUEST)
        FoodImage.objects.create(food=food, image=image, is_primary=not food.images.exists())
        return Response({'message': 'Image uploaded'})

    @action(detail=True, methods=['post'])
    def update_stock(self, request, pk=None):
        food = self.get_object()
        stock = request.data.get('stock')
        if stock is None:
            return Response({'error': 'stock is required'}, status=status.HTTP_400_BAD_REQUEST)
        food.stock = stock
        food.status = 'OUT_OF_STOCK' if int(stock) == 0 else 'AVAILABLE'
        food.save()
        return Response({'message': 'Stock updated', 'stock': food.stock})


class FoodImageViewSet(viewsets.ModelViewSet):
    serializer_class = FoodImageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        food_id = self.request.query_params.get('food_id')
        if food_id:
            return FoodImage.objects.filter(food_id=food_id)
        return FoodImage.objects.none()


class SizeViewSet(viewsets.ModelViewSet):
    serializer_class = SizeSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        food_id = self.request.query_params.get('food_id')
        return Size.objects.filter(food_id=food_id, is_active=True) if food_id else Size.objects.none()


class AddonViewSet(viewsets.ModelViewSet):
    serializer_class = AddonSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return Addon.objects.filter(restaurant_id=restaurant_id, is_active=True)
        return Addon.objects.none()


class AddonCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = AddonCategorySerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return AddonCategory.objects.filter(restaurant_id=restaurant_id, is_active=True)
        return AddonCategory.objects.none()


class MealViewSet(viewsets.ModelViewSet):
    serializer_class = MealSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return Meal.objects.filter(restaurant_id=restaurant_id, is_active=True)
        return Meal.objects.none()


class ComboViewSet(viewsets.ModelViewSet):
    serializer_class = ComboSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return Combo.objects.filter(restaurant_id=restaurant_id, is_active=True)
        return Combo.objects.none()


class SpecialOfferViewSet(viewsets.ModelViewSet):
    serializer_class = SpecialOfferSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            return SpecialOffer.objects.filter(restaurant_id=restaurant_id, is_active=True)
        return SpecialOffer.objects.none()