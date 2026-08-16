from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel
from decimal import Decimal


class OrderStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    PREPARING = 'PREPARING', 'Preparing'
    READY_FOR_PICKUP = 'READY_FOR_PICKUP', 'Ready for Pickup'
    ASSIGNED = 'ASSIGNED', 'Rider Assigned'
    PICKED_UP = 'PICKED_UP', 'Picked Up'
    ON_THE_WAY = 'ON_THE_WAY', 'On the Way'
    DELIVERED = 'DELIVERED', 'Delivered'
    CANCELLED = 'CANCELLED', 'Cancelled'
    REFUNDED = 'REFUNDED', 'Refunded'


class PaymentStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    PAID = 'PAID', 'Paid'
    FAILED = 'FAILED', 'Failed'
    REFUNDED = 'REFUNDED', 'Refunded'
    PARTIALLY_REFUNDED = 'PARTIALLY_REFUNDED', 'Partially Refunded'


class Order(BaseModel):
    ORDER_TYPE_CHOICES = (
        ('DELIVERY', 'Delivery'),
        ('PICKUP', 'Pickup'),
        ('DINE_IN', 'Dine In'),
    )

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=50, unique=True)
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE_CHOICES, default='DELIVERY')
    status = models.CharField(max_length=30, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    payment_status = models.CharField(max_length=30, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    items_count = models.PositiveIntegerField(default=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    service_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='USD')
    notes = models.TextField(blank=True)
    preparation_notes = models.TextField(blank=True)
    delivery_notes = models.TextField(blank=True)
    address = models.ForeignKey('locations.Address', on_delete=models.SET_NULL, null=True, blank=True)
    delivery_location = models.JSONField(default=dict, blank=True)
    estimated_delivery_time = models.DateTimeField(blank=True, null=True)
    actual_delivery_time = models.DateTimeField(blank=True, null=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    preparing_at = models.DateTimeField(blank=True, null=True)
    ready_at = models.DateTimeField(blank=True, null=True)
    picked_up_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    cancellation_reason = models.TextField(blank=True)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_cancelled = models.BooleanField(default=False)
    is_refunded = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders_order'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['customer']),
            models.Index(fields=['restaurant']),
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'#{self.order_number}'

    def save(self, *args, **kwargs):
        if not self.order_number:
            from uuid import uuid4
            self.order_number = f'HD{timezone.now().strftime("%Y%m%d%H%M%S")}{uuid4().hex[:6].upper()}'
        super().save(*args, **kwargs)

    @property
    def status_label(self):
        return dict(OrderStatus.choices).get(self.status, self.status)

    @property
    def can_cancel(self):
        return self.status in (OrderStatus.PENDING, OrderStatus.CONFIRMED)


class OrderItem(BaseModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey('menu.Food', on_delete=models.SET_NULL, null=True, blank=True)
    meal = models.ForeignKey('menu.Meal', on_delete=models.SET_NULL, null=True, blank=True)
    combo = models.ForeignKey('menu.Combo', on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    size = models.CharField(max_length=100, blank=True)
    addons = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)
    preparation_steps = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = 'orders_order_item'

    def __str__(self):
        return f'{self.name} x{self.quantity}'


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=30, choices=OrderStatus.choices)
    notes = models.TextField(blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_customer_notified = models.BooleanField(default=False)
    is_restaurant_notified = models.BooleanField(default=False)
    is_rider_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'orders_status_history'
        ordering = ['-created_at']


class OrderRating(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='rating')
    food_rating = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    delivery_rating = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    overall_rating = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    food_comment = models.TextField(blank=True)
    delivery_comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'orders_rating'


class CartItem(BaseModel):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='cart_items')
    food = models.ForeignKey('menu.Food', on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    size = models.ForeignKey('menu.Size', on_delete=models.SET_NULL, null=True, blank=True)
    addons = models.ManyToManyField('menu.Addon', blank=True)
    notes = models.TextField(blank=True)
    is_saved = models.BooleanField(default=False)

    class Meta:
        db_table = 'orders_cart_item'
        unique_together = ('customer', 'food', 'size')

    def __str__(self):
        return f'{self.food.name} x{self.quantity}'