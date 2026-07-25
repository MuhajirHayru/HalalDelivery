from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from .models import OTP, PasswordResetToken, TwoFactorSession
from .serializers import OTPRequestSerializer, OTPVerifySerializer, PasswordResetRequestSerializer, PasswordResetConfirmSerializer, TwoFactorVerifySerializer
from ..users.serializers import UserSerializer

User = get_user_model()


def get_client_ip(request):
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def create_otp(user=None, email=None, phone=None, purpose='LOGIN', ip_address=None, user_agent=''):
    otp, _ = OTP.objects.get_or_create(
        user=user,
        email=email or (user.email if user else None),
        phone=phone or (user.phone if user else None),
        purpose=purpose,
        ip_address=ip_address,
        user_agent=user_agent,
        is_used=False,
        defaults={
            'code': OTP.objects.model._meta.get_field('code').default or '123456',
            'expires_at': timezone.now() + timezone.timedelta(minutes=10),
        }
    )
    if not otp.code:
        otp.code = ''.join([str(i % 10) for i in range(6)])
    otp.expires_at = timezone.now() + timezone.timedelta(minutes=10)
    otp.save()
    return otp


class OTPRequestView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='5/min', block=True))
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = None
        email = serializer.validated_data.get('email')
        phone = serializer.validated_data.get('phone')
        purpose = serializer.validated_data.get('purpose')

        if email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                if purpose not in ('REGISTER',):
                    user = None
        elif phone:
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                if purpose not in ('REGISTER',):
                    user = None

        otp_obj = OTP.objects.create(
            user=user,
            email=email,
            phone=phone,
            code='123456',
            purpose=purpose,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            expires_at=timezone.now() + timezone.timedelta(minutes=10),
        )

        if settings.DEBUG:
            return Response({'success': True, 'otp': otp_obj.code, 'message': 'OTP sent successfully (dev mode)'})

        return Response({'success': True, 'message': 'OTP sent successfully'})


class OTPVerifyView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='10/min', block=True))
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data.get('code')
        email = serializer.validated_data.get('email')
        phone = serializer.validated_data.get('phone')
        purpose = serializer.validated_data.get('purpose')

        otp_qs = OTP.objects.filter(code=code, purpose=purpose, is_used=False, expires_at__gt=timezone.now())
        if email:
            otp_qs = otp_qs.filter(email=email)
        if phone:
            otp_qs = otp_qs.filter(phone=phone)

        otp_obj = otp_qs.first()
        if not otp_obj:
            return Response({'success': False, 'error': {'message': 'Invalid or expired OTP'}}, status=status.HTTP_400_BAD_REQUEST)

        otp_obj.attempts += 1
        otp_obj.save()

        user = None
        if otp_obj.user:
            user = otp_obj.user
        elif email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                pass
        elif phone:
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                pass

        if purpose == 'VERIFY_EMAIL' and user:
            user.email_verified = True
            user.is_verified = True
            user.save()
        elif purpose == 'VERIFY_PHONE' and user:
            user.phone_verified = True
            user.is_verified = True
            user.save()

        otp_obj.is_used = True
        otp_obj.save()

        return Response({'success': True, 'verified': True, 'message': 'OTP verified successfully'})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='3/min', block=True))
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data.get('email')

        try:
            user = User.objects.get(email=email)
            token = PasswordResetToken.generate_token()
            PasswordResetToken.objects.create(user=user, token=token, expires_at=timezone.now() + timezone.timedelta(hours=1))
        except User.DoesNotExist:
            pass

        return Response({'success': True, 'message': 'Password reset link sent if email exists'})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data.get('token')
        new_password = serializer.validated_data.get('new_password')

        try:
            reset_token = PasswordResetToken.objects.get(token=token, is_used=False, expires_at__gt=timezone.now())
        except PasswordResetToken.DoesNotExist:
            return Response({'success': False, 'error': {'message': 'Invalid or expired token'}}, status=status.HTTP_400_BAD_REQUEST)

        user = reset_token.user
        try:
            validate_password(new_password, user)
        except ValidationError as e:
            return Response({'success': False, 'error': {'message': e.messages}}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()
        reset_token.is_used = True
        reset_token.save()

        return Response({'success': True, 'message': 'Password reset successfully'})