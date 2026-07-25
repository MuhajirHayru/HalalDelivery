from django.contrib import admin
from .models import Notification, NotificationTemplate, PushNotification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'channel', 'is_read', 'created_at')
    list_filter = ('notification_type', 'channel', 'is_read', 'created_at')
    search_fields = ('user__email', 'title', 'body')
    readonly_fields = ('created_at',)


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'notification_type', 'channel', 'is_active')
    list_filter = ('notification_type', 'channel', 'is_active')
    search_fields = ('name', 'title_template')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PushNotification)
class PushNotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification', 'is_sent', 'sent_at', 'created_at')
    list_filter = ('is_sent', 'created_at')
    search_fields = ('user__email', 'device_token')
