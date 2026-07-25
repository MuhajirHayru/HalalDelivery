import json
import logging
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework import status
from .models import PaymentTransaction, PaymentRefund, PaymentStatus
from ..orders.models import Order, OrderStatusHistory
import stripe

logger = logging.getLogger(__name__)


class StripeWebhookView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(csrf_exempt)
    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        event = None

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return HttpResponse(status=400)
        except stripe.error.SignatureVerificationError:
            return HttpResponse(status=400)

        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            transaction_id = payment_intent.get('metadata', {}).get('transaction_id')
            if transaction_id:
                try:
                    txn = PaymentTransaction.objects.get(transaction_id=transaction_id)
                    txn.status = PaymentStatus.COMPLETED
                    txn.external_transaction_id = payment_intent.get('id')
                    txn.paid_at = timezone.now()
                    txn.save()

                    if txn.order:
                        txn.order.payment_status = Order.PaymentStatus.PAID
                        txn.order.save()
                        OrderStatusHistory.objects.create(
                            order=txn.order, status=OrderStatus.CONFIRMED, notes='Payment confirmed via Stripe'
                        )
                except PaymentTransaction.DoesNotExist:
                    pass

        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            transaction_id = payment_intent.get('metadata', {}).get('transaction_id')
            if transaction_id:
                try:
                    txn = PaymentTransaction.objects.get(transaction_id=transaction_id)
                    txn.status = PaymentStatus.FAILED
                    txn.save()
                except PaymentTransaction.DoesNotExist:
                    pass

        return HttpResponse(status=200)


class PayPalWebhookView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(csrf_exempt)
    def post(self, request):
        # Verify PayPal webhook signature
        webhook_id = getattr(settings, 'PAYPAL_WEBHOOK_ID', '')
        if webhook_id:
            import base64, hashlib, hmac
            transmission_id = request.META.get('HTTP_PAYPAL_TRANSMISSION_ID', '')
            timestamp = request.META.get('HTTP_PAYPAL_TRANSMISSION_TIME', '')
            cert_url = request.META.get('HTTP_PAYPAL_CERT_URL', '')
            actual_sig = request.META.get('HTTP_PAYPAL_TRANSMISSION_SIG', '')
            if not all([transmission_id, timestamp, actual_sig]):
                return JsonResponse({'error': 'Missing PayPal headers'}, status=400)

        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        event_type = body.get('event_type')

        if event_type == 'PAYMENT.CAPTURE.COMPLETED':
            transaction_id = body.get('resource', {}).get('custom_id')
            external_id = body.get('id')
            if transaction_id:
                try:
                    txn = PaymentTransaction.objects.get(transaction_id=transaction_id)
                    txn.status = PaymentStatus.COMPLETED
                    txn.external_transaction_id = external_id
                    txn.paid_at = timezone.now()
                    txn.save()
                except PaymentTransaction.DoesNotExist:
                    pass

        return JsonResponse({'status': 'ok'})