from django.core.exceptions import ValidationError
import re


def validate_phone_number(value):
    import phonenumbers
    from phonenumbers import NumberParseException
    try:
        number = phonenumbers.parse(str(value), None)
        if not phonenumbers.is_valid_number(number):
            raise ValidationError('Enter a valid phone number.')
    except NumberParseException:
        raise ValidationError('Enter a valid phone number.')


def validate_password_strength(value):
    if len(value) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    if not re.search(r'[A-Z]', value):
        raise ValidationError('Password must contain at least one uppercase letter.')
    if not re.search(r'[a-z]', value):
        raise ValidationError('Password must contain at least one lowercase letter.')
    if not re.search(r'[0-9]', value):
        raise ValidationError('Password must contain at least one digit.')