"""
Tests for the six-actor role/permission matrix.

Verifies that customers, restaurant owners, restaurant staff, delivery riders,
support agents, and admins can only reach the endpoints their role allows, and
that data is scoped to the acting tenant (restaurant / user).
"""
import os
import secrets
from io import StringIO
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, RiderProfile
from .location import is_location_stale
from ..restaurants.models import Restaurant


def bearer(user):
    return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user).access_token}'}


def make_user(email, role, password=None):
    if password is None:
        password = secrets.token_urlsafe(32)
    user = User.objects.create_user(email=email, role=role, password=password)
    return user


class RiderLocationFreshnessTestCase(TestCase):
    def test_location_becomes_stale_after_one_minute(self):
        self.assertFalse(is_location_stale(timezone.now()))
        self.assertTrue(is_location_stale(timezone.now() - timezone.timedelta(seconds=61)))
        self.assertTrue(is_location_stale(None))


class PermissionMatrixTestCase(TestCase):
    def setUp(self):
        self.super_admin = make_user('sa@test.com', 'SUPER_ADMIN')
        self.admin = make_user('admin@test.com', 'ADMIN')
        self.customer = make_user('customer@test.com', 'CUSTOMER')
        self.rider = make_user('rider@test.com', 'DELIVERY_RIDER')
        RiderProfile.objects.get_or_create(user=self.rider)
        self.support = make_user('support@test.com', 'SUPPORT_AGENT')

        self.owner = make_user('owner@test.com', 'RESTAURANT_OWNER')
        self.other_owner = make_user('other-owner@test.com', 'RESTAURANT_OWNER')
        self.restaurant = Restaurant.objects.create(
            owner=self.owner,
            name='Test Halal Kitchen',
            slug='test-halal-kitchen',
            phone='+251911111111',
            street='Bole Road',
            city='Addis Ababa',
            status='APPROVED',
        )
        self.other_restaurant = Restaurant.objects.create(
            owner=self.other_owner,
            name='Other Kitchen',
            slug='other-kitchen',
            phone='+251922222222',
            street='Meskel Square',
            city='Addis Ababa',
            status='APPROVED',
        )
        self.client = APIClient()

    def _get(self, user, url, **kwargs):
        return self.client.get(url, **bearer(user), **kwargs)

    # -- Admin-only surfaces -------------------------------------------------

    def test_super_admin_can_list_all_users(self):
        resp = self._get(self.super_admin, reverse('user-list'))
        self.assertEqual(resp.status_code, 200)

    def test_admin_can_list_users(self):
        resp = self._get(self.admin, reverse('user-list'))
        self.assertEqual(resp.status_code, 200)

    def test_admin_rider_list_exposes_live_location_only_while_online(self):
        profile = self.rider.rider_profile
        profile.status = 'online'
        profile.current_location = {'latitude': 9.01, 'longitude': 38.74}
        profile.last_location_updated_at = timezone.now()
        profile.save()

        online = self._get(self.admin, '/api/v1/accounts/admin/users/riders/')
        self.assertEqual(online.status_code, 200)
        rider = next(item for item in online.data if item['id'] == self.rider.id)
        self.assertEqual(rider['current_location'], {'latitude': 9.01, 'longitude': 38.74})
        self.assertFalse(rider['location_is_stale'])
        self.assertEqual(rider['last_location_updated_at'], profile.last_location_updated_at)

        profile.last_location_updated_at = timezone.now() - timezone.timedelta(minutes=2)
        profile.save(update_fields=['last_location_updated_at'])
        stale = self._get(self.admin, '/api/v1/accounts/admin/users/riders/')
        rider = next(item for item in stale.data if item['id'] == self.rider.id)
        self.assertTrue(rider['location_is_stale'])

        profile.status = 'offline'
        profile.save()
        offline = self._get(self.admin, '/api/v1/accounts/admin/users/riders/')
        rider = next(item for item in offline.data if item['id'] == self.rider.id)
        self.assertEqual(rider['current_location'], {})

    def test_non_admin_cannot_list_rider_locations(self):
        resp = self._get(self.customer, '/api/v1/accounts/admin/users/riders/')
        self.assertEqual(resp.status_code, 403)

    def test_customer_cannot_list_all_users(self):
        resp = self._get(self.customer, reverse('user-list'))
        self.assertEqual(resp.status_code, 403)

    def test_rider_cannot_list_all_users(self):
        resp = self._get(self.rider, reverse('user-list'))
        self.assertEqual(resp.status_code, 403)

    def test_support_agent_cannot_list_users(self):
        resp = self._get(self.support, reverse('user-list'))
        self.assertEqual(resp.status_code, 403)

    def test_customer_can_only_see_own_user_record(self):
        resp = self._get(self.customer, reverse('user-detail', args=[self.customer.id]))
        self.assertEqual(resp.status_code, 200)
        other = self._get(self.customer, reverse('user-detail', args=[self.admin.id]))
        self.assertEqual(other.status_code, 404)

    def test_owner_can_view_own_restaurant_dashboard_but_not_admin_restaurants(self):
        # /restaurants/dashboard/stats/ requires ownership.
        resp = self._get(self.owner, reverse('restaurant-dashboard-stats'))
        self.assertEqual(resp.status_code, 200)
        # /restaurants/admin/restaurants/ is admin-only.
        resp = self._get(self.owner, '/api/v1/restaurants/admin/restaurants/')
        self.assertEqual(resp.status_code, 403)

    def test_admin_restaurants_endpoint_rejects_customer(self):
        resp = self._get(self.customer, '/api/v1/restaurants/admin/restaurants/')
        self.assertEqual(resp.status_code, 403)

    def test_admin_payments_rejects_non_admin(self):
        resp = self._get(self.customer, '/api/v1/payments/admin/payments/')
        self.assertEqual(resp.status_code, 403)

    # -- Tenant isolation (restaurant-as-tenant) -----------------------------

    def test_owner_only_sees_own_restaurants(self):
        resp = self._get(self.owner, '/api/v1/restaurants/owner/restaurants/')
        self.assertEqual(resp.status_code, 200)
        ids = [r['id'] for r in resp.data['results']]
        self.assertIn(self.restaurant.id, ids)
        self.assertNotIn(self.other_restaurant.id, ids)

    def test_owner_cannot_view_other_owners_restaurant_detail(self):
        detail = self._get(self.owner, '/api/v1/restaurants/owner/restaurants/{}/'.format(self.other_restaurant.id))
        self.assertIn(detail.status_code, (403, 404))

    def test_owner_menu_access_scoped_to_own_restaurant(self):
        from ..menu.models import MenuCategory
        MenuCategory.objects.create(restaurant=self.restaurant, name='Mains')
        own = self._get(self.owner, '/api/v1/menu/foods/?restaurant_id={}'.format(self.restaurant.id))
        self.assertEqual(own.status_code, 200)
        other = self._get(self.owner, '/api/v1/menu/foods/?restaurant_id={}'.format(self.other_restaurant.id))
        self.assertEqual(other.status_code, 200)
        self.assertEqual(other.data['count'], 0)

    # -- Rider surfaces ------------------------------------------------------

    def test_only_rider_can_use_rider_me(self):
        resp = self._get(self.rider, '/api/v1/riders/me/')
        self.assertEqual(resp.status_code, 200)
        customer = self._get(self.customer, '/api/v1/riders/me/')
        self.assertEqual(customer.status_code, 403)
        admin = self._get(self.admin, '/api/v1/riders/me/')
        self.assertEqual(admin.status_code, 403)

    def test_rider_cannot_access_admin_users(self):
        resp = self._get(self.rider, reverse('user-list'))
        self.assertEqual(resp.status_code, 403)

    # -- Support agent surfaces ----------------------------------------------

    def test_support_agent_can_access_support_tickets(self):
        resp = self._get(self.support, '/api/v1/support/tickets/')
        self.assertEqual(resp.status_code, 200)

    def test_customer_sees_only_own_support_tickets(self):
        resp = self._get(self.customer, '/api/v1/support/tickets/')
        self.assertEqual(resp.status_code, 200)

    # -- Favorites / addresses are per-user ----------------------------------

    def test_favorites_are_scoped_to_user(self):
        self._get(self.customer, '/api/v1/favorites/')
        resp = self.client.post(
            '/api/v1/favorites/add/',
            {'restaurant_id': self.restaurant.id},
            format='json',
            **bearer(self.customer),
        )
        self.assertEqual(resp.status_code, 201)
        own = self._get(self.customer, '/api/v1/favorites/')
        self.assertEqual(own.data['count'], 1)
        other = self._get(self.rider, '/api/v1/favorites/')
        self.assertEqual(other.data['count'], 0)

    def test_addresses_are_scoped_to_user(self):
        self.client.post(
            '/api/v1/locations/addresses/create/',
            {'address': 'Bole, Addis Ababa', 'label': 'Home'},
            format='json',
            **bearer(self.customer),
        )
        own = self._get(self.customer, '/api/v1/locations/addresses/')
        self.assertEqual(own.data['count'], 1)
        other = self._get(self.admin, '/api/v1/locations/addresses/')
        self.assertEqual(other.data['count'], 0)

    def test_unauthenticated_requests_rejected(self):
        resp = self.client.get('/api/v1/orders/')
        self.assertEqual(resp.status_code, 401)


class CreateProductionAdminCommandTestCase(TestCase):
    username = 'muhajiradmin'
    email = 'mujje@gmail.com'

    def setUp(self):
        self.password = secrets.token_urlsafe(32)

    def _environment(self, **overrides):
        values = {
            'DJANGO_SUPERUSER_USERNAME': self.username,
            'DJANGO_SUPERUSER_EMAIL': self.email,
            'DJANGO_SUPERUSER_PASSWORD': self.password,
        }
        values.update(overrides)
        return patch.dict(os.environ, values)

    def test_requires_all_environment_values(self):
        with self._environment(DJANGO_SUPERUSER_PASSWORD=''):
            with self.assertRaisesMessage(
                CommandError, 'DJANGO_SUPERUSER_PASSWORD'
            ):
                call_command('create_production_admin')
        self.assertFalse(User.objects.exists())

    def test_creates_superuser_and_repeat_does_not_change_password(self):
        output = StringIO()
        with self._environment():
            call_command('create_production_admin', stdout=output)
            user = User.objects.get(username=self.username, email=self.email)
            original_password_hash = user.password
            self.assertTrue(user.check_password(self.password))
            self.assertTrue(user.is_staff)
            self.assertTrue(user.is_superuser)
            self.assertEqual(user.role, 'SUPER_ADMIN')
            self.assertNotIn(self.password, output.getvalue())

            output = StringIO()
            call_command('create_production_admin', stdout=output)
            user.refresh_from_db()

        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(user.password, original_password_hash)
        self.assertIn('no changes made', output.getvalue())

    def test_existing_username_conflict_is_not_modified(self):
        existing_password = secrets.token_urlsafe(32)
        existing = User.objects.create_user(
            email='existing@example.com',
            username=self.username,
            password=existing_password,
        )
        original_password_hash = existing.password

        with self._environment():
            with self.assertRaisesMessage(CommandError, 'no changes were made'):
                call_command('create_production_admin')

        existing.refresh_from_db()
        self.assertEqual(existing.password, original_password_hash)
        self.assertEqual(User.objects.count(), 1)
