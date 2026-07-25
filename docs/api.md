# API Documentation

The REST API is documented using drf-spectacular.

- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI Schema: `/api/schema/`

## Authentication

All API endpoints (except auth endpoints) require JWT Bearer token authentication.

```bash
Authorization: Bearer <access_token>
```

## Endpoints

| Path | Description |
|------|-------------|
| `/api/v1/auth/otp/request/` | Request OTP |
| `/api/v1/auth/otp/verify/` | Verify OTP |
| `/api/v1/auth/password-reset/` | Request password reset |
| `/api/v1/users/` | User management |
| `/api/v1/restaurants/` | Browse restaurants |
| `/api/v1/restaurants/owner/restaurants/` | Restaurant owner management |
| `/api/v1/menu/foods/` | Menu items |
| `/api/v1/orders/` | Order management |
| `/api/v1/riders/profile/` | Rider profile |
| `/api/v1/delivery/` | Delivery tracking |
| `/api/v1/payments/` | Payments |
| `/api/v1/wallets/` | Wallet |
| `/api/v1/reviews/` | Reviews |
| `/api/v1/coupons/` | Coupons |
| `/api/v1/notifications/` | Notifications |
| `/api/v1/chat/` | Chat |
| `/api/v1/locations/cities/` | Cities |
| `/api/v1/support/` | Support tickets |
| `/api/v1/analytics/` | Analytics |

## Roles

- `SUPER_ADMIN` - Full platform access
- `ADMIN` - Admin operations
- `RESTAURANT_OWNER` - Restaurant management
- `RESTAURANT_STAFF` - Restaurant staff operations
- `DELIVERY_RIDER` - Delivery operations
- `CUSTOMER` - Customer operations

## Rate Limiting

- Anonymous: 100/hour
- Authenticated: 1000/hour
- Login: 5/minute
- OTP: 3/minute
- Order: 30/minute