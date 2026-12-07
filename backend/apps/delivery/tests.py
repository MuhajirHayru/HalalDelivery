"""
Tests for the rider delivery API: role gating, assignment flow, and the
delivery status lifecycle.
"""
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from ..accounts.models import User, RiderProfile
from ..restaurants.models import Restaurant
from ..orders.models import Order, OrderStatus
from .models import Delivery, DeliveryStatus


def bearer(user):
    return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user).access_token}'}


class RiderApiTestCase(TestCase):
    def setUp(self):
        self.rider = User.objects.create_user(email='rider@test.com', role='DELIVERY_RIDER', password='testpass123')
        self.profile = RiderProfile.objects.create(user=self.rider, is_verified=True)
        self.owner = User.objects.create_user(email='owner@test.com', role='RESTAURANT_OWNER', password='testpass123')
        self.customer = User.objects.create_user(email='cust@test.com', role='CUSTOMER', password='testpass123')
        self.restaurant = Restaurant.objects.create(
            owner=self.owner,
            name='Rider Test Kitchen',
            slug='rider-test-kitchen',
            phone='+251955555555',
            street='Bole',
            city='Addis Ababa',
            status='APPROVED',
        )
        self.order = Order.objects.create(
            customer=self.customer,
            restaurant=self.restaurant,
            order_type='DELIVERY',
            total=Decimal('50.00'),
            delivery_location={'latitude': 8.98, 'longitude': 38.75},
        )
        self.delivery = Delivery.objects.create(order=self.order, rider=self.rider, status=DeliveryStatus.ASSIGNED)
        self.client = APIClient()

    # -- Role gating ---------------------------------------------------------

    def test_only_rider_can_use_rider_endpoints(self):
        for url in ('/api/v1/riders/me/', '/api/v1/riders/stats/', '/api/v1/riders/delivery-requests/'):
            customer_resp = self.client.get(url, **bearer(self.customer))
            self.assertEqual(customer_resp.status_code, 403, url)
        resp = self.client.get('/api/v1/riders/me/', **bearer(self.rider))
        self.assertEqual(resp.status_code, 200)

    def test_unauthenticated_rider_endpoint_rejected(self):
        resp = self.client.get('/api/v1/riders/me/')
        self.assertEqual(resp.status_code, 401)

    # -- Request list --------------------------------------------------------

    def test_delivery_requests_return_assigned_deliveries(self):
        resp = self.client.get('/api/v1/riders/delivery-requests/', **bearer(self.rider))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['count'], 1)
        self.assertEqual(resp.data['results'][0]['orderId'], self.order.id)

    def test_delivery_payload_contains_full_endpoints_and_delivery_notes(self):
        self.restaurant.latitude = 9.01
        self.restaurant.longitude = 38.75
        self.restaurant.save()
        self.order.delivery_location = {'latitude': 9.02, 'longitude': 38.76}
        self.order.delivery_notes = 'Call when outside'
        self.order.save()
        self.delivery.dropoff_location = {'latitude': 999, 'longitude': 38.76}
        self.delivery.dropoff_instructions = 'Use the side entrance'
        self.delivery.save()

        resp = self.client.get('/api/v1/riders/delivery-requests/', **bearer(self.rider))

        payload = resp.data['results'][0]
        self.assertEqual(payload['restaurant']['address'], 'Bole, Addis Ababa')
        self.assertEqual(payload['restaurant']['latitude'], 9.01)
        self.assertEqual(payload['customer']['latitude'], 9.02)
        self.assertEqual(payload['dropoff_location']['longitude'], 38.76)
        self.assertEqual(payload['delivery_notes'], 'Call when outside')
        self.assertEqual(payload['dropoff_instructions'], 'Use the side entrance')

    def _make_other_delivery(self):
        other_rider = User.objects.create_user(email='rider2@test.com', role='DELIVERY_RIDER', password='testpass123')
        RiderProfile.objects.create(user=other_rider, is_verified=True)
        other_order = Order.objects.create(
            customer=self.customer,
            restaurant=self.restaurant,
            order_type='DELIVERY',
            total=Decimal('30.00'),
        )
        return Delivery.objects.create(order=other_order, rider=other_rider, status=DeliveryStatus.ASSIGNED)

    def test_delivery_requests_do_not_leak_other_riders(self):
        self._make_other_delivery()
        resp = self.client.get('/api/v1/riders/delivery-requests/', **bearer(self.rider))
        self.assertEqual(resp.data['count'], 1)
        self.assertEqual(resp.data['results'][0]['id'], self.delivery.id)

    def test_rider_cannot_accept_other_riders_delivery(self):
        other_delivery = self._make_other_delivery()
        resp = self.client.post(
            '/api/v1/riders/deliveries/{}/accept/'.format(other_delivery.id),
            **bearer(self.rider),
        )
        self.assertEqual(resp.status_code, 404)

    # -- Accept flow ---------------------------------------------------------

    def test_accept_advances_status_and_records_history(self):
        resp = self.client.post('/api/v1/riders/deliveries/{}/accept/'.format(self.delivery.id), **bearer(self.rider))
        self.assertEqual(resp.status_code, 200)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, DeliveryStatus.ACCEPTED)
        self.assertIsNotNone(self.delivery.accepted_at)

    def test_accept_only_from_assigned(self):
        self.delivery.status = DeliveryStatus.ACCEPTED
        self.delivery.save()
        resp = self.client.post('/api/v1/riders/deliveries/{}/accept/'.format(self.delivery.id), **bearer(self.rider))
        self.assertEqual(resp.status_code, 400)

    def test_reject_returns_to_pending_and_frees_rider(self):
        resp = self.client.post('/api/v1/riders/deliveries/{}/reject/'.format(self.delivery.id), **bearer(self.rider))
        self.assertEqual(resp.status_code, 200)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, DeliveryStatus.PENDING)
        self.assertIsNone(self.delivery.rider_id)

    def test_rider_auto_assignment_happy_path(self):
        from .services import assign_rider_to_delivery
        self.restaurant.latitude = 9.0
        self.restaurant.longitude = 38.0
        self.restaurant.save()
        self.profile.status = 'online'
        self.profile.is_available = True
        self.profile.current_location = {'latitude': 9.01, 'longitude': 38.01}
        self.profile.save()
        self.delivery.status = DeliveryStatus.PENDING
        self.delivery.rider = None
        self.delivery.save()

        assigned = assign_rider_to_delivery(self.delivery)
        self.assertEqual(assigned.user.id, self.rider.id)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, DeliveryStatus.ASSIGNED)
        self.assertEqual(self.delivery.rider_id, self.rider.id)

    # -- Status lifecycle ----------------------------------------------------

    def test_full_delivery_lifecycle_updates_order_and_earnings(self):
        for url, body, expected_delivery, expected_order in (
            ('accept', {}, DeliveryStatus.ACCEPTED, OrderStatus.ASSIGNED),
            ('status', {'status': 'PICKING_UP'}, DeliveryStatus.PICKING_UP, OrderStatus.ASSIGNED),
            ('status', {'status': 'PICKED_UP'}, DeliveryStatus.PICKED_UP, OrderStatus.PICKED_UP),
            ('status', {'status': 'ON_THE_WAY'}, DeliveryStatus.ON_THE_WAY, OrderStatus.ON_THE_WAY),
            ('status', {'status': 'ARRIVED'}, DeliveryStatus.ARRIVED, OrderStatus.ON_THE_WAY),
            ('status', {'status': 'DELIVERED'}, DeliveryStatus.DELIVERED, OrderStatus.DELIVERED),
        ):
            url_path = '/api/v1/riders/deliveries/{}/{}/'.format(self.delivery.id, url)
            if url == 'accept':
                resp = self.client.post(url_path, **bearer(self.rider))
            else:
                resp = self.client.post(url_path, data=body, format='json', **bearer(self.rider))
            self.assertEqual(resp.status_code, 200, f'{url_path}: {resp.data}')
            self.delivery.refresh_from_db()
            self.order.refresh_from_db()
            self.assertEqual(self.delivery.status, expected_delivery)
            self.assertEqual(self.order.status, expected_order)

        self.assertEqual(self.delivery.payment_status, 'PAID')
        self.assertIsNotNone(self.delivery.delivered_at)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.total_deliveries, 1)

    def test_invalid_transition_rejected(self):
        self.delivery.status = DeliveryStatus.ACCEPTED
        self.delivery.save()
        resp = self.client.post(
            '/api/v1/riders/deliveries/{}/status/'.format(self.delivery.id),
            data={'status': 'DELIVERED'},
            format='json',
            **bearer(self.rider),
        )
        self.assertEqual(resp.status_code, 400)

    # -- Proof & location ----------------------------------------------------

    def test_proof_marks_delivered_with_notes_only(self):
        self.delivery.status = DeliveryStatus.ARRIVED
        self.delivery.save()
        resp = self.client.post(
            '/api/v1/riders/deliveries/{}/proof/'.format(self.delivery.id),
            data={'notes': 'Handed to customer'},
            **bearer(self.rider),
        )
        self.assertEqual(resp.status_code, 201)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, DeliveryStatus.DELIVERED)

    def test_proof_requires_some_evidence(self):
        resp = self.client.post(
            '/api/v1/riders/deliveries/{}/proof/'.format(self.delivery.id),
            data={},
            **bearer(self.rider),
        )
        self.assertEqual(resp.status_code, 400)

    def test_location_update_records_tracking_point(self):
        self.delivery.status = DeliveryStatus.ACCEPTED
        self.delivery.save()
        resp = self.client.post(
            '/api/v1/riders/location/',
            data={'latitude': 9.01, 'longitude': 38.74},
            format='json',
            **bearer(self.rider),
        )
        self.assertEqual(resp.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.current_location['latitude'], 9.01)
        self.assertIsNotNone(self.profile.last_location_updated_at)
        self.assertEqual(resp.data['last_location_updated_at'], self.profile.last_location_updated_at)
        self.assertEqual(self.delivery.tracking_points.count(), 1)

    def test_location_update_rejects_out_of_range_coordinates(self):
        response = self.client.post(
            '/api/v1/riders/location/',
            data={'latitude': 91, 'longitude': 38},
            format='json',
            **bearer(self.rider),
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.delivery.tracking_points.count(), 0)

    def test_going_offline_clears_last_known_location(self):
        self.delivery.status = DeliveryStatus.DELIVERED
        self.delivery.save()
        self.profile.status = 'online'
        self.profile.current_location = {'latitude': 9.01, 'longitude': 38.74}
        self.profile.last_location_updated_at = timezone.now()
        self.profile.save()

        resp = self.client.patch(
            '/api/v1/riders/me/',
            data={'status': 'offline'},
            format='json',
            **bearer(self.rider),
        )

        self.assertEqual(resp.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.current_location, {})
        self.assertIsNone(self.profile.last_location_updated_at)
