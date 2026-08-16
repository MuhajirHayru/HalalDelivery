from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/stats/', views.customer_dashboard_stats, name='customer-dashboard-stats'),
    path('settings/', views.user_settings, name='user-settings'),
    path('auth/verify-otp/', views.verify_otp, name='verify-otp'),
]
