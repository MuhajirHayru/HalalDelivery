from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'content_type', 'object_id', 'actor', 'ip_address', 'created_at')
    list_filter = ('action', 'content_type', 'created_at')
    search_fields = ('object_repr', 'actor__email', 'ip_address')
    readonly_fields = ('created_at',)
