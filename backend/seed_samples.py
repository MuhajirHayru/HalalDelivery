"""Seed one sample account for every actor in the platform.

Idempotent: re-running resets passwords and ensures profiles/restaurants exist.

Usage:
    venv\\Scripts\\python.exe seed_samples.py
"""
import os
import secrets

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.base')
django.setup()

from django.utils.text import slugify

from apps.accounts.models import (
    User,
    CustomerProfile,
    RestaurantOwnerProfile,
    RiderProfile,
    AdminProfile,
)
from apps.restaurants.models import Restaurant, RestaurantStaff
from apps.menu.models import MenuCategory, Food, Addon

# From SEED_TEST_PASSWORD (environment), or a new random one that is printed at the end.
# No password is written in this file.
PASSWORD = os.environ.get('SEED_TEST_PASSWORD') or secrets.token_urlsafe(18)

SAMPLE_ACCOUNTS = [
    {
        'email': 'superadmin@sample.com',
        'phone': '+251911100001',
        'full_name': 'Sample Super Admin',
        'role': 'SUPER_ADMIN',
        'is_staff': True,
        'is_superuser': True,
    },
    {
        'email': 'admin@sample.com',
        'phone': '+251911100002',
        'full_name': 'Sample Admin',
        'role': 'ADMIN',
        'is_staff': True,
    },
    {
        'email': 'owner@sample.com',
        'phone': '+251911100003',
        'full_name': 'Sample Owner',
        'role': 'RESTAURANT_OWNER',
    },
    {
        'email': 'staff@sample.com',
        'phone': '+251911100004',
        'full_name': 'Sample Staff',
        'role': 'RESTAURANT_STAFF',
    },
    {
        'email': 'rider@sample.com',
        'phone': '+251911100005',
        'full_name': 'Sample Rider',
        'role': 'DELIVERY_RIDER',
    },
    {
        'email': 'customer@sample.com',
        'phone': '+251911100006',
        'full_name': 'Sample Customer',
        'role': 'CUSTOMER',
    },
    {
        'email': 'support@sample.com',
        'phone': '+251911100007',
        'full_name': 'Sample Support Agent',
        'role': 'SUPPORT_AGENT',
    },
]

ADDRESS_LAT = 9.024
ADDRESS_LNG = 38.746

MENU_ITEMS = [
    ('Main Dishes', [
        ('Beef Tibs', 'Sizzling beef sautéed with onions, rosemary and Ethiopian spices.', 420.00),
        ('Doro Wat', 'Chicken stewed in rich berbere sauce with slow-cooked onions.', 380.00),
        ('Shiro', 'Creamy chickpea stew cooked with garlic and berbere.', 220.00),
    ]),
    ('Drinks', [
        ('Fresh Tea', 'Ethiopian black tea brewed with cinnamon.', 45.00),
        ('Mango Juice', 'Freshly blended mango juice.', 90.00),
    ]),
]


def upsert_user(spec):
    user, created = User.objects.get_or_create(
        email=spec['email'],
        defaults={
            'phone': spec['phone'],
            'full_name': spec['full_name'],
            'role': spec['role'],
            'is_verified': True,
            'email_verified': True,
            'phone_verified': True,
            'status': 'ACTIVE',
            'is_active': True,
        },
    )
    if created:
        print(f'  created {spec["role"]}: {spec["email"]}')
    else:
        # Keep existing identity, just make it fully usable.
        user.role = spec['role']
        user.full_name = spec['full_name']
        user.phone = spec['phone']
        user.is_verified = True
        user.email_verified = True
        user.phone_verified = True
        user.status = 'ACTIVE'
        user.is_active = True
        print(f'  updated {spec["role"]}: {spec["email"]}')

    user.is_staff = spec.get('is_staff', False)
    user.is_superuser = spec.get('is_superuser', False)
    user.set_password(PASSWORD)
    user.save()
    return user


def main():
    print('== Seeding sample accounts ==')
    users = {spec['role']: upsert_user(spec) for spec in SAMPLE_ACCOUNTS}

    AdminProfile.objects.get_or_create(user=users['SUPER_ADMIN'])
    AdminProfile.objects.get_or_create(user=users['ADMIN'])
    AdminProfile.objects.get_or_create(user=users['SUPPORT_AGENT'], defaults={'department': 'Support'})

    RestaurantOwnerProfile.objects.get_or_create(
        user=users['RESTAURANT_OWNER'],
        defaults={'business_name': 'Sample Halal Kitchen', 'tax_number': 'TAX-001', 'license_number': 'LIC-001'},
    )

    customer_profile, _ = CustomerProfile.objects.get_or_create(user=users['CUSTOMER'])
    if not customer_profile.default_address:
        customer_profile.default_address = {
            'label': 'Home',
            'address': 'Bole Road, Addis Ababa',
            'city': 'Addis Ababa',
            'latitude': ADDRESS_LAT,
            'longitude': ADDRESS_LNG,
        }
        customer_profile.save()

    rider_profile, _ = RiderProfile.objects.get_or_create(user=users['DELIVERY_RIDER'])
    rider_profile.is_verified = True
    rider_profile.is_available = True
    rider_profile.vehicle_type = 'Motorcycle'
    rider_profile.license_number = 'LIC-RIDER-001'
    rider_profile.current_location = {'latitude': ADDRESS_LAT, 'longitude': ADDRESS_LNG}
    rider_profile.save()

    print('== Sample restaurant ==')
    owner = users['RESTAURANT_OWNER']
    restaurant, _ = Restaurant.objects.get_or_create(
        slug='sample-halal-kitchen',
        defaults={
            'owner': owner,
            'name': 'Sample Halal Kitchen',
            'brand_name': 'Sample Halal Kitchen',
            'description': 'Sample halal restaurant seeded for testing the full ordering flow.',
            'restaurant_type': 'FAST_FOOD',
            'phone': '+251911100003',
            'email': 'owner@sample.com',
            'street': 'Bole Road, Addis Ababa',
            'city': 'Addis Ababa',
            'zone': 'Bole',
            'latitude': ADDRESS_LAT,
            'longitude': ADDRESS_LNG,
            'delivery_radius_km': 15.0,
            'delivery_fee': 50.00,
            'minimum_order': 100.00,
            'estimated_prep_time': 25,
            'is_open_now': True,
            'accepts_orders': True,
            'halal_certified': True,
            'is_verified': True,
            'status': 'APPROVED',
        },
    )
    if restaurant.owner_id != owner.id:
        restaurant.owner = owner
    restaurant.is_open_now = True
    restaurant.accepts_orders = True
    restaurant.halal_certified = True
    restaurant.is_verified = True
    restaurant.status = 'APPROVED'
    restaurant.latitude = ADDRESS_LAT
    restaurant.longitude = ADDRESS_LNG
    restaurant.save()
    print(f'  restaurant: {restaurant.name} (id={restaurant.id}, status={restaurant.status})')

    RestaurantStaff.objects.get_or_create(restaurant=restaurant, user=users['RESTAURANT_STAFF'])

    print('== Sample menu ==')
    for category_name, items in MENU_ITEMS:
        category, _ = MenuCategory.objects.get_or_create(
            restaurant=restaurant, name=category_name,
            defaults={'description': '', 'sort_order': 0, 'is_active': True},
        )
        for name, desc, price in items:
            base = slugify(name)
            slug = base
            counter = 1
            while Food.objects.filter(restaurant=restaurant, slug=slug).exists():
                counter += 1
                slug = f'{base}-{counter}'
            Food.objects.get_or_create(
                restaurant=restaurant, slug=slug,
                defaults={
                    'category': category,
                    'name': name,
                    'short_description': desc,
                    'status': 'AVAILABLE',
                    'is_halal': True,
                    'is_featured': False,
                    'prep_time_minutes': 20,
                    'stock': 50,
                    'base_price': price,
                },
            )
            print(f'  food: {name} ({price} ETB)')

    Addon.objects.get_or_create(
        restaurant=restaurant, name='Extra Injera',
        defaults={'description': 'Extra injera portion', 'price': 30.00},
    )
    Addon.objects.get_or_create(
        restaurant=restaurant, name='Extra Berbere',
        defaults={'description': 'Extra spicy berbere', 'price': 10.00},
    )

    print()
    print('== Done ==')
    print(f'All sample accounts share the password: {PASSWORD}')
    for role, user in users.items():
        print(f'  {role:<20} {user.email}')

    print()
    print('Sample restaurant: Sample Halal Kitchen (id=%s)' % restaurant.id)


if __name__ == '__main__':
    main()
