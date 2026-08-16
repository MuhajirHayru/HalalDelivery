from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PaymentTransactionViewSet, PaymentRefundViewSet, SavedPaymentMethodViewSet,
    AdminPaymentViewSet, initialize_chapa_payment, verify_chapa_payment,
    chapa_webhook, payment_callback,
)
from .webhooks import StripeWebhookView, PayPalWebhookView

router = DefaultRouter()
router.register(r'transactions', PaymentTransactionViewSet, basename='transaction')
router.register(r'refunds', PaymentRefundViewSet, basename='refund')
router.register(r'saved-methods', SavedPaymentMethodViewSet, basename='saved-method')
router.register(r'admin/payments', AdminPaymentViewSet, basename='admin-payment')

urlpatterns = [
    path('', include(router.urls)),
    path('chapa/initialize/', initialize_chapa_payment, name='chapa-initialize'),
    path('chapa/verify/', verify_chapa_payment, name='chapa-verify'),
    path('webhook/chapa/', chapa_webhook, name='chapa-webhook'),
    path('callback/', payment_callback, name='payment-callback'),
    path('webhook/stripe/', StripeWebhookView.as_view(), name='stripe-webhook'),
    path('webhook/paypal/', PayPalWebhookView.as_view(), name='paypal-webhook'),
]
