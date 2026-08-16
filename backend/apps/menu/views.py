from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import MenuCategory, Food, FoodImage, FoodVideo, Size, Addon, AddonCategory, Meal, Combo, SpecialOffer
from .serializers import MenuCategorySerializer, FoodSerializer, FoodImageSerializer, FoodVideoSerializer, SizeSerializer, AddonSerializer, AddonCategorySerializer, MealSerializer, ComboSerializer, SpecialOfferSerializer
from ..restaurants.permissions import CanManageMenu
from ..restaurants.services import restaurants_for_user
from .public import public_food_payload


class MenuAccessMixin:
    """Restrict menu CRUD to the caller's own restaurants (tenant isolation)."""

    def get_managed_restaurants(self):
        return restaurants_for_user(self.request.user)

    def scoped_queryset(self, queryset):
        if self.request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return queryset
        return queryset.filter(restaurant__in=self.get_managed_restaurants())

    def assert_restaurant_access(self, restaurant):
        if self.request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return
        if not self.get_managed_restaurants().filter(pk=restaurant.pk).exists():
            raise PermissionDenied('You do not have access to this restaurant')

    def resolve_restaurant(self, validated_data):
        restaurant = validated_data.get('restaurant')
        if restaurant is None:
            raise ValidationError({'restaurant': 'restaurant is required'})
        self.assert_restaurant_access(restaurant)
        return restaurant

    def force_restaurant(self, validated_data):
        restaurant = validated_data.get('restaurant')
        if restaurant is None:
            restaurant = self.get_managed_restaurants().first()
            if restaurant is None:
                raise PermissionDenied('No restaurant available for this user')
            validated_data['restaurant'] = restaurant
        self.assert_restaurant_access(restaurant)
        return restaurant

    def perform_create(self, serializer):
        if 'restaurant' in serializer.fields:
            self.resolve_restaurant(serializer.validated_data)
        serializer.save()

    def perform_update(self, serializer):
        instance = serializer.instance
        if 'restaurant' in serializer.fields:
            restaurant = serializer.validated_data.get('restaurant')
            if restaurant is None:
                restaurant = instance.restaurant
            elif restaurant.pk != instance.restaurant_id:
                raise ValidationError({'restaurant': 'Menu items cannot be moved between restaurants'})
            self.assert_restaurant_access(restaurant)
            serializer.validated_data['restaurant'] = instance.restaurant
        serializer.save()


class FoodLinkedAccessMixin:
    """Scope helpers for models that hang off a Food (sizes, images, videos)."""

    def get_managed_restaurants(self):
        return restaurants_for_user(self.request.user)

    def scoped_queryset(self, queryset):
        if self.request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return queryset
        return queryset.filter(food__restaurant__in=self.get_managed_restaurants())

    def assert_food_access(self, food):
        if self.request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return
        if not self.get_managed_restaurants().filter(pk=food.restaurant_id).exists():
            raise PermissionDenied('You do not have access to this food item')

    def resolve_food(self, validated_data):
        food = validated_data.get('food')
        if food is None:
            raise ValidationError({'food': 'food is required'})
        self.assert_food_access(food)
        return food


class MenuCategoryViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = MenuCategorySerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = MenuCategory.objects.select_related('restaurant').all()
        restaurant_id = self.request.query_params.get('restaurant_id')
        qs = self.scoped_queryset(qs)
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class FoodViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = FoodSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]
    filterset_fields = ['category', 'status', 'is_featured']

    def get_queryset(self):
        qs = Food.objects.select_related('category').all()
        restaurant_id = self.request.query_params.get('restaurant_id')
        qs = self.scoped_queryset(qs)
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs

    def perform_create(self, serializer):
        self.resolve_restaurant(serializer.validated_data)
        category = serializer.validated_data.get('category')
        if category is not None and category.restaurant_id != serializer.validated_data['restaurant'].pk:
            raise ValidationError({'category': 'Category does not belong to this restaurant'})
        serializer.save()

    def perform_update(self, serializer):
        instance = serializer.instance
        restaurant = serializer.validated_data.get('restaurant')
        if restaurant is None:
            restaurant = instance.restaurant
        elif restaurant.pk != instance.restaurant_id:
            raise ValidationError({'restaurant': 'Menu items cannot be moved between restaurants'})
        self.assert_restaurant_access(restaurant)
        category = serializer.validated_data.get('category')
        if category is not None and category.restaurant_id != instance.restaurant_id:
            raise ValidationError({'category': 'Category does not belong to this restaurant'})
        serializer.save()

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
        try:
            stock = int(stock)
        except (TypeError, ValueError):
            return Response({'error': 'stock must be a number'}, status=status.HTTP_400_BAD_REQUEST)
        if stock < 0:
            return Response({'error': 'stock cannot be negative'}, status=status.HTTP_400_BAD_REQUEST)
        food.stock = stock
        food.status = 'OUT_OF_STOCK' if stock == 0 else 'AVAILABLE'
        food.save()
        return Response({'message': 'Stock updated', 'stock': food.stock})


class FoodImageViewSet(FoodLinkedAccessMixin, viewsets.ModelViewSet):
    serializer_class = FoodImageSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = FoodImage.objects.select_related('food').all()
        qs = self.scoped_queryset(qs)
        food_id = self.request.query_params.get('food_id')
        if food_id:
            qs = qs.filter(food_id=food_id)
        return qs

    def perform_create(self, serializer):
        self.resolve_food(serializer.validated_data)
        serializer.save()

    def perform_update(self, serializer):
        self.assert_food_access(serializer.instance.food)
        serializer.save()


class SizeViewSet(FoodLinkedAccessMixin, viewsets.ModelViewSet):
    serializer_class = SizeSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = Size.objects.select_related('food').all()
        qs = self.scoped_queryset(qs)
        food_id = self.request.query_params.get('food_id')
        if food_id:
            qs = qs.filter(food_id=food_id)
        return qs

    def perform_create(self, serializer):
        self.resolve_food(serializer.validated_data)
        serializer.save()

    def perform_update(self, serializer):
        self.assert_food_access(serializer.instance.food)
        serializer.save()


class AddonViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = AddonSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = Addon.objects.select_related('restaurant').all()
        qs = self.scoped_queryset(qs)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class AddonCategoryViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = AddonCategorySerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = AddonCategory.objects.select_related('restaurant').all()
        qs = self.scoped_queryset(qs)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class MealViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = MealSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = Meal.objects.select_related('restaurant').all()
        qs = self.scoped_queryset(qs)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class ComboViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = ComboSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = Combo.objects.select_related('restaurant').all()
        qs = self.scoped_queryset(qs)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class SpecialOfferViewSet(MenuAccessMixin, viewsets.ModelViewSet):
    serializer_class = SpecialOfferSerializer
    permission_classes = [IsAuthenticated, CanManageMenu]

    def get_queryset(self):
        qs = SpecialOffer.objects.select_related('restaurant').all()
        qs = self.scoped_queryset(qs)
        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs


class PublicMenuCategoriesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        restaurant_id = request.query_params.get('restaurant_id')
        if not restaurant_id:
            return Response({'detail': 'restaurant_id is required'}, status=400)
        categories = MenuCategory.objects.filter(
            restaurant_id=restaurant_id, is_active=True
        ).order_by('sort_order')
        data = [{'id': c.id, 'name': c.name, 'description': c.description, 'sort_order': c.sort_order} for c in categories]
        return Response(data)


class PublicMenuFoodsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        restaurant_id = request.query_params.get('restaurant_id')
        if not restaurant_id:
            return Response({'detail': 'restaurant_id is required'}, status=400)
        category_id = request.query_params.get('category_id')
        foods = Food.objects.filter(
            restaurant_id=restaurant_id, status='AVAILABLE',
        ).select_related('category').prefetch_related('images', 'sizes')
        if category_id:
            foods = foods.filter(category_id=category_id)
        data = [public_food_payload(food) for food in foods]
        return Response(data)
