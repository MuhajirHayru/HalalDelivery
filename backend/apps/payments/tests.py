"""
Tests for Chapa payment ownership (IDOR).

The verify and callback endpoints must only ever mutate transactions that
belong to the authenticated user.
"""
from decimal import Decimal
from unittest import mock

from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from ..accounts.models import User
from .models import PaymentTransaction, PaymentMethod, PaymentStatus


def bearer(user):
    return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user).access_token}'}


def fake_verify_success(tx_ref):
    return {
        'success': True,
        'status': 'success',
        'reference': f'ref-{tx_ref}',
        'metadata': {'verified': True},
    }


class ChapaOwnershipTestCase(TestCase):
    def setUp(self):
        self.owner_a = User.objects.create_user(email='a@test.com', role='CUSTOMER', password='testpass123')
        self.owner_b = User.objects.create_user(email='b@test.com', role='CUSTOMER', password='testpass123')
        self.tx = PaymentTransaction.objects.create(
            user=self.owner_a,
            transaction_id='txref-AAA',
            amount=Decimal('100.00'),
            currency='ETB',
            payment_method=PaymentMethod.CHAPA,
            status=PaymentStatus.PENDING,
            metadata={},
        )
        self.client = APIClient()

    def test_verify_does_not_complete_another_users_transaction(self):
        with mock.patch('apps.payments.views.chapa_service.verify_payment', side_effect=fake_verify_success):
            resp = self.client.post(
                '/api/v1/payments/chapa/verify/',
                {'tx_ref': 'txref-AAA'},
                format='json',
                **bearer(self.owner_b),
            )
        self.assertEqual(resp.status_code, 200)
        self.tx.refresh_from_db()
        self.assertEqual(self.tx.status, PaymentStatus.PENDING)

    def test_verify_completes_own_transaction(self):
        with mock.patch('apps.payments.views.chapa_service.verify_payment', side_effect=fake_verify_success):
            resp = self.client.post(
                '/api/v1/payments/chapa/verify/',
                {'tx_ref': 'txref-AAA'},
                format='json',
                **bearer(self.owner_a),
            )
        self.assertEqual(resp.status_code, 200)
        self.tx.refresh_from_db()
        self.assertEqual(self.tx.status, PaymentStatus.COMPLETED)
        self.assertEqual(self.tx.external_transaction_id, 'ref-txref-AAA')

    def test_callback_does_not_complete_another_users_transaction(self):
        with mock.patch('apps.payments.views.chapa_service.verify_payment', side_effect=fake_verify_success):
            resp = self.client.get(
                '/api/v1/payments/callback/?tx_ref=txref-AAA&status=success',
                **bearer(self.owner_b),
            )
        self.assertEqual(resp.status_code, 200)
        self.tx.refresh_from_db()
        self.assertEqual(self.tx.status, PaymentStatus.PENDING)

    def test_callback_completes_own_transaction(self):
        with mock.patch('apps.payments.views.chapa_service.verify_payment', side_effect=fake_verify_success):
            resp = self.client.get(
                '/api/v1/payments/callback/?tx_ref=txref-AAA&status=success',
                **bearer(self.owner_a),
            )
        self.assertEqual(resp.status_code, 200)
        self.tx.refresh_from_db()
        self.assertEqual(self.tx.status, PaymentStatus.COMPLETED)

    def test_transactions_list_only_returns_own(self):
        PaymentTransaction.objects.create(
            user=self.owner_b,
            transaction_id='txref-BBB',
            amount=Decimal('10.00'),
            currency='ETB',
            payment_method=PaymentMethod.CHAPA,
            status=PaymentStatus.COMPLETED,
            metadata={},
        )
        resp = self.client.get('/api/v1/payments/transactions/', **bearer(self.owner_a))
        self.assertEqual(resp.status_code, 200)
        ids = [t['id'] for t in resp.data['results']]
        self.assertIn(self.tx.id, ids)
        other_tx = PaymentTransaction.objects.get(transaction_id='txref-BBB')
        self.assertNotIn(other_tx.id, ids)

    def test_unauthenticated_verify_rejected(self):
        resp = self.client.post('/api/v1/payments/chapa/verify/', {'tx_ref': 'txref-AAA'}, format='json')
        self.assertEqual(resp.status_code, 401)
