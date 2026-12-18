from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import CustomerProfile, RestaurantOwnerProfile, RiderProfile, AdminProfile

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    address = serializers.CharField(required=False, allow_blank=True, default='')
    latitude = serializers.FloatField(required=False, allow_null=True, default=None)
    longitude = serializers.FloatField(required=False, allow_null=True, default=None)
    city = serializers.CharField(required=False, allow_blank=True, default='')
    zone = serializers.CharField(required=False, allow_blank=True, default='')
    restaurant_name = serializers.CharField(required=False, allow_blank=True, default='')
    restaurant_description = serializers.CharField(required=False, allow_blank=True, default='')
    cuisine_types = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    class Meta:
        model = User
        fields = (
            'email', 'phone', 'full_name', 'password', 'password_confirm', 'role',
            'address', 'latitude', 'longitude', 'city', 'zone',
            'restaurant_name', 'restaurant_description', 'cuisine_types',
        )

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        role = attrs.get('role', 'CUSTOMER')
        if role not in ('CUSTOMER', 'DELIVERY_RIDER', 'RESTAURANT_OWNER'):
            raise serializers.ValidationError({'role': 'Only Customer, Rider, and Restaurant Owner roles can self-register.'})
        phone = attrs.get('phone')
        if phone:
            cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
            if cleaned.startswith('0') and not cleaned.startswith('+'):
                cleaned = '+251' + cleaned[1:]
            elif not cleaned.startswith('+'):
                cleaned = '+251' + cleaned
            if User.objects.filter(phone=cleaned).exists():
                raise serializers.ValidationError({'phone': 'This phone number is already registered.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        location_fields = ['address', 'latitude', 'longitude', 'city', 'zone',
                           'restaurant_name', 'restaurant_description', 'cuisine_types']
        location_data = {k: validated_data.pop(k) for k in location_fields if k in validated_data}

        # Customers and riders must be approved by a super admin before they can
        # sign in; restaurant owners go through restaurant approval instead.
        if (validated_data.get('role') or 'CUSTOMER') in ('CUSTOMER', 'DELIVERY_RIDER'):
            validated_data['status'] = 'PENDING'
        user = User.objects.create_user(**validated_data)

        if user.role == 'CUSTOMER':
            default_address = {
                'address': location_data.get('address', ''),
                'latitude': location_data.get('latitude'),
                'longitude': location_data.get('longitude'),
                'city': location_data.get('city', ''),
                'zone': location_data.get('zone', ''),
            }
            CustomerProfile.objects.get_or_create(
                user=user,
                defaults={'default_address': default_address},
            )
        elif user.role == 'RESTAURANT_OWNER':
            RestaurantOwnerProfile.objects.get_or_create(
                user=user,
                defaults={'business_name': location_data.get('restaurant_name', '')},
            )
            restaurant_name = location_data.get('restaurant_name', '')
            if restaurant_name:
                from apps.restaurants.models import Restaurant
                from django.utils.text import slugify
                slug = slugify(restaurant_name)
                Restaurant.objects.get_or_create(
                    owner=user,
                    slug=slug,
                    defaults={
                        'name': restaurant_name,
                        'description': location_data.get('restaurant_description', ''),
                        'cuisine_types': location_data.get('cuisine_types', []),
                        'phone': str(user.phone or ''),
                        'street': location_data.get('address', ''),
                        'city': location_data.get('city', ''),
                        'zone': location_data.get('zone', ''),
                        'latitude': location_data.get('latitude'),
                        'longitude': location_data.get('longitude'),
                    },
                )
        elif user.role == 'DELIVERY_RIDER':
            RiderProfile.objects.get_or_create(user=user)

        return user


class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['email'] = user.email
        token['full_name'] = user.full_name
        token['is_verified'] = user.is_verified
        return token

    def validate(self, attrs):
        try:
            data = super().validate(attrs)
        except AuthenticationFailed:
            # A rejected account is deactivated, so it looks like a wrong password.
            # Explain the real reason, but only when the password is correct.
            self._explain_rejection(attrs)
            raise
        if self.user.status == 'PENDING':
            raise PermissionDenied(
                'Your account is waiting for approval. You can sign in once the HalalDelivery team approves it.'
            )
        data['id'] = str(self.user.id)
        data['role'] = self.user.role
        data['full_name'] = self.user.full_name
        data['email'] = self.user.email
        return data

    def _explain_rejection(self, attrs):
        user = User.objects.filter(**{User.USERNAME_FIELD: attrs.get(User.USERNAME_FIELD)}).first()
        if user is not None and user.status == 'REJECTED' and user.check_password(attrs.get('password')):
            raise PermissionDenied(
                'Your registration was not approved. Please contact support for help.'
            )


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'phone', 'username', 'full_name', 'avatar', 'role', 'status',
                  'is_verified', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'phone', 'username', 'full_name', 'avatar', 'role', 'status',
                  'is_verified', 'created_at', 'updated_at')
        read_only_fields = ('id', 'email', 'role', 'created_at', 'updated_at', 'is_verified')


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)


class AdminUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    department = serializers.CharField(required=False, allow_blank=True, default='')
    phone = serializers.CharField(required=False, allow_blank=True, allow_null=True, default='')

    class Meta:
        model = User
        fields = ('email', 'phone', 'full_name', 'password', 'role', 'status', 'department')

    def validate_phone(self, value):
        if not value:
            return None
        cleaned = value.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        if cleaned.startswith('0') and not cleaned.startswith('+'):
            cleaned = '+251' + cleaned[1:]
        elif not cleaned.startswith('+'):
            cleaned = '+251' + cleaned
        if User.objects.filter(phone=cleaned).exists():
            raise serializers.ValidationError('This phone number is already registered.')
        return cleaned

    def create(self, validated_data):
        validated_data.pop('department', None)
        return User.objects.create_user(**validated_data)
