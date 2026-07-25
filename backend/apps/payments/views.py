from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import PaymentTransaction, PaymentRefund, SavedPaymentMethod
from .serializers import PaymentTransactionSerializer, PaymentRefundSerializer, SavedPaymentMethodSerializer


class PaymentTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PaymentTransaction.objects.filter(user=self.request.user).order_by('-created_at')


class PaymentRefundViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentRefundSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PaymentRefund.objects.filter(payment__user=self.request.user)


class SavedPaymentMethodViewSet(viewsets.ModelViewSet):
    serializer_class = SavedPaymentMethodSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedPaymentMethod.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)