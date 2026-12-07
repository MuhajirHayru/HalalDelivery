"""
Tests for server-side order price integrity.

Client-supplied unit_price / total_price must be ignored and recomputed
server-side from the menu catalog (effective price, size, addons).
"""
from decimal import Decimal
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from ..accounts.models import User, RiderProfile
from ..restaurants.models import Restaurant
from ..menu.models import MenuCategory, Food, Size, Addon
from ..delivery.models import Delivery, DeliveryStatus
from .models import Order, OrderStatus


def bearer(user):
    return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user).access_token}'}


class OrderPriceIntegrityTestCase(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(email='cust@test.com', role='CUSTOMER', password='testpass123')
        self.owner = User.objects.create_user(email='owner@test.com', role='RESTAURANT_OWNER', password='testpass123')
        self.restaurant = Restaurant.objects.create(
            owner=self.owner,
            name='Price Test Kitchen',
            slug='price-test-kitchen',
            phone='+251933333333',
            street='Bole',
            city='Addis Ababa',
            status='APPROVED',
        )
        self.other_restaurant = Restaurant.objects.create(
            owner=self.owner,
            name='Other Kitchen',
            slug='price-test-other',
            phone='+251944444444',
            street='Meskel',
            city='Addis Ababa',
            status='APPROVED',
        )
        self.category = MenuCategory.objects.create(restaurant=self.restaurant, name='Mains')
        self.food = Food.objects.create(
            restaurant=self.restaurant,
            category=self.category,
            name='Beef Sandwich',
            slug='beef-sandwich',
            base_price=Decimal('100.00'),
            max_order_quantity=5,
            status='AVAILABLE',
        )
        self.client = APIClient()

    def _create_order(self, items, **extra):
        payload = {
            'restaurant': self.restaurant.id,
            'order_type': 'DELIVERY',
            'delivery_location': {'latitude': 8.98, 'longitude': 38.75},
            'items': items,
        }
        payload.update(extra)
        return self.client.post('/api/v1/orders/', payload, format='json', **bearer(self.customer))

    def test_client_prices_are_ignored(self):
        resp = self._create_order([
            {
                'food': self.food.id,
                'quantity': 2,
                'unit_price': 1.00,   # attacker-supplied
                'total_price': 2.00,  # attacker-supplied
            }
        ])
        self.assertEqual(resp.status_code, 201, resp.data)
        order = Order.objects.get(id=resp.data['id'])
        item = order.items.first()
        self.assertEqual(item.unit_price, Decimal('100.00'))
        self.assertEqual(item.total_price, Decimal('200.00'))
        self.assertEqual(order.subtotal, Decimal('200.00'))

    def test_client_price_alone_is_ignored(self):
        resp = self._create_order([
            {'food': self.food.id, 'quantity': 1, 'unit_price': 0.01}
        ])
        self.assertEqual(resp.status_code, 201, resp.data)
        order = Order.objects.get(id=resp.data['id'])
        self.assertEqual(order.subtotal, Decimal('100.00'))

    def test_size_and_addons_add_to_price(self):
        size = Size.objects.create(food=self.food, name='Large', price_adjustment=Decimal('20.00'), is_active=True)
        addon = Addon.objects.create(
            restaurant=self.restaurant, name='Extra Cheese', price=Decimal('15.00'), is_active=True,
        )
        resp = self._create_order([
            {'food': self.food.id, 'quantity': 1, 'size': 'large', 'addons': [addon.id], 'unit_price': 1.00}
        ])
        self.assertEqual(resp.status_code, 201, resp.data)
        order = Order.objects.get(id=resp.data['id'])
        self.assertEqual(order.subtotal, Decimal('135.00'))
        item = order.items.first()
        self.assertEqual(item.unit_price, Decimal('135.00'))
        self.assertIn('Extra Cheese', item.addons)
        self.assertEqual(item.size, 'large')

    def test_food_from_other_restaurant_rejected(self):
        other_category = MenuCategory.objects.create(restaurant=self.other_restaurant, name='Mains')
        other_food = Food.objects.create(
            restaurant=self.other_restaurant,
            category=other_category,
            name='Foreign Food',
            slug='foreign-food',
            base_price=Decimal('50.00'),
        )
        resp = self._create_order([{'food': other_food.id, 'quantity': 1}])
        self.assertEqual(resp.status_code, 400)

    def test_quantity_above_max_rejected(self):
        resp = self._create_order([{'food': self.food.id, 'quantity': 6}])
        self.assertEqual(resp.status_code, 400)

    def test_zero_quantity_rejected(self):
        resp = self._create_order([{'food': self.food.id, 'quantity': 0}])
        self.assertEqual(resp.status_code, 400)

    def test_discontinued_food_rejected(self):
        self.food.status = 'DISCONTINUED'
        self.food.save()
        resp = self._create_order([{'food': self.food.id, 'quantity': 1}])
        self.assertEqual(resp.status_code, 400)

    def test_out_of_stock_food_rejected(self):
        self.food.status = 'OUT_OF_STOCK'
        self.food.save()
        resp = self._create_order([{'food': self.food.id, 'quantity': 1}])
        self.assertEqual(resp.status_code, 400)

    def test_discount_price_used_when_active(self):
        from django.utils import timezone
        from datetime import timedelta
        self.food.discount_price = Decimal('80.00')
        self.food.discount_start = timezone.now() - timedelta(hours=1)
        self.food.discount_end = timezone.now() + timedelta(hours=1)
        self.food.save()
        resp = self._create_order([{'food': self.food.id, 'quantity': 1, 'unit_price': 5.00}])
        self.assertEqual(resp.status_code, 201, resp.data)
        order = Order.objects.get(id=resp.data['id'])
        self.assertEqual(order.subtotal, Decimal('80.00'))

    def test_totals_are_quantized(self):
        resp = self._create_order([
            {'food': self.food.id, 'quantity': 3}
        ])
        self.assertEqual(resp.status_code, 201, resp.data)
        order = Order.objects.get(id=resp.data['id'])
        self.assertEqual(order.total, (order.subtotal + order.delivery_fee + order.tax_amount))
        self.assertEqual(str(order.subtotal), '300.00')

    def test_unauthenticated_order_rejected(self):
        resp = self.client.post(
            '/api/v1/orders/',
            {'restaurant': self.restaurant.id, 'items': [{'food': self.food.id, 'quantity': 1}]},
            format='json',
        )
        self.assertEqual(resp.status_code, 401)

    @patch('apps.orders.views.maps.directions')
    def test_customer_tracking_returns_rider_route_and_dropoff(self, directions):
        rider = User.objects.create_user(email='rider@test.com', role='DELIVERY_RIDER', password='testpass123')
        profile = RiderProfile.objects.create(
            user=rider,
            status='on_delivery',
            current_location={'latitude': 9.01, 'longitude': 38.74},
            last_location_updated_at=timezone.now(),
        )
        order = Order.objects.create(
            customer=self.customer,
            restaurant=self.restaurant,
            order_type='DELIVERY',
            status=OrderStatus.ON_THE_WAY,
            delivery_location={'latitude': 8.98, 'longitude': 38.75},
        )
        Delivery.objects.create(
            order=order,
            rider=profile.user,
            status=DeliveryStatus.ON_THE_WAY,
            dropoff_location={'latitude': 8.98, 'longitude': 38.75},
        )
        directions.return_value = {'coordinates': [[9.01, 38.74], [8.98, 38.75]]}

        response = self.client.get(f'/api/v1/orders/{order.id}/tracking/', **bearer(self.customer))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['rider_latitude'], 9.01)
        self.assertEqual(response.data['delivery_status'], DeliveryStatus.ON_THE_WAY)
        self.assertFalse(response.data['rider_location_is_stale'])
        self.assertIsNotNone(response.data['rider_location_updated_at'])
        self.assertEqual(response.data['dropoff_latitude'], 8.98)
        self.assertEqual(response.data['route'], [[9.01, 38.74], [8.98, 38.75]])
        directions.assert_called_once_with('9.01,38.74', '8.98,38.75')

    @patch('apps.orders.views.maps.directions')
    def test_customer_tracking_marks_old_location_stale_and_skips_route(self, directions):
        rider = User.objects.create_user(email='stale-rider@test.com', role='DELIVERY_RIDER', password='testpass123')
        profile = RiderProfile.objects.create(
            user=rider,
            status='on_delivery',
            current_location={'latitude': 9.01, 'longitude': 38.74},
            last_location_updated_at=timezone.now() - timezone.timedelta(minutes=2),
        )
        order = Order.objects.create(
            customer=self.customer,
            restaurant=self.restaurant,
            order_type='DELIVERY',
            status=OrderStatus.ON_THE_WAY,
            delivery_location={'latitude': 8.98, 'longitude': 38.75},
        )
        Delivery.objects.create(
            order=order,
            rider=profile.user,
            status=DeliveryStatus.ON_THE_WAY,
            dropoff_location={'latitude': 8.98, 'longitude': 38.75},
        )

        response = self.client.get(f'/api/v1/orders/{order.id}/tracking/', **bearer(self.customer))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['rider_location_is_stale'])
        self.assertEqual(response.data['route'], [])
        directions.assert_not_called()
