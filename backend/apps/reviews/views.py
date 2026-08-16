from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Avg

from .models import Review, ReviewImage, ReviewReply
from .serializers import ReviewSerializer, ReviewCreateSerializer, ReviewImageSerializer, ReviewReplySerializer
from ..accounts.permissions import IsOwnerOrAdmin


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return ReviewCreateSerializer
        return ReviewSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Review.objects.filter(is_deleted=False).order_by('-created_at')
        elif user.role == 'RESTAURANT_OWNER':
            return Review.objects.filter(restaurant__owner=user, is_deleted=False).order_by('-created_at')
        return Review.objects.filter(user=user, is_deleted=False).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['post'])
    def reply(self, request, pk=None):
        review = self.get_object()
        serializer = ReviewReplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(review=review, user=request.user)
        return Response(serializer.data)


class ReviewImageViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewImageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        review_id = self.request.query_params.get('review_id')
        return ReviewImage.objects.filter(review_id=review_id) if review_id else ReviewImage.objects.none()

    def perform_create(self, serializer):
        review_id = self.request.data.get('review_id')
        review = get_object_or_404(Review, pk=review_id, user=self.request.user)
        serializer.save(review=review)


class ReviewReplyViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReviewReplySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        review_id = self.request.query_params.get('review_id')
        return ReviewReply.objects.filter(review_id=review_id) if review_id else ReviewReply.objects.none()
