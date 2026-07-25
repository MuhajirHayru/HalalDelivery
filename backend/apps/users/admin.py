from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'phone', 'role', 'status', 'is_verified', 'created_at')
    list_filter = ('role', 'status', 'is_verified', 'created_at')
    search_fields = ('email', 'phone', 'full_name', 'username')
    ordering = ('-created_at',)
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'phone', 'avatar', 'cover', 'bio', 'date_of_birth', 'gender')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'role', 'status', 'groups', 'user_permissions')}),
        ('Settings', {'fields': ('language', 'currency', 'timezone')}),
        ('Security', {'fields': ('is_verified', 'email_verified', 'phone_verified', 'two_factor_enabled', 'firebase_token')}),
        ('Metadata', {'fields': ('notification_preferences', 'privacy_settings', 'device_info', 'last_location', 'last_login_ip', 'login_count', 'metadata')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'password1', 'password2', 'role', 'status'),
        }),
    )