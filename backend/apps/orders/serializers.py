from rest_framework import serializers
from decimal import Decimal
from django.utils import timezone
from .models import Order, OrderItem, OrderStatusHistory, OrderRating, CartItem
from ..menu.serializers import FoodSerializer
from django.apps import apps
from ..accounts.location import is_location_stale


class OrderItemSerializer(serializers.ModelSerializer):
    food = FoodSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'order', 'food', 'meal', 'combo', 'name', 'quantity', 'unit_price',
                  'total_price', 'size', 'addons', 'notes', 'preparation_steps')


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = ('id', 'order', 'status', 'notes', 'updated_by', 'is_customer_notified',
                  'is_restaurant_notified', 'is_rider_notified', 'created_at')


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)
    restaurant_latitude = serializers.SerializerMethodField()
    restaurant_longitude = serializers.SerializerMethodField()
    rider_latitude = serializers.SerializerMethodField()
    rider_longitude = serializers.SerializerMethodField()
    rider_location_updated_at = serializers.SerializerMethodField()
    rider_location_is_stale = serializers.SerializerMethodField()
    estimated_arrival = serializers.SerializerMethodField()
    distance_remaining = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'order_number', 'customer', 'customer_email', 'restaurant', 'restaurant_name',
                  'order_type', 'status', 'payment_status', 'items_count', 'subtotal', 'discount',
                  'delivery_fee', 'service_fee', 'tax_amount', 'total', 'currency', 'notes',
                  'delivery_notes', 'address', 'delivery_location', 'estimated_delivery_time',
                  'actual_delivery_time', 'restaurant_latitude', 'restaurant_longitude',
                  'rider_latitude', 'rider_longitude', 'rider_location_updated_at',
                  'rider_location_is_stale', 'estimated_arrival', 'distance_remaining',
                  'items', 'status_history', 'created_at', 'updated_at')
        read_only_fields = ('id', 'order_number', 'customer', 'created_at', 'updated_at')

    def _delivery_ctx(self, order):
        delivery = getattr(order, 'delivery', None)
        rider_loc = None
        delivery_status = None
        distance_km = None
        location_updated_at = None
        if delivery is not None:
            delivery_status = delivery.status
            distance_km = delivery.distance_km
            rider = delivery.rider
            if rider is not None:
                profile = getattr(rider, 'rider_profile', None)
                if profile is not None and profile.current_location:
                    rider_loc = profile.current_location
                    location_updated_at = profile.last_location_updated_at
            if rider_loc is not None and location_updated_at is None:
                last_point = delivery.tracking_points.order_by('-recorded_at').first()
                if last_point is not None:
                    rider_loc = {'latitude': last_point.latitude, 'longitude': last_point.longitude}
                    location_updated_at = last_point.recorded_at
            if rider_loc is None:
                last_point = delivery.tracking_points.order_by('-recorded_at').first()
                if last_point is not None:
                    rider_loc = {'latitude': last_point.latitude, 'longitude': last_point.longitude}
                    location_updated_at = last_point.recorded_at
        return delivery, rider_loc, delivery_status, distance_km, location_updated_at

    def get_restaurant_latitude(self, obj):
        return obj.restaurant.latitude

    def get_restaurant_longitude(self, obj):
        return obj.restaurant.longitude

    def get_rider_latitude(self, obj):
        return self._delivery_ctx(obj)[1].get('latitude') if self._delivery_ctx(obj)[1] else None

    def get_rider_longitude(self, obj):
        return self._delivery_ctx(obj)[1].get('longitude') if self._delivery_ctx(obj)[1] else None

    def get_rider_location_updated_at(self, obj):
        return self._delivery_ctx(obj)[4]

    def get_rider_location_is_stale(self, obj):
        return is_location_stale(self._delivery_ctx(obj)[4])

    def get_estimated_arrival(self, obj):
        delivery, rider_loc, delivery_status, distance_km, updated_at = self._delivery_ctx(obj)
        if (
            delivery is not None
            and delivery_status in ('PICKED_UP', 'ON_THE_WAY', 'ARRIVED')
            and not is_location_stale(updated_at)
        ):
            dropoff = delivery.dropoff_location or {}
            rider = rider_loc or {}
            if rider.get('latitude') is not None and (dropoff.get('latitude') is not None or dropoff.get('longitude') is not None):
                import math
                try:
                    lat1 = float(rider['latitude'])
                    lon1 = float(rider['longitude'])
                    lat2 = float(dropoff.get('latitude', 0))
                    lon2 = float(dropoff.get('longitude', 0))
                    p1, p2 = math.radians(lat1), math.radians(lat2)
                    dp = math.radians(lat2 - lat1)
                    dl = math.radians(lon2 - lon1)
                    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
                    km = 2 * 6371.0 * math.asin(math.sqrt(a))
                    minutes = max(1, int((km / 25) * 60))
                    return (timezone.now() + timezone.timedelta(minutes=minutes)).isoformat()
                except (ValueError, TypeError):
                    pass
        if obj.estimated_delivery_time:
            return obj.estimated_delivery_time.isoformat()
        return None

    def get_distance_remaining(self, obj):
        delivery, rider_loc, delivery_status, distance_km, updated_at = self._delivery_ctx(obj)
        if is_location_stale(updated_at):
            return None
        dropoff = delivery.dropoff_location if delivery is not None else {}
        rider = rider_loc or {}
        if rider.get('latitude') is not None and dropoff:
            import math
            try:
                lat1, lon1 = float(rider['latitude']), float(rider['longitude'])
                lat2, lon2 = float(dropoff.get('latitude', 0)), float(dropoff.get('longitude', 0))
                if lat2 == 0 and lon2 == 0:
                    raise ValueError
                p1, p2 = math.radians(lat1), math.radians(lat2)
                dp = math.radians(lat2 - lat1)
                dl = math.radians(lon2 - lon1)
                a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
                km = 2 * 6371.0 * math.asin(math.sqrt(a))
                return f'{km:.1f} km'
            except (ValueError, TypeError):
                pass
        if distance_km is not None:
            return f'{distance_km:.1f} km'
        return None


class OrderCreateSerializer(serializers.ModelSerializer):
    items = serializers.ListField(write_only=True)
    payment_method = serializers.CharField(required=False, allow_blank=True)
    delivery_type = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True, write_only=True)
    delivery_location = serializers.JSONField(required=False, default=dict)

    class Meta:
        model = Order
        fields = ('id', 'order_number', 'restaurant', 'order_type', 'address', 'delivery_location',
                  'notes', 'delivery_notes', 'items', 'payment_method', 'delivery_type')
        read_only_fields = ('id', 'order_number')

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        payment_method = validated_data.pop('payment_method', 'CASH')
        delivery_type = validated_data.pop('delivery_type', 'standard')
        address_text = validated_data.pop('address', '')
        delivery_loc = validated_data.pop('delivery_location', {})

        restaurant = validated_data.get('restaurant')
        if restaurant is not None and (not restaurant.is_open_now or not restaurant.accepts_orders):
            raise serializers.ValidationError({
                'restaurant': 'This restaurant is currently closed and not accepting new orders.'
            })

        validated_data['customer'] = self.context['request'].user
        resolved_address = None
        if address_text:
            from ..locations.models import Address
            if str(address_text).isdigit():
                resolved_address = Address.objects.filter(
                    pk=int(address_text), user=self.context['request'].user
                ).first()
            if resolved_address is not None:
                validated_data['address'] = resolved_address
                delivery_loc['address'] = (
                    resolved_address.address_text or resolved_address.street or delivery_loc.get('address', '')
                )
                if not delivery_loc.get('latitude') and resolved_address.latitude is not None:
                    delivery_loc['latitude'] = resolved_address.latitude
                    delivery_loc['longitude'] = resolved_address.longitude
            else:
                delivery_loc['address'] = address_text
        validated_data['delivery_location'] = delivery_loc
        validated_data['metadata'] = {
            'payment_method': payment_method,
            'delivery_type': delivery_type,
        }

        try:
            from constance import config as constance_config
            validated_data['currency'] = (
                validated_data.pop('currency', '')
                or str(getattr(constance_config, 'PLATFORM_CURRENCY', 'ETB') or 'ETB')
            )
        except Exception:
            validated_data['currency'] = validated_data.pop('currency', '') or 'ETB'

        order = Order.objects.create(**validated_data)

        Food = apps.get_model('menu', 'Food')
        Size = apps.get_model('menu', 'Size')
        Addon = apps.get_model('menu', 'Addon')
        subtotal = Decimal('0.00')
        items_count = 0
        for item_data in items_data:
            food_id = item_data.get('food') or item_data.get('food_id')
            food = Food.objects.filter(id=food_id).first() if food_id else None

            if food is None or food.restaurant_id != order.restaurant_id:
                raise serializers.ValidationError({
                    'items': f'Invalid food item "{food_id or item_data.get("name", "?")}" for this restaurant.'
                })
            if food.status == 'DISCONTINUED':
                raise serializers.ValidationError({'items': f'"{food.name}" is no longer available.'})
            if food.status == 'OUT_OF_STOCK':
                raise serializers.ValidationError({'items': f'"{food.name}" is out of stock.'})

            try:
                quantity = int(item_data.get('quantity', 1))
            except (TypeError, ValueError):
                quantity = 1
            if quantity < 1:
                raise serializers.ValidationError({'items': 'Quantity must be at least 1.'})
            if quantity > food.max_order_quantity:
                raise serializers.ValidationError({
                    'items': f'Maximum quantity for "{food.name}" is {food.max_order_quantity}.'
                })

            # Price is computed server-side only — client-supplied prices are ignored.
            unit_price = Decimal(str(food.effective_price))

            size_name = str(item_data.get('size', '') or '').strip()
            if size_name:
                size = Size.objects.filter(
                    food=food, name__iexact=size_name, is_active=True
                ).first()
                if size is not None:
                    unit_price += Decimal(str(size.price_adjustment))

            addons_data = item_data.get('addons') or []
            if isinstance(addons_data, dict):
                addons_data = list(addons_data.keys())
            addon_ids = []
            for addon_ref in addons_data:
                if isinstance(addon_ref, dict):
                    addon_id = addon_ref.get('id')
                else:
                    addon_id = addon_ref
                addon = Addon.objects.filter(id=addon_id, restaurant_id=order.restaurant_id, is_active=True).first()
                if addon is not None:
                    unit_price += Decimal(str(addon.price))
                    addon_ids.append(addon.id)
            addon_names = list(Addon.objects.filter(id__in=addon_ids).values_list('name', flat=True))

            if unit_price <= 0:
                raise serializers.ValidationError({'items': f'Invalid price for "{food.name}".'})

            total_price = (unit_price * quantity).quantize(Decimal('0.01'))
            OrderItem.objects.create(
                order=order,
                food=food,
                name=food.name,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price,
                size=size_name,
                addons=addon_names,
                notes=item_data.get('notes', ''),
            )
            subtotal += total_price
            items_count += quantity

        try:
            from constance import config as constance_config
            delivery_fee_base = Decimal(str(constance_config.DELIVERY_FEE_BASE))
            express_delivery_fee = Decimal(str(constance_config.EXPRESS_DELIVERY_FEE))
            free_delivery_threshold = Decimal(str(constance_config.FREE_DELIVERY_THRESHOLD))
            tax_percentage = Decimal(str(constance_config.TAX_PERCENTAGE))
        except Exception:
            delivery_fee_base = Decimal('5.00')
            express_delivery_fee = Decimal('3.99')
            free_delivery_threshold = Decimal('50.00')
            tax_percentage = Decimal('8')

        delivery_fee = Decimal('0.00') if subtotal >= free_delivery_threshold else delivery_fee_base
        express_fee = express_delivery_fee if delivery_type == 'express' else Decimal('0.00')
        tax_amount = (subtotal * tax_percentage / Decimal('100')).quantize(Decimal('0.01'))
        order_total = (subtotal + delivery_fee + express_fee + tax_amount).quantize(Decimal('0.01'))

        order.items_count = items_count
        order.subtotal = subtotal
        order.delivery_fee = delivery_fee + express_fee
        order.tax_amount = tax_amount
        order.total = order_total
        if resolved_address is not None:
            order.address = resolved_address
        order.save()

        return order


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ('id', 'customer', 'restaurant', 'food', 'quantity', 'size', 'addons', 'notes', 'is_saved')
        read_only_fields = ('id', 'customer')