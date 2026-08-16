import logging
import re
import requests
from decimal import Decimal
from django.conf import settings
from django.utils import timezone

from .models import PaymentTransaction, PaymentStatus, PaymentMethod

logger = logging.getLogger(__name__)

RESERVED_EMAIL_DOMAINS = ('.test', '.invalid', '.example', '.localhost', '.local')
BLOCKED_EMAIL_DOMAINS = ('test.com', 'example.com')


def normalize_email(email: str) -> str:
    """Chapa rejects some test domains (e.g. user@test.com). Substitute a valid one."""
    fallback = getattr(settings, 'CHAPA_PAYMENT_EMAIL', 'payments@halal.com')
    email = (email or '').strip().lower()
    if not email:
        return fallback
    domain = email.rsplit('@', 1)[-1].lower()
    if domain in BLOCKED_EMAIL_DOMAINS or any(domain.endswith(tld) for tld in RESERVED_EMAIL_DOMAINS):
        return fallback
    return email


def normalize_phone(phone: str) -> str:
    """Return a Chapa-acceptable 10-digit Ethiopian number, or '' if unusable.

    Chapa requires ``phone_number`` in ``09xxxxxxxx`` or ``07xxxxxxxx`` format
    and rejects E.164 (``+251...``) values, so convert before sending and omit
    the field entirely when the number cannot be validated.
    """
    try:
        from phonenumbers import parse, format_number, PhoneNumberFormat, is_valid_number
        parsed = parse(str(phone), 'ET')
        if is_valid_number(parsed):
            e164 = format_number(parsed, PhoneNumberFormat.E164)
            return '0' + e164[4:]
    except Exception:
        pass
    digits = re.sub(r'\D', '', str(phone))
    if len(digits) == 12 and digits.startswith('251'):
        digits = digits[3:]
    if len(digits) == 9 and digits[0] in '79':
        return '0' + digits
    if len(digits) == 10 and digits.startswith('0'):
        return digits
    return ''


class ChapaService:
    BASE_URL = getattr(settings, 'CHAPA_BASE_URL', 'https://api.chapa.co/v1')

    def __init__(self):
        self.secret_key = settings.CHAPA_SECRET_KEY
        self.public_key = getattr(settings, 'CHAPA_PUBLIC_KEY', '')
        self.return_url = getattr(settings, 'CHAPA_RETURN_URL', '')
        self.callback_url = getattr(settings, 'CHAPA_CALLBACK_URL', '')
        self.headers = {
            'Authorization': f'Bearer {self.secret_key}',
            'Content-Type': 'application/json',
        }

    def initialize_payment(self, transaction: PaymentTransaction, user_email: str, user_name: str = '', user_phone: str = '') -> dict:
        """Initialize a Chapa payment and return checkout URL."""
        tx_ref = str(transaction.transaction_id)

        payload = {
            'amount': str(transaction.amount),
            'currency': transaction.currency,
            'email': normalize_email(user_email),
            'tx_ref': tx_ref,
            'callback_url': self.callback_url,
            'return_url': self.return_url,
            'customizations': {
                'title': 'HalalDelivery',
                'description': f'Payment for Order #{transaction.order.order_number if transaction.order else tx_ref}',
            },
            'meta': {
                'transaction_id': str(transaction.id),
                'order_id': str(transaction.order_id) if transaction.order_id else '',
                'user_id': str(transaction.user_id),
            },
        }

        if user_name:
            parts = user_name.strip().split()
            payload['first_name'] = parts[0] if parts else ''
            payload['last_name'] = ' '.join(parts[1:]) if len(parts) > 1 else ''

        if user_phone:
            phone = normalize_phone(user_phone)
            if phone:
                payload['phone_number'] = phone

        try:
            response = requests.post(
                f'{self.BASE_URL}/transaction/initialize',
                json=payload,
                headers=self.headers,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()

            if data.get('status') == 'success':
                checkout_url = data.get('data', {}).get('checkout_url')
                transaction.external_transaction_id = tx_ref
                transaction.status = PaymentStatus.PROCESSING
                transaction.metadata = {
                    **transaction.metadata,
                    'checkout_url': checkout_url,
                    'chapa_response': data.get('data', {}),
                }
                transaction.save()

                return {
                    'success': True,
                    'checkout_url': checkout_url,
                    'tx_ref': tx_ref,
                }
            else:
                logger.error('Chapa init failed: %s', data)
                transaction.status = PaymentStatus.FAILED
                transaction.metadata = {
                    **transaction.metadata,
                    'chapa_error': data,
                }
                transaction.save()
                return {'success': False, 'error': data.get('message', 'Payment initialization failed')}

        except requests.exceptions.HTTPError as e:
            detail = ''
            try:
                detail = e.response.text[:500]
            except Exception:
                pass
            logger.error('Chapa init HTTP error: %s %s', e, detail)
            transaction.status = PaymentStatus.FAILED
            transaction.metadata = {
                **transaction.metadata,
                'chapa_error': detail or str(e),
            }
            transaction.save()

            error_message = 'Payment service unavailable'
            try:
                data = e.response.json()
                raw_message = data.get('message') or data.get('error') or ''
                if isinstance(raw_message, dict):
                    raw_message = '; '.join(
                        f'{field}: {", ".join(errs) if isinstance(errs, list) else errs}'
                        for field, errs in raw_message.items()
                    )
                if raw_message:
                    error_message = f'Payment failed: {raw_message}'
            except Exception:
                pass
            return {'success': False, 'error': error_message}

        except requests.exceptions.RequestException as e:
            logger.error('Chapa API error: %s', e)
            transaction.status = PaymentStatus.FAILED
            transaction.metadata = {
                **transaction.metadata,
                'chapa_error': str(e),
            }
            transaction.save()
            return {'success': False, 'error': 'Payment service unavailable'}

    def verify_payment(self, tx_ref: str) -> dict:
        """Verify a Chapa payment by transaction reference."""
        try:
            response = requests.get(
                f'{self.BASE_URL}/transaction/verify/{tx_ref}',
                headers=self.headers,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()

            if data.get('status') == 'success':
                chapa_data = data.get('data', {})
                return {
                    'success': True,
                    'status': chapa_data.get('status'),
                    'amount': chapa_data.get('amount'),
                    'currency': chapa_data.get('currency'),
                    'tx_ref': chapa_data.get('tx_ref'),
                    'reference': chapa_data.get('reference'),
                    'metadata': chapa_data,
                }
            else:
                return {'success': False, 'error': data.get('message', 'Verification failed')}

        except requests.exceptions.RequestException as e:
            logger.error('Chapa verify error: %s', e)
            return {'success': False, 'error': 'Verification service unavailable'}

    def process_webhook(self, payload: dict) -> dict:
        """Process Chapa webhook notification (idempotent)."""
        tx_ref = payload.get('tx_ref') or payload.get('trx_ref')
        status = (payload.get('status') or '').lower()

        if not tx_ref:
            return {'success': False, 'error': 'Missing tx_ref'}

        try:
            transaction = PaymentTransaction.objects.get(transaction_id=tx_ref)
        except PaymentTransaction.DoesNotExist:
            logger.warning('Chapa webhook: transaction not found for tx_ref=%s', tx_ref)
            return {'success': False, 'error': 'Transaction not found'}

        # Idempotency: already completed and order already paid -> nothing to do.
        already_done = (
            transaction.status == PaymentStatus.COMPLETED
            and transaction.order is not None
            and transaction.order.payment_status == 'PAID'
        )

        if status == 'success':
            # Best practice: re-query Chapa to confirm before granting value.
            verification = self.verify_payment(tx_ref)
            confirmed = verification.get('success') and verification.get('status') == 'success'
            if not confirmed:
                logger.warning('Chapa webhook success but verification failed for tx_ref=%s: %s', tx_ref, verification)
                return {'success': True, 'status': 'unverified'}

            transaction.status = PaymentStatus.COMPLETED
            transaction.paid_at = timezone.now()
            transaction.external_transaction_id = payload.get('reference') or verification.get('reference') or tx_ref
            transaction.metadata = {
                **transaction.metadata,
                'webhook_data': payload,
                'verification_data': verification.get('metadata'),
            }
            transaction.save()

            if transaction.order and not already_done:
                from ..orders.models import Order, OrderStatusHistory, OrderStatus as OS
                order = transaction.order
                order.payment_status = 'PAID'
                order.save()
                OrderStatusHistory.objects.create(
                    order=order,
                    status=OS.CONFIRMED,
                    notes='Payment confirmed via Chapa',
                )
            elif transaction.order is None and transaction.metadata.get('purpose') == 'wallet_topup':
                from .views import credit_wallet_for_topup
                credit_wallet_for_topup(transaction)

            return {'success': True, 'status': 'completed'}
        else:
            if transaction.status != PaymentStatus.COMPLETED:
                transaction.status = PaymentStatus.FAILED
                transaction.metadata = {
                    **transaction.metadata,
                    'webhook_data': payload,
                }
                transaction.save()
            # Never downgrade a paid order just because a stale failure webhook arrived.
            return {'success': True, 'status': 'failed'}


chapa_service = ChapaService()
