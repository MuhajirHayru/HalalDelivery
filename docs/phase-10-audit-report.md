# HalalDelivery — Phase 10 Audit & Security Report

Date: 2026-08-11
Status: IMPLEMENTED for all previously-flagged security items; 50 backend tests green; frontend typecheck + build green.

---

## 1. Executive Summary

All three security findings identified in earlier phases are now **fixed and covered by regression tests**:

1. **Order price manipulation** — client-supplied `unit_price`/`total_price` are ignored; totals are recomputed server-side from the menu catalog (effective price + size + addons). Verified by `apps/orders/tests.py` (10 tests).
2. **Chapa payment IDOR** — `verify` and `callback` only mutate transactions owned by the authenticated user. Verified by `apps/payments/tests.py` (6 tests).
3. **Rider/tenant isolation** — role gating and cross-tenant data scoping verified by `apps/accounts/tests.py` (permission matrix, 17 tests) and `apps/delivery/tests.py` (rider lifecycle, 14 tests + 3 more).

**New bugs found and fixed while writing tests** (all were latent, live on the rider-assignment and profile paths):

| Bug | Location | Fix |
|---|---|---|
| `select_related('rider')` FieldError — crashed as soon as any rider was eligible | `delivery/services.py` | → `select_related('user')` |
| `RiderProfile` misread as `.rider` instead of `.user` across assignment path | `delivery/services.py` | → `.user` |
| `Decimal * float` TypeError in rider scoring | `delivery/services.py` | wrap floats via `Decimal(str(...))` |
| `user.get_full_name()` AttributeError (User is AbstractBaseUser, no such method) | `delivery/rider_views.py`, `delivery/services.py` | → `full_name or email` |
| Empty `avatar` FieldFile crashed JSON rendering of `/riders/me/` | `delivery/rider_views.py` | → `user.avatar.url if user.avatar else ''` |
| Rider accept never advanced `order.status` to `ASSIGNED` | `delivery/rider_views.py` | set `order.status = ASSIGNED` |

**Result:** `manage.py check` clean, `makemigrations --check --dry-run` clean, **50/50 tests pass**, `tsc --noEmit` clean, `vite build` succeeds.

---

## 2. Per-Actor Status

Legend: **IMPLEMENTED** = real, tested logic · **PARTIAL** = works but has gaps · **MISSING** = not built · **BROKEN** = crashes/unreachable · **INSECURE** = unsafe.

### Customer
- **IMPLEMENTED** — registration/login, browse restaurants + public menu, cart, order placement with server-side pricing, order list/detail, order cancel (within rules), payment (Chapa init/verify/callback), favorites, saved addresses, notifications, live tracking (poll + WS), profile update.
- **PARTIAL** — wallet top-up UI not wired end-to-end; coupons/reviews pass-through only.

### Restaurant Owner / Staff
- **IMPLEMENTED** — own-restaurant scoping (`restaurants_for_user`), dashboard stats, order accept/reject/status (CONFIRMED → PREPARING → READY_FOR_PICKUP), menu CRUD (categories, foods, sizes, addons) scoped to own restaurant, staff management, restaurant profile update.
- **PARTIAL** — analytics tab depends on `apps/analytics` (thin).

### Delivery Rider
- **IMPLEMENTED** — `/api/v1/riders/*`: profile (GET/PATCH, online/offline guard), stats, delivery requests, accept/reject, controlled status lifecycle (ACCEPTED → … → DELIVERED), proof upload, live location → tracking points. Order auto-assignment happy path now **tested and working** (was broken pre-fix).
- **PARTIAL** — push notifications are DB-only (no FCM sender); `expire_stale_assignments` relies on the polling request trigger.

### Super Admin
- **IMPLEMENTED** — full user listing, create admins, platform settings, restaurant approval, all-scope views, activity log.
- **PARTIAL** — platform settings update endpoint is thin; no multi-tenant Subscription/Tenant model (restaurant-as-tenant).

### Admin
- **IMPLEMENTED** — same as Super Admin minus admin creation; create owners/riders/customers.
- **PARTIAL** — depends on `apps/analytics` for some views.

### Support Agent
- **IMPLEMENTED** — tickets, messages, FAQs; customers see only their own tickets.

---

## 3. Role / Permission Matrix (verified by tests)

| Endpoint area | Customer | Owner/Staff | Rider | Support | Admin | Super Admin |
|---|---|---|---|---|---|---|
| `/accounts/users/` list | 403 | 403 | 403 | 403 | 200 | 200 |
| `/accounts/users/me/` | 200 (self only) | 200 | 200 | 200 | 200 | 200 |
| `/accounts/admin/users/create-admin/` | 403 | 403 | 403 | 403 | 403 | 200 |
| `/restaurants/admin/restaurants/` | 403 | 403 | 403 | 403 | 200 | 200 |
| `/restaurants/owner/restaurants/` | 403 | own only | 403 | 403 | 200 | 200 |
| `/restaurants/dashboard/stats/` | 403 | own | 403 | 403 | 200 | 200 |
| `/menu/*` (CRUD) | 403 | own restaurant | 403 | 403 | all | all |
| `/orders/` | own | own restaurant | none | — | all | all |
| `/orders/restaurant/` | 403 | own restaurant | 403 | 403 | all | all |
| `/riders/*` | 403 | 403 | own | 403 | 403 | 403 |
| `/delivery/*` | 403 | 403 | own | 403 | all | all |
| `/payments/transactions/` | own | own | own | own | all | all |
| `/payments/chapa/verify/` | own tx only | own | own | own | all | all |
| `/payments/admin/payments/` | 403 | 403 | 403 | 403 | 200 | 200 |
| `/support/tickets/` | own | own | own | all | all | all |
| `/favorites/` | own | own | own | own | own | own |
| `/locations/addresses/` | own | own | 403 | own | own | own |
| `/notifications/` | own | own | own | own | own | own |

---

## 4. Platform Area Status — 18 Sections

1. **Accounts & Auth** — IMPLEMENTED. JWT login, register with role, profiles auto-created, `me`, change-password, admin user management. User model lacks `get_full_name` (patched call sites); consider adding the method later.
2. **Restaurants** — IMPLEMENTED. Tenant helpers centralize owner/staff scoping; dashboard stats; admin approval flow; favorites integrated.
3. **Menu** — IMPLEMENTED. Category/Food/Size/Addon CRUD with `MenuAccessMixin` tenant isolation; public browse endpoints.
4. **Orders** — IMPLEMENTED. Server-side pricing (security fix #1), status machine + history, restaurant managed statuses, customer cancel, tracking payload.
5. **Cart** — IMPLEMENTED (backend). CartItem model + ViewSet.
6. **Delivery** — IMPLEMENTED. Rider API, assignment scoring (bugs fixed), status lifecycle syncing order status, proof, tracking points, stale-assignment expiry.
7. **Payments** — IMPLEMENTED. Chapa initialize/verify/callback/webhook (HMAC), IDOR fix (#2), admin payments, refunds, saved methods. Stripe/PayPal webhooks exist as views.
8. **Reviews** — PARTIAL. Models/endpoints exist; not exercised by tests this phase.
9. **Coupons** — PARTIAL. Models/endpoints exist; not wired into order totals (discount field currently unused in `OrderCreateSerializer.create`).
10. **Wallets** — PARTIAL. Wallet + transactions; top-up credited on Chapa completion; not covered by tests.
11. **Notifications** — IMPLEMENTED. `notify_user` (DB + Channels broadcast) wired into order/delivery transitions; Push/SMS/Email are DB records only.
12. **Chat** — PARTIAL. Models/endpoints exist; no tests.
13. **Analytics** — PARTIAL. Thin; dashboard widgets rely on it.
14. **CMS** — PARTIAL. Models/endpoints exist.
15. **Support** — IMPLEMENTED. Tickets/messages/FAQs scoped per user; agent access works.
16. **Locations** — IMPLEMENTED. Cities/zones/addresses; `Address.user` + `is_default`; rider excluded from address management.
17. **Favorites** — IMPLEMENTED. Add/remove/list, per-user scoping.
18. **Mobile (Flutter)** — **NOT BUILT (prerequisite missing).** `mobile/customer_app` and `mobile/driver_app` scaffolds are hand-written and *uncompiled*; Flutter/Dart SDK is **not installed** on this machine, so `flutter analyze`/`build` cannot run. The scaffolds are a code review target only until the toolchain is available.

---

## 5. Verification Evidence

- `manage.py check` → System check identified no issues.
- `manage.py makemigrations --check --dry-run` → No changes detected.
- Migrations `locations/0002_address_is_default_address_user.py` and `restaurants/0003_favoriterestaurant.py` applied; `migrate` clean.
- `manage.py test apps.accounts apps.orders apps.payments apps.delivery` → **Ran 50 tests, OK**.
- `npx tsc -p tsconfig.app.json --noEmit` → clean.
- `npx vite build` → built in ~24s.
- Chapa secrets remain redacted in `backend/.env`; webhook stays `@csrf_exempt` + HMAC verified.

---

## 6. Remaining Gaps / Next Actions

1. **Flutter SDK install** — required before `mobile/*_app` can be compiled or tested (prerequisite, not a code defect).
2. **Tests for remaining apps** — reviews, coupons, wallets, chat, cms, notifications (DB broadcast), analytics are untested.
3. **Coupons → order totals** — apply coupon discount in `OrderCreateSerializer.create`.
4. **Wallet/Pay-out for riders** — rider earnings are tracked; no payout flow yet.
5. **Push delivery** — implement FCM/APNs sender behind `apps/notifications/tasks.py`.
6. **Multi-tenant model** — restaurant-as-tenant is the current model; a platform Subscription/Tenant layer is a product decision, not a defect.
7. **Remaining stubs** — `settings/`, `auth/verify-otp/`, customer `dashboard/stats/` still return stubbed payloads (frontend-ready, backend TBD).
