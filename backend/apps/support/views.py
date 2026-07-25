from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import SupportTicket, SupportMessage, FAQ, TicketStatus
from .serializers import SupportTicketSerializer, SupportMessageSerializer, FAQSerializer
from core.permissions import IsAdminOrSuperAdmin


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return SupportTicketSerializer
        return SupportTicketSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return SupportTicket.objects.all().order_by('-created_at')
        return SupportTicket.objects.filter(user=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        ticket = self.get_object()
        assignee_id = request.data.get('assignee_id')
        ticket.assignee_id = assignee_id
        ticket.status = TicketStatus.IN_PROGRESS
        ticket.save(update_fields=['assignee', 'status'])
        return Response({'message': 'Ticket assigned'})

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        ticket.status = TicketStatus.RESOLVED
        ticket.resolved_at = timezone.now()
        ticket.save(update_fields=['status', 'resolved_at'])
        return Response({'message': 'Ticket resolved'})


class SupportMessageViewSet(viewsets.ModelViewSet):
    serializer_class = SupportMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        ticket_id = self.request.query_params.get('ticket_id')
        return SupportMessage.objects.filter(ticket_id=ticket_id).order_by('created_at') if ticket_id else SupportMessage.objects.none()

    def create(self, request, *args, **kwargs):
        ticket_id = request.data.get('ticket_id')
        ticket = get_object_or_404(SupportTicket, pk=ticket_id)
        if request.user.role not in ('SUPER_ADMIN', 'ADMIN') and ticket.user != request.user:
            return Response({'error': 'Not allowed'}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, ticket=ticket)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FAQSerializer
    permission_classes = [IsAuthenticated]
    queryset = FAQ.objects.filter(is_published=True).order_by('sort_order')
