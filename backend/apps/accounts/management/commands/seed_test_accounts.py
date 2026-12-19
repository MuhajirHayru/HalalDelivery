"""TEST ONLY: create or reset the accounts used for manual testing.

Idempotent: safe to run as many times as you like. Existing accounts with the
same email are reset (password, role, status) instead of being duplicated.

    python manage.py seed_test_accounts
    python manage.py seed_test_accounts --password '<a password you choose>'
    python manage.py seed_test_accounts --restaurant-lat 9.01 --restaurant-lng 38.76

No password is stored in the repository: the password comes from
SEED_TEST_PASSWORD (environment or backend/.env) or --password, and when
neither is given a new random one is made for this run and printed below.

The restaurant location can also be set with SEED_RESTAURANT_LAT / SEED_RESTAURANT_LNG
in backend/.env. Drivers are only offered deliveries within ~10 km of the
restaurant, so place it near where you test.
"""
import secrets
import string

from decouple import config
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from apps.accounts.models import (
    AdminProfile,
    CustomerProfile,
    RestaurantOwnerProfile,
    RiderProfile,
    User,
)
from apps.menu.models import Food, MenuCategory
from apps.restaurants.models import Restaurant

RESTAURANT_SLUG = 'sample-halal-kitchen'
DEFAULT_RESTAURANT_LOCATION = (9.024, 38.746)  # Bole, Addis Ababa

# (email, full name, role, status, phone, is_staff, is_superuser)
ACCOUNTS = (
    ('superadmin@sample.com', 'Super Admin', 'SUPER_ADMIN', 'ACTIVE', '+251911100001', True, True),
    ('owner@sample.com', 'Restaurant Owner', 'RESTAURANT_OWNER', 'ACTIVE', '+251911100003', False, False),
    ('customer@sample.com', 'Customer Approved', 'CUSTOMER', 'ACTIVE', '+251911100006', False, False),
    ('rider@sample.com', 'Driver Approved', 'DELIVERY_RIDER', 'ACTIVE', '+251911100005', False, False),
    ('pendingcustomer@sample.com', 'Customer Pending', 'CUSTOMER', 'PENDING', '+251911100008', False, False),
    ('pendingrider@sample.com', 'Driver Pending', 'DELIVERY_RIDER', 'PENDING', '+251911100009', False, False),
)

MENU = (
    ('Main Dishes', (
        ('Beef Tibs', 'Sizzling beef sautéed with onions, rosemary and Ethiopian spices.', 420.00),
        ('Doro Wat', 'Chicken stewed in rich berbere sauce with slow-cooked onions.', 380.00),
        ('Shiro', 'Creamy chickpea stew cooked with garlic and berbere.', 220.00),
    )),
    ('Drinks', (
        ('Fresh Tea', 'Ethiopian black tea brewed with cinnamon.', 45.00),
        ('Mango Juice', 'Freshly blended mango juice.', 90.00),
    )),
)


def _env_float(name):
    # Read from the environment or backend/.env, like the server's own keys.
    try:
        return float(config(name, default=''))
    except ValueError:
        return None


def _generated_password():
    """A new random password, so that no password is written in the repository."""
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(20)) + '!a1'


class Command(BaseCommand):
    help = 'TEST ONLY: create or reset the test accounts (super admin, restaurant owner, customer, driver + pending ones).'

    def add_arguments(self, parser):
        parser.add_argument('--password', default=config('SEED_TEST_PASSWORD', default=''),
                            help='Password for every account (default: SEED_TEST_PASSWORD, else a new random one).')
        parser.add_argument('--restaurant-lat', type=float, default=_env_float('SEED_RESTAURANT_LAT'),
                            help='Latitude of the sample restaurant.')
        parser.add_argument('--restaurant-lng', type=float, default=_env_float('SEED_RESTAURANT_LNG'),
                            help='Longitude of the sample restaurant.')

    @transaction.atomic
    def handle(self, *args, **options):
        password = options['password'] or _generated_password()
        if len(password) < 8:
            self.stderr.write('The password must be at least 8 characters.')
            return

        self.stdout.write('== TEST ONLY: seeding test accounts ==')
        users = {}
        for email, full_name, role, status, phone, is_staff, is_superuser in ACCOUNTS:
            users[email] = self._upsert_user(email, full_name, role, status, phone, password, is_staff, is_superuser)

        AdminProfile.objects.get_or_create(user=users['superadmin@sample.com'])
        owner = users['owner@sample.com']
        RestaurantOwnerProfile.objects.get_or_create(
            user=owner,
            defaults={'business_name': 'Sample Halal Kitchen', 'tax_number': 'TAX-001', 'license_number': 'LIC-001'},
        )

        customer_profile, _ = CustomerProfile.objects.get_or_create(user=users['customer@sample.com'])
        customer_profile.default_address = customer_profile.default_address or {
            'label': 'Home',
            'address': 'Bole Road, Addis Ababa',
            'city': 'Addis Ababa',
            'latitude': DEFAULT_RESTAURANT_LOCATION[0],
            'longitude': DEFAULT_RESTAURANT_LOCATION[1],
        }
        customer_profile.save()

        rider, _ = RiderProfile.objects.get_or_create(user=users['rider@sample.com'])
        # A verified rider is offered deliveries as soon as the driver app goes online.
        rider.is_verified = True
        rider.is_available = True
        rider.status = 'offline'
        rider.vehicle_type = rider.vehicle_type or 'Motorcycle'
        rider.license_number = rider.license_number or 'LIC-RIDER-001'
        rider.save()

        pending_rider, _ = RiderProfile.objects.get_or_create(user=users['pendingrider@sample.com'])
        pending_rider.is_verified = False
        pending_rider.is_available = False
        pending_rider.status = 'offline'
        pending_rider.save()

        restaurant = self._seed_restaurant(owner, options)
        self._seed_menu(restaurant)
        self._close_stale_test_work(users['customer@sample.com'], users['rider@sample.com'])

        self._print_table(password, restaurant)

    def _close_stale_test_work(self, customer, rider):
        """Cancel orders and deliveries of the test accounts that earlier tests left in flight.

        They would otherwise keep being offered to the test driver, show up on
        the phones and block the driver from going offline. Nothing is deleted.
        """
        from django.db.models import Q
        from django.utils import timezone

        from apps.delivery.models import Delivery, DeliveryStatus
        from apps.orders.models import Order, OrderStatus, OrderStatusHistory

        finished_orders = (OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REFUNDED)
        open_deliveries = (
            DeliveryStatus.PENDING, DeliveryStatus.ASSIGNED, DeliveryStatus.ACCEPTED,
            DeliveryStatus.PICKING_UP, DeliveryStatus.PICKED_UP, DeliveryStatus.ON_THE_WAY,
            DeliveryStatus.ARRIVED,
        )
        reason = 'Closed by seed_test_accounts (stale test order)'
        orders = list(Order.objects.filter(customer=customer).exclude(status__in=finished_orders))
        deliveries = list(Delivery.objects.filter(
            Q(rider=rider) | Q(order__customer=customer), status__in=open_deliveries,
        ))
        now = timezone.now()
        for order in orders:
            order.status = OrderStatus.CANCELLED
            order.is_cancelled = True
            order.cancelled_at = now
            order.cancellation_reason = reason
            order.save(update_fields=['status', 'is_cancelled', 'cancelled_at', 'cancellation_reason', 'updated_at'])
            OrderStatusHistory.objects.get_or_create(order=order, status=OrderStatus.CANCELLED, notes=reason)
        for delivery in deliveries:
            delivery.status = DeliveryStatus.CANCELLED
            delivery.rider = None
            delivery.save(update_fields=['status', 'rider', 'updated_at'])
        if orders or deliveries:
            self.stdout.write(
                f'  closed {len(orders)} stale test order(s) and {len(deliveries)} stale test deliverie(s) '
                'left in flight by earlier tests'
            )

    def _upsert_user(self, email, full_name, role, status, phone, password, is_staff, is_superuser):
        """Create the account, or reset the existing one with this email (never duplicate)."""
        user = User.objects.filter(email__iexact=email).first()
        created = user is None
        if created:
            user = User(email=email.lower())
        elif not user.phone and not User.objects.exclude(pk=user.pk).filter(phone=phone).exists():
            user.phone = phone
        user.full_name = full_name
        user.role = role
        user.status = status
        user.is_active = True
        approved = status == 'ACTIVE'
        user.is_verified = approved
        user.email_verified = approved
        user.phone_verified = approved
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.must_change_password = False
        user.is_deleted = False
        user.set_password(password)
        user.save()
        self.stdout.write(f'  {"created" if created else "reset  "} {role:<16} {email}')
        return user

    def _seed_restaurant(self, owner, options):
        latitude = options['restaurant_lat']
        longitude = options['restaurant_lng']
        restaurant, created = Restaurant.objects.get_or_create(
            slug=RESTAURANT_SLUG,
            defaults={
                'owner': owner,
                'name': 'Sample Halal Kitchen',
                'description': 'Halal restaurant seeded for testing the ordering and delivery flow.',
                'cuisine_types': ['Ethiopian'],
                'phone': '+251911100003',
                'street': 'Bole Road, Addis Ababa',
                'city': 'Addis Ababa',
                'zone': 'Bole',
                'latitude': DEFAULT_RESTAURANT_LOCATION[0] if latitude is None else latitude,
                'longitude': DEFAULT_RESTAURANT_LOCATION[1] if longitude is None else longitude,
            },
        )
        restaurant.owner = owner
        restaurant.brand_name = restaurant.brand_name or restaurant.name
        restaurant.status = 'APPROVED'
        restaurant.is_verified = True
        restaurant.halal_certified = True
        restaurant.is_open_now = True
        restaurant.accepts_orders = True
        restaurant.delivery_radius_km = 15.0
        restaurant.delivery_fee = 50.00
        restaurant.minimum_order = 100.00
        restaurant.estimated_prep_time = 25
        restaurant.is_deleted = False
        if latitude is not None and longitude is not None:
            restaurant.latitude = latitude
            restaurant.longitude = longitude
        restaurant.save()
        self.stdout.write(
            f'  {"created" if created else "updated"} restaurant    {restaurant.name} at '
            f'{restaurant.latitude}, {restaurant.longitude}'
        )
        return restaurant

    def _seed_menu(self, restaurant):
        for sort_order, (category_name, items) in enumerate(MENU):
            category, _ = MenuCategory.objects.get_or_create(
                restaurant=restaurant,
                name=category_name,
                defaults={'description': '', 'sort_order': sort_order, 'is_active': True},
            )
            for name, description, price in items:
                Food.objects.get_or_create(
                    restaurant=restaurant,
                    slug=slugify(name),
                    defaults={
                        'category': category,
                        'name': name,
                        'short_description': description,
                        'status': 'AVAILABLE',
                        'is_halal': True,
                        'prep_time_minutes': 20,
                        'stock': 50,
                        'base_price': price,
                    },
                )

    def _print_table(self, password, restaurant):
        self.stdout.write('')
        self.stdout.write('TEST ONLY CREDENTIALS - change or delete these accounts before any real launch.')
        self.stdout.write('')
        rows = [('#', 'Role', 'Email (login)', 'Status', 'Can sign in')] + [
            (str(index), role.replace('_', ' ').title(), email, status, 'yes' if status == 'ACTIVE' else 'NO')
            for index, (email, _name, role, status, _phone, _staff, _super) in enumerate(ACCOUNTS, start=1)
        ]
        widths = [max(len(row[column]) for row in rows) for column in range(5)]
        for index, row in enumerate(rows):
            self.stdout.write('  '.join(cell.ljust(widths[column]) for column, cell in enumerate(row)))
            if index == 0:
                self.stdout.write('  '.join('-' * width for width in widths))
        self.stdout.write('')
        self.stdout.write(f'Password for all accounts: {password}')
        self.stdout.write('Approve or reject the pending accounts in the web panel: Super admin -> Users tab.')
        self.stdout.write(f'Restaurant: {restaurant.name} (id={restaurant.id}) at {restaurant.latitude}, {restaurant.longitude}')
        self.stdout.write('Drivers within about 10 km of the restaurant are offered its deliveries.')
