"""
Social Authentication endpoints for JWT token exchange.
Handles Google, Apple, Facebook OAuth callbacks and returns JWT tokens.
"""
from django.conf import settings
from django.shortcuts import redirect
from allauth.socialaccount.models import SocialAccount, SocialToken, SocialApp
from allauth.socialaccount.providers.google.provider import GoogleProvider
from allauth.socialaccount.providers.facebook.provider import FacebookProvider
from allauth.socialaccount.providers.apple.provider import AppleProvider
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
import requests
from urllib.parse import urlparse

ALLOWED_OAUTH_HOSTS = {
    'oauth2.googleapis.com',
    'www.googleapis.com',
    'appleid.apple.com',
    'graph.facebook.com',
}


def _safe_get(url, **kwargs):
    host = urlparse(url).hostname
    if host not in ALLOWED_OAUTH_HOSTS:
        raise ValueError(f'Disallowed OAuth host: {host}')
    return requests.get(url, **kwargs)


def _safe_post(url, **kwargs):
    host = urlparse(url).hostname
    if host not in ALLOWED_OAUTH_HOSTS:
        raise ValueError(f'Disallowed OAuth host: {host}')
    return requests.post(url, **kwargs)

User = get_user_model()


def _get_jwt_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'role': user.role,
        'id': str(user.id),
    }


@api_view(['GET'])
@permission_classes([AllowAny])
def google_login(request):
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'Code required'}, status=400)

    app = SocialApp.objects.get(provider='google')
    token_url = 'https://oauth2.googleapis.com/token'
    data = {
        'code': code,
        'client_id': app.client_id,
        'client_secret': app.secret,
        'redirect_uri': request.build_absolute_uri('/api/v1/auth/social/google/'),
        'grant_type': 'authorization_code',
    }
    r = _safe_post(token_url, data=data)
    if r.status_code != 200:
        return Response({'error': 'Failed to exchange token'}, status=400)
    token_data = r.json()
    access_token = token_data.get('access_token')

    user_info = _safe_get('https://www.googleapis.com/oauth2/v2/userinfo', headers={'Authorization': f'Bearer {access_token}'})
    email = user_info.json().get('email')
    if not email:
        return Response({'error': 'Email not found'}, status=400)

    user, _ = User.objects.get_or_create(email=email, defaults={'role': 'CUSTOMER'})
    return Response(_get_jwt_for_user(user))


@api_view(['GET'])
@permission_classes([AllowAny])
def apple_login(request):
    code = request.GET.get('code')
    id_token = request.GET.get('id_token')
    if not code or not id_token:
        return Response({'error': 'Code and id_token required'}, status=400)

    import jwt
    public_key_url = 'https://appleid.apple.com/auth/keys'
    r = _safe_get(public_key_url)
    keys = r.json().get('keys', [])
    from jwt import algorithms
    public_key = algorithms.RSAAlgorithm.from_jwk(keys[0])
    decoded = jwt.decode(id_token, public_key, algorithms=['RS256'], audience=settings.SOCIALACCOUNT_PROVIDERS['apple']['APP']['client_id'])
    email = decoded.get('email')
    if not email:
        return Response({'error': 'Email not found in token'}, status=400)
    user, _ = User.objects.get_or_create(email=email, defaults={'role': 'CUSTOMER'})
    return Response(_get_jwt_for_user(user))


@api_view(['GET'])
@permission_classes([AllowAny])
def facebook_login(request):
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'Code required'}, status=400)
    app = SocialApp.objects.get(provider='facebook')
    token_url = 'https://graph.facebook.com/v18.0/oauth/access_token'
    params = {
        'client_id': app.client_id,
        'client_secret': app.secret,
        'redirect_uri': request.build_absolute_uri('/api/v1/auth/social/facebook/'),
        'code': code,
    }
    r = _safe_get(token_url, params=params).json()
    access_token = r.get('access_token')
    if not access_token:
        return Response({'error': 'Invalid code'}, status=400)
    user_info = _safe_get(f'https://graph.facebook.com/me?fields=email&access_token={access_token}').json()
    email = user_info.get('email')
    if not email:
        return Response({'error': 'Email not found'}, status=400)
    user, _ = User.objects.get_or_create(email=email, defaults={'role': 'CUSTOMER'})
    return Response(_get_jwt_for_user(user))