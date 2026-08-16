from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated


class PlatformConfigView(APIView):
    """Public endpoint returning platform configuration for the frontend."""
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            from constance import config
            currency = config.PLATFORM_CURRENCY
            tax_percentage = config.TAX_PERCENTAGE
            delivery_fee_base = config.DELIVERY_FEE_BASE
            service_fee_percentage = config.SERVICE_FEE_PERCENTAGE
            minimum_order_amount = config.MINIMUM_ORDER_AMOUNT
            free_delivery_threshold = config.FREE_DELIVERY_THRESHOLD
            express_delivery_fee = config.EXPRESS_DELIVERY_FEE
            max_delivery_radius_km = config.MAX_DELIVERY_RADIUS_KM
            chapa_enabled = config.CHAPA_ENABLED
            cash_on_delivery_enabled = config.CASH_ON_DELIVERY_ENABLED
            wallet_topup_enabled = config.WALLET_TOPUP_ENABLED
            platform_name = config.PLATFORM_NAME
            platform_tagline = config.PLATFORM_TAGLINE
            default_map_lat = config.DEFAULT_MAP_LAT
            default_map_lng = config.DEFAULT_MAP_LNG
            quick_topup_raw = config.QUICK_TOPUP_AMOUNTS
            supported_languages_raw = config.SUPPORTED_LANGUAGES
            cuisine_types_raw = config.CUISINE_TYPES
            std_min = config.STANDARD_DELIVERY_MINUTES
            std_max = config.STANDARD_DELIVERY_MAX_MINUTES
            exp_min = config.EXPRESS_DELIVERY_MINUTES
            exp_max = config.EXPRESS_DELIVERY_MAX_MINUTES
        except Exception:
            currency = 'ETB'
            tax_percentage = 8
            delivery_fee_base = 5.00
            service_fee_percentage = 10
            minimum_order_amount = 10.00
            free_delivery_threshold = 50.00
            express_delivery_fee = 3.99
            max_delivery_radius_km = 30
            chapa_enabled = True
            cash_on_delivery_enabled = True
            wallet_topup_enabled = True
            platform_name = 'HalalDelivery'
            platform_tagline = 'Premium Halal Food Delivery'
            default_map_lat = 9.0054
            default_map_lng = 38.7636
            quick_topup_raw = '50,100,200,500'
            supported_languages_raw = 'en,ar,fr'
            cuisine_types_raw = 'Ethiopian,Middle Eastern,South Asian,Turkish,Indonesian,Moroccan,American,Chinese,Japanese,Korean,Thai,Mediterranean'
            std_min = 30
            std_max = 45
            exp_min = 15
            exp_max = 20

        quick_topup_amounts = [int(x.strip()) for x in str(quick_topup_raw).split(',') if x.strip().isdigit()]
        supported_languages = [x.strip() for x in str(supported_languages_raw).split(',') if x.strip()]
        cuisine_types = [x.strip() for x in str(cuisine_types_raw).split(',') if x.strip()]

        return Response({
            'currency': currency,
            'tax_percentage': float(tax_percentage),
            'delivery_fee_base': float(delivery_fee_base),
            'service_fee_percentage': float(service_fee_percentage),
            'minimum_order_amount': float(minimum_order_amount),
            'free_delivery_threshold': float(free_delivery_threshold),
            'express_delivery_fee': float(express_delivery_fee),
            'max_delivery_radius_km': float(max_delivery_radius_km),
            'chapa_enabled': str(chapa_enabled).lower() == 'true',
            'cash_on_delivery_enabled': str(cash_on_delivery_enabled).lower() == 'true',
            'wallet_topup_enabled': str(wallet_topup_enabled).lower() == 'true',
            'platform_name': str(platform_name),
            'platform_tagline': str(platform_tagline),
            'default_map_center': {
                'lat': float(default_map_lat),
                'lng': float(default_map_lng),
            },
            'quick_topup_amounts': quick_topup_amounts,
            'supported_languages': supported_languages,
            'cuisine_types': cuisine_types,
            'standard_delivery': {
                'min_minutes': int(std_min),
                'max_minutes': int(std_max),
            },
            'express_delivery': {
                'min_minutes': int(exp_min),
                'max_minutes': int(exp_max),
            },
        })


class PlatformConfigUpdateView(APIView):
    """Super admin can update platform configuration."""
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        if request.user.role != 'SUPER_ADMIN':
            return Response({'detail': 'Only super admin can update platform settings'}, status=403)

        from constance import config
        updatable_fields = [
            'PLATFORM_NAME', 'PLATFORM_TAGLINE', 'PLATFORM_CURRENCY',
            'TAX_PERCENTAGE', 'DELIVERY_FEE_BASE', 'FREE_DELIVERY_THRESHOLD',
            'EXPRESS_DELIVERY_FEE', 'SERVICE_FEE_PERCENTAGE',
            'MINIMUM_ORDER_AMOUNT', 'MAX_DELIVERY_RADIUS_KM',
            'CHAPA_ENABLED', 'CASH_ON_DELIVERY_ENABLED', 'WALLET_TOPUP_ENABLED',
            'DEFAULT_MAP_LAT', 'DEFAULT_MAP_LNG',
            'STANDARD_DELIVERY_MINUTES', 'STANDARD_DELIVERY_MAX_MINUTES',
            'EXPRESS_DELIVERY_MINUTES', 'EXPRESS_DELIVERY_MAX_MINUTES',
            'CUISINE_TYPES', 'SUPPORTED_LANGUAGES', 'QUICK_TOPUP_AMOUNTS',
        ]
        updated = {}
        for field in updatable_fields:
            if field in request.data:
                setattr(config, field, request.data[field])
                updated[field] = request.data[field]
        return Response({'updated': updated})
