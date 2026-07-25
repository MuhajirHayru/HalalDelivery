from django.core.cache import cache
from django.conf import settings
from django.utils import timezone
from django.core.mail import send_mail
from typing import Tuple
from .models import OTP


def verify_otp(email=None, phone=None, code='', purpose='LOGIN') -> Tuple[bool, str]:
    if not email and not phone:
        return False, 'Email or phone is required'

    otp_qs = OTP.objects.filter(
        code=code,
        purpose=purpose,
        is_used=False,
        expires_at__gt=timezone.now(),
    )
    if email:
        otp_qs = otp_qs.filter(email=email)
    if phone:
        otp_qs = otp_qs.filter(phone=phone)

    if otp_qs.exists():
        otp = otp_qs.first()
        otp.is_used = True
        otp.save()
        return True, 'OTP verified'
    return False, 'Invalid or expired OTP'


def send_otp_via_email(email, code):
    subject = 'Your verification code'
    message = f'Your verification code is {code}'
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])
    return True


def get_rate_limit_key(request, purpose):
    ip = request.META.get('REMOTE_ADDR', '')
    import html
    purpose = html.escape(str(purpose))
    return f'otp:{purpose}:{ip}'