from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed


class ActiveUserJWTAuthentication(JWTAuthentication):
    """JWT authentication that only admits accounts the platform has approved.

    Login already refuses PENDING and REJECTED accounts; this also invalidates
    any token such an account may still hold, so they cannot use the API.
    """

    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        if user.status != 'ACTIVE':
            raise AuthenticationFailed('This account is not approved yet.', code='account_not_approved')
        return user
