"""
Custom exception handler for HalalDelivery API.
"""
import logging

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that standardizes error responses.
    """
    response = exception_handler(exc, context)

    if response is not None:
        response.data = {
            'success': False,
            'error': {
                'code': response.status_code,
                'type': _get_error_type(response.status_code, exc),
                'message': response.data if isinstance(response.data, str) else _format_errors(response.data),
            }
        }
        return response

    # Handle Django exceptions not caught by DRF
    if isinstance(exc, DjangoValidationError):
        return Response(
            {'success': False, 'error': {'code': 400, 'type': 'validation_error', 'message': exc.messages}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        return Response(
            {'success': False, 'error': {'code': 409, 'type': 'conflict', 'message': str(exc)}},
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, Http404):
        return Response(
            {'success': False, 'error': {'code': 404, 'type': 'not_found', 'message': 'Resource not found'}},
            status=status.HTTP_404_NOT_FOUND,
        )

    # Catch-all for unhandled exceptions. The reply stays generic; the reason
    # (with the traceback) is written to the server log.
    request = context.get('request')
    logger.exception(
        'Unhandled API error on %s %s', getattr(request, 'method', '?'), getattr(request, 'path', '?')
    )
    return Response(
        {'success': False, 'error': {'code': 500, 'type': 'server_error', 'message': 'An unexpected error occurred'}},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _get_error_type(status_code, exc):
    mapping = {
        400: 'bad_request',
        401: 'authentication_error',
        403: 'permission_denied',
        404: 'not_found',
        405: 'method_not_allowed',
        406: 'not_acceptable',
        409: 'conflict',
        410: 'gone',
        422: 'unprocessable_entity',
        429: 'too_many_requests',
        500: 'server_error',
        502: 'bad_gateway',
        503: 'service_unavailable',
    }
    return mapping.get(status_code, 'unknown_error')


def _format_errors(data):
    if isinstance(data, dict):
        # A plain DRF message (e.g. "detail") is shown without the field prefix.
        if list(data.keys()) == ['detail']:
            return str(data['detail'])
        messages = []
        for key, value in data.items():
            if isinstance(value, list):
                messages.append(f"{key}: {', '.join(str(v) for v in value)}")
            else:
                messages.append(f"{key}: {value}")
        return '; '.join(messages)
    if isinstance(data, list):
        return '; '.join(str(item) for item in data)
    return str(data)


class APIError(Exception):
    """Base API error with status code."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = 'An error occurred'

    def __init__(self, message=None, code=None):
        self.message = message or self.default_message
        self.code = code
        super().__init__(self.message)


class InsufficientFundsError(APIError):
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    default_message = 'Insufficient wallet balance'


class OrderAlreadyAcceptedError(APIError):
    status_code = status.HTTP_409_CONFLICT
    default_message = 'Order has already been accepted by another rider'


class RiderNotAvailableError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = 'Rider is not available for new orders'


class RestaurantClosedError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = 'Restaurant is currently closed'


class OutsideDeliveryRadiusError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = 'Delivery address is outside the restaurant delivery radius'


class InvalidCouponError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = 'Invalid or expired coupon'


class PaymentFailedError(APIError):
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    default_message = 'Payment processing failed'
