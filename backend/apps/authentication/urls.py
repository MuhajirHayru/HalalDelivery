from django.urls import path
from .views import OTPRequestView, OTPVerifyView, PasswordResetRequestView, PasswordResetConfirmView
from .social_views import google_login, apple_login, facebook_login

urlpatterns = [
    path('otp/request/', OTPRequestView.as_view(), name='otp-request'),
    path('otp/verify/', OTPVerifyView.as_view(), name='otp-verify'),
    path('password-reset/request/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('social/google/', google_login, name='google-login'),
    path('social/apple/', apple_login, name='apple-login'),
    path('social/facebook/', facebook_login, name='facebook-login'),
]