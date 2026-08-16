from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone

from .models import SupportTicket, SupportMessage, SupportFAQ, TicketStatus
from .serializers import (
    SupportTicketSerializer,
    SupportTicketCreateSerializer,
    SupportMessageSerializer,
    SupportFAQSerializer,
)
from .permissions import IsSupportAgentOrAdmin


def _is_agent_or_admin(user):
    return getattr(user, 'role', None) in ('SUPPORT_AGENT', 'ADMIN', 'SUPER_ADMIN')


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if _is_agent_or_admin(user):
            qs = SupportTicket.objects.filter(is_deleted=False).order_by('-created_at')
            status_filter = self.request.query_params.get('status')
            if status_filter:
                qs = qs.filter(status=status_filter)
            assignee = self.request.query_params.get('assigned_to')
            if assignee == 'me':
                qs = qs.filter(assigned_to=user)
            return qs
        return SupportTicket.objects.filter(user=user, is_deleted=False).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return SupportTicketCreateSerializer
        return SupportTicketSerializer

    def get_object(self):
        obj = super().get_object()
        if not _is_agent_or_admin(self.request.user) and obj.user_id != self.request.user.id:
            raise PermissionDenied('You do not have access to this ticket')
        return obj

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, status=TicketStatus.OPEN)

    def perform_update(self, serializer):
        user = self.request.user
        ticket = serializer.instance
        is_owner = ticket.user_id == user.id
        if _is_agent_or_admin(user):
            if serializer.validated_data.get('status') == TicketStatus.RESOLVED:
                serializer.validated_data['resolved_at'] = ticket.resolved_at or timezone.now()
            if serializer.validated_data.get('status') == TicketStatus.CLOSED:
                serializer.validated_data['closed_at'] = ticket.closed_at or timezone.now()
            serializer.save()
        elif is_owner:
            # Customers may update their message/subject/category while open.
            if ticket.status not in (TicketStatus.OPEN, TicketStatus.WAITING_ON_CUSTOMER):
                raise PermissionDenied('This ticket is no longer open for edits')
            serializer.validated_data.pop('status', None)
            serializer.validated_data.pop('priority', None)
            serializer.validated_data.pop('assigned_to', None)
            serializer.save()
        else:
            raise PermissionDenied('You do not have access to this ticket')

    @action(detail=True, methods=['get', 'post'])
    def messages(self, request, pk=None):
        ticket = self.get_object()
        if request.method == 'GET':
            msgs = ticket.messages.filter(is_deleted=False)
            serializer = SupportMessageSerializer(msgs, many=True)
            return Response(serializer.data)
        body = request.data.get('body')
        if not body:
            return Response({'error': 'body is required'}, status=status.HTTP_400_BAD_REQUEST)
        msg = SupportMessage.objects.create(ticket=ticket, sender=request.user, body=body)
        if not _is_agent_or_admin(request.user):
            if ticket.status == TicketStatus.IN_PROGRESS:
                ticket.status = TicketStatus.WAITING_ON_CUSTOMER
                ticket.save(update_fields=['status', 'updated_at'])
        else:
            if ticket.status == TicketStatus.WAITING_ON_CUSTOMER:
                ticket.status = TicketStatus.IN_PROGRESS
                ticket.save(update_fields=['status', 'updated_at'])
        return Response(SupportMessageSerializer(msg).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsSupportAgentOrAdmin])
    def agents(self, request):
        from django.contrib.auth import get_user_model
        users = get_user_model().objects.filter(
            is_deleted=False, is_active=True, role='SUPPORT_AGENT'
        ).order_by('email')
        data = [{'id': u.id, 'full_name': u.full_name, 'email': u.email} for u in users]
        return Response(data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsSupportAgentOrAdmin])
    def assign(self, request, pk=None):
        ticket = self.get_object()
        agent_id = request.data.get('assigned_to')
        if not agent_id:
            return Response({'error': 'assigned_to is required'}, status=status.HTTP_400_BAD_REQUEST)
        from django.contrib.auth import get_user_model
        agent = get_user_model().objects.filter(id=agent_id, role='SUPPORT_AGENT').first()
        if agent is None:
            return Response({'error': 'Target user is not a support agent'}, status=status.HTTP_400_BAD_REQUEST)
        ticket.assigned_to = agent
        if ticket.status == TicketStatus.OPEN:
            ticket.status = TicketStatus.IN_PROGRESS
        ticket.save(update_fields=['assigned_to', 'status', 'updated_at'])
        return Response({'message': 'Ticket assigned', 'assigned_to': agent.id})


class SupportMessageViewSet(viewsets.ModelViewSet):
    serializer_class = SupportMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = SupportMessage.objects.filter(is_deleted=False)
        if _is_agent_or_admin(user):
            return qs
        return qs.filter(ticket__user=user)

    def get_object(self):
        obj = super().get_object()
        if not _is_agent_or_admin(self.request.user) and obj.ticket.user_id != self.request.user.id:
            raise PermissionDenied('You do not have access to this message')
        return obj

    def perform_create(self, serializer):
        ticket = serializer.validated_data.get('ticket')
        if not _is_agent_or_admin(self.request.user) and ticket.user_id != self.request.user.id:
            raise PermissionDenied('You do not have access to this ticket')
        serializer.save(sender=self.request.user)


class SupportFAQViewSet(viewsets.ModelViewSet):
    serializer_class = SupportFAQSerializer
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action == 'list':
            return [AllowAny()]
        return [IsAuthenticated(), IsSupportAgentOrAdmin()]

    def get_queryset(self):
        user = self.request.user
        qs = SupportFAQ.objects.filter(is_deleted=False)
        if not (getattr(user, 'is_authenticated', False) and _is_agent_or_admin(user)):
            qs = qs.filter(is_active=True)
        return qs

    def list(self, request):
        qs = self.get_queryset()
        category = request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)
        return Response(SupportFAQSerializer(qs, many=True).data)
