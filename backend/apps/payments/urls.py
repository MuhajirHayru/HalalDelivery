from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentTransactionViewSet, PaymentRefundViewSet, SavedPaymentMethodViewSet
from .webhooks import StripeWebhookView, PayPalWebhookView

router = DefaultRouter()
router.register(r'transactions', PaymentTransactionViewSet, basename='transaction')
router.register(r'refunds', PaymentRefundViewSet, basename='refund')
router.register(r'saved-methods', SavedPaymentMethodViewSet, basename='saved-method')

urlpatterns = [
    path('', include(router.urls)),
    path('webhook/stripe/', StripeWebhookView.as_view(), name='stripe-webhook'),
    path('webhook/paypal/', PayPalWebhookView.as_view(), name='paypal-webhook'),
]