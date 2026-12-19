import secrets

from django.test import TestCase

from ..accounts.models import User
from .models import Restaurant


def make_restaurant(owner, name, **fields):
    return Restaurant.objects.create(owner=owner, name=name, phone='+251933333333', street='Bole', **fields)


class RestaurantSlugTestCase(TestCase):
    """A restaurant created without a slug (sign-up form, API) gets one built from its name."""

    def setUp(self):
        self.owner = User.objects.create_user(
            email='slug-owner@test.com', role='RESTAURANT_OWNER', password=secrets.token_urlsafe(32)
        )

    def test_slug_is_built_from_the_name(self):
        restaurant = make_restaurant(self.owner, 'Tibs & Injera House')

        self.assertEqual(restaurant.slug, 'tibs-injera-house')

    def test_same_name_gets_a_number(self):
        first = make_restaurant(self.owner, 'Tibs & Injera House')
        second = make_restaurant(self.owner, 'Tibs & Injera House')

        self.assertEqual(first.slug, 'tibs-injera-house')
        self.assertEqual(second.slug, 'tibs-injera-house-2')

    def test_slug_given_by_hand_is_kept(self):
        restaurant = make_restaurant(self.owner, 'Tibs & Injera House', slug='my-kitchen')

        self.assertEqual(restaurant.slug, 'my-kitchen')
