from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory, OrderRating, CartItem
from ..menu.serializers import FoodSerializer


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

    class Meta:
        model = Order
        fields = ('id', 'order_number', 'customer', 'customer_email', 'restaurant', 'restaurant_name',
                  'order_type', 'status', 'payment_status', 'items_count', 'subtotal', 'discount',
                  'delivery_fee', 'service_fee', 'tax_amount', 'total', 'currency', 'notes',
                  'delivery_notes', 'address', 'delivery_location', 'estimated_delivery_time',
                  'actual_delivery_time', 'items', 'status_history', 'created_at', 'updated_at')
        read_only_fields = ('id', 'order_number', 'customer', 'created_at', 'updated_at')


class OrderCreateSerializer(serializers.ModelSerializer):
    items = serializers.ListField(write_only=True)

    class Meta:
        model = Order
        fields = ('restaurant', 'order_type', 'address', 'delivery_location', 'notes', 'delivery_notes', 'items')

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        validated_data['customer'] = self.context['request'].user
        order = Order.objects.create(**validated_data)
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        return order


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ('id', 'customer', 'restaurant', 'food', 'quantity', 'size', 'addons', 'notes', 'is_saved')
        read_only_fields = ('id', 'customer')