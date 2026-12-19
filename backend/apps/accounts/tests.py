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

from .models import User, RiderProfile, AuditLog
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
            call_command(
                'create_production_admin',
                stdout=output,
            )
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


class RegistrationApprovalTestCase(TestCase):
    """Self-registered customers and riders only become usable after super admin approval."""

    def setUp(self):
        self.super_admin = make_user('approve-sa@test.com', 'SUPER_ADMIN')
        self.admin = make_user('approve-admin@test.com', 'ADMIN')
        self.password = secrets.token_urlsafe(24)

    def _register(self, role):
        return APIClient().post('/api/v1/accounts/register/', {
            'email': f'waiting-{role.lower()}@test.com',
            'full_name': 'Waiting Account',
            'password': self.password,
            'password_confirm': self.password,
            'role': role,
        }, format='json')

    def _login(self, email):
        return APIClient().post(
            '/api/v1/accounts/login/', {'email': email, 'password': self.password}, format='json'
        )

    def _admin_post(self, actor, action, user_id, data=None):
        return APIClient().post(
            reverse(f'admin-user-{action}', args=[user_id]), data, format='json', **bearer(actor)
        )

    def test_registration_starts_pending_and_cannot_use_the_app(self):
        for role, profile in (('CUSTOMER', 'customer_profile'), ('DELIVERY_RIDER', 'rider_profile')):
            with self.subTest(role=role):
                resp = self._register(role)
                self.assertEqual(resp.status_code, 201)
                self.assertEqual(resp.data['status'], 'PENDING')
                user = User.objects.get(email=resp.data['email'])
                self.assertTrue(hasattr(user, profile))

                login = self._login(user.email)
                self.assertEqual(login.status_code, 403)
                self.assertIn('waiting for approval', str(login.data))

                orders = APIClient().get('/api/v1/orders/', **bearer(user))
                self.assertEqual(orders.status_code, 401)

    def test_restaurant_owner_registration_is_not_affected(self):
        resp = self._register('RESTAURANT_OWNER')
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data['status'], 'ACTIVE')

    def test_super_admin_approval_unlocks_the_account(self):
        rider_id = self._register('DELIVERY_RIDER').data['id']

        resp = self._admin_post(self.super_admin, 'approve', rider_id)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['status'], 'ACTIVE')
        user = User.objects.get(pk=rider_id)
        self.assertTrue(user.rider_profile.is_verified)
        self.assertEqual(self._login(user.email).status_code, 200)

    def test_super_admin_rejection_keeps_the_account_locked(self):
        customer_id = self._register('CUSTOMER').data['id']

        resp = self._admin_post(self.super_admin, 'reject', customer_id, {'reason': 'Incomplete details'})

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['status'], 'REJECTED')
        login = self._login(User.objects.get(pk=customer_id).email)
        self.assertEqual(login.status_code, 403)
        self.assertIn('not approved', str(login.data))
        self.assertEqual(
            AuditLog.objects.get(action='REJECT', target_id=str(customer_id)).details['reason'],
            'Incomplete details',
        )

    def test_rejected_account_can_be_approved_later(self):
        customer_id = self._register('CUSTOMER').data['id']
        self._admin_post(self.super_admin, 'reject', customer_id)

        resp = self._admin_post(self.super_admin, 'approve', customer_id)

        self.assertEqual(resp.data['status'], 'ACTIVE')
        self.assertEqual(User.objects.get(pk=customer_id).is_active, True)

    def test_only_super_admin_can_approve_or_reject(self):
        customer_id = self._register('CUSTOMER').data['id']

        self.assertEqual(self._admin_post(self.admin, 'approve', customer_id).status_code, 403)
        self.assertEqual(self._admin_post(self.admin, 'reject', customer_id).status_code, 403)

        self.assertEqual(User.objects.get(pk=customer_id).status, 'PENDING')

    def test_activate_does_not_bypass_approval(self):
        customer_id = self._register('CUSTOMER').data['id']

        resp = self._admin_post(self.super_admin, 'activate', customer_id)

        self.assertEqual(resp.status_code, 400)
        self.assertEqual(User.objects.get(pk=customer_id).status, 'PENDING')


class SeedTestAccountsCommandTestCase(TestCase):
    def _counts(self):
        return User.objects.count(), Restaurant.objects.count()

    def test_seed_is_idempotent_and_resets_existing_passwords(self):
        chosen = secrets.token_urlsafe(24)
        taken = 'Another-Pass-' + secrets.token_urlsafe(12)
        existing = make_user('superadmin@sample.com', 'SUPER_ADMIN', password=taken)

        call_command('seed_test_accounts', password=chosen, stdout=StringIO())
        after_first_run = self._counts()
        admin = User.objects.get(pk=existing.pk)
        self.assertEqual(admin.role, 'SUPER_ADMIN')
        self.assertTrue(admin.check_password(chosen))
        self.assertFalse(admin.check_password(taken))

        output = StringIO()
        call_command('seed_test_accounts', stdout=output)

        self.assertEqual(self._counts(), after_first_run)
        # Without a given password, a new random one is made and printed so the tester can read it.
        printed = next(line for line in output.getvalue().splitlines() if 'Password for all accounts:' in line)
        generated = printed.split(': ', 1)[1].strip()
        admin = User.objects.get(pk=existing.pk)
        self.assertNotEqual(generated, chosen)
        self.assertTrue(admin.check_password(generated))
        self.assertFalse(admin.check_password(chosen))
        pending = User.objects.get(email='pendingcustomer@sample.com')
        self.assertEqual(pending.status, 'PENDING')
        rider = User.objects.get(email='rider@sample.com')
        self.assertEqual(rider.status, 'ACTIVE')
        self.assertTrue(rider.rider_profile.is_verified)
        restaurant = Restaurant.objects.get(slug='sample-halal-kitchen')
        self.assertEqual(restaurant.status, 'APPROVED')
        self.assertEqual(restaurant.owner.email, 'owner@sample.com')
        self.assertEqual(restaurant.foods.count(), 5)

    def test_seed_closes_test_orders_left_in_flight(self):
        from apps.delivery.models import Delivery
        from apps.orders.models import Order

        call_command('seed_test_accounts', stdout=StringIO())
        customer = User.objects.get(email='customer@sample.com')
        rider = User.objects.get(email='rider@sample.com')
        restaurant = Restaurant.objects.get(slug='sample-halal-kitchen')
        order = Order.objects.create(customer=customer, restaurant=restaurant, status='PENDING')
        delivery = Delivery.objects.create(order=order, rider=rider, status='ASSIGNED')
        other = make_user('someone-else@test.com', 'CUSTOMER')
        untouched = Order.objects.create(customer=other, restaurant=restaurant, status='PENDING')

        call_command('seed_test_accounts', stdout=StringIO())

        delivery.refresh_from_db()
        order.refresh_from_db()
        untouched.refresh_from_db()
        self.assertEqual(delivery.status, 'CANCELLED')
        self.assertIsNone(delivery.rider)
        self.assertEqual(order.status, 'CANCELLED')
        self.assertEqual(order.status_history.filter(status='CANCELLED').count(), 1)
        self.assertEqual(untouched.status, 'PENDING')
