from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG = RGBColor(0x0F, 0x17, 0x2A)
PRIMARY = RGBColor(0x10, 0xB9, 0x81)
SECONDARY = RGBColor(0xF5, 0x9E, 0x0B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x94, 0xA3, 0xB8)
LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
CARD_BG = RGBColor(0x1E, 0x29, 0x3B)

def set_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape(slide, left, top, w, h, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_text(slide, left, top, w, h, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name='Calibri'):
    txBox = slide.shapes.add_textbox(left, top, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_multiline(slide, left, top, w, h, lines, size=16, color=WHITE, line_spacing=1.5, bold_first=False):
    txBox = slide.shapes.add_textbox(left, top, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = 'Calibri'
        p.space_after = Pt(size * 0.6)
        if bold_first and i == 0:
            p.font.bold = True
    return txBox

def add_bullet_list(slide, left, top, w, h, items, size=15, color=WHITE):
    txBox = slide.shapes.add_textbox(left, top, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = 'Calibri'
        p.space_after = Pt(6)
        p.level = 0
    return txBox

def card(slide, left, top, w, h, title, body_lines, title_color=PRIMARY, icon=""):
    shape = add_shape(slide, left, top, w, h, CARD_BG)
    label = f"{icon} {title}" if icon else title
    add_text(slide, left + Inches(0.3), top + Inches(0.2), w - Inches(0.6), Inches(0.5), label, size=18, color=title_color, bold=True)
    add_bullet_list(slide, left + Inches(0.3), top + Inches(0.7), w - Inches(0.6), h - Inches(0.9), body_lines, size=13, color=LIGHT)

# ========== SLIDE 1: Title ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(1), Inches(1.5), Inches(11), Inches(1.2), "HalalDelivery", size=54, color=PRIMARY, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, Inches(1), Inches(2.7), Inches(11), Inches(0.8), "International Halal Food Delivery Platform", size=28, color=WHITE, align=PP_ALIGN.CENTER)
add_shape(slide, Inches(5.5), Inches(3.6), Inches(2.3), Inches(0.05), PRIMARY)
add_text(slide, Inches(1), Inches(4.0), Inches(11), Inches(0.6), "MVP - Step-by-Step Architecture & Workflow", size=20, color=GRAY, align=PP_ALIGN.CENTER)
add_text(slide, Inches(1), Inches(5.5), Inches(11), Inches(0.5), "Django + PostgreSQL  |  React 19 + TypeScript  |  Docker", size=16, color=GRAY, align=PP_ALIGN.CENTER)
add_text(slide, Inches(1), Inches(6.3), Inches(11), Inches(0.4), "2026", size=14, color=GRAY, align=PP_ALIGN.CENTER)

# ========== SLIDE 2: Project Overview ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "1. Project Overview", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)
add_text(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(1.2),
    "HalalDelivery is a full-stack food delivery platform connecting customers with verified halal restaurants. "
    "It features real-time order tracking, GPS-powered delivery, multi-role dashboards, payment integration, "
    "and multi-language support including Arabic RTL.",
    size=17, color=LIGHT)

card(slide, Inches(0.8), Inches(3.0), Inches(3.6), Inches(2.0), "Customer", ["Browse restaurants", "Place orders", "Track delivery live", "Pay via card/wallet/cash", "Rate & review"], PRIMARY, "01")
card(slide, Inches(4.7), Inches(3.0), Inches(3.6), Inches(2.0), "Restaurant Owner", ["Manage menu items", "View orders & stats", "Accept/reject orders", "Manage pricing"], SECONDARY, "02")
card(slide, Inches(8.6), Inches(3.0), Inches(3.6), Inches(2.0), "Delivery Rider", ["Go online/offline", "Accept delivery requests", "Navigate to restaurant", "Deliver to customer"], RGBColor(0x38, 0xBD, 0xF8), "03")
card(slide, Inches(0.8), Inches(5.3), Inches(3.6), Inches(1.8), "Admin", ["Platform stats", "Verify restaurants", "Manage users", "View reports"], RGBColor(0xA7, 0x8B, 0xFA), "04")
card(slide, Inches(4.7), Inches(5.3), Inches(3.6), Inches(1.8), "Support", ["Ticket system", "FAQ management", "Live chat", "Issue resolution"], RGBColor(0xF4, 0x72, 0xB6), "05")
card(slide, Inches(8.6), Inches(5.3), Inches(3.6), Inches(1.8), "System", ["6 user roles", "23 backend apps", "22 frontend pages", "30+ API endpoints"], GRAY, "SYS")

# ========== SLIDE 3: Tech Stack ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "2. Technology Stack", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

card(slide, Inches(0.8), Inches(1.6), Inches(5.7), Inches(5.5), "Backend", [
    "Django 5+ with Django REST Framework",
    "PostgreSQL + PostGIS for geospatial queries",
    "Redis for caching & Celery message broker",
    "Celery + Celery Beat for async tasks",
    "Django Channels + Daphne for WebSockets",
    "JWT authentication (SimpleJWT)",
    "drf-spectacular for OpenAPI docs",
    "GeoDjango for location-based queries",
    "23 modular apps: users, auth, restaurants,",
    "  menu, orders, riders, delivery, payments,",
    "  wallets, reviews, coupons, referrals,",
    "  loyalty, notifications, chat, cms, etc.",
], PRIMARY)

card(slide, Inches(6.8), Inches(1.6), Inches(5.7), Inches(2.6), "Frontend", [
    "React 19 + TypeScript",
    "Vite 6 for fast dev & builds",
    "TailwindCSS + shadcn/ui (Radix)",
    "React Router v7 with lazy loading",
    "React Query v5 for data fetching",
    "Zustand for state management",
    "React Hook Form + Zod validation",
    "React Leaflet for maps",
    "Framer Motion animations",
    "i18next for EN/AR/FR + RTL",
], SECONDARY)

card(slide, Inches(6.8), Inches(4.5), Inches(5.7), Inches(2.6), "Infrastructure", [
    "Docker Compose for full stack orchestration",
    "Nginx reverse proxy (API, WS, static)",
    "PostGIS 16-3.4 container",
    "Redis 7 Alpine container",
    "Separate Celery worker + beat containers",
    "Gunicorn WSGI (4 workers) for production",
    "WhiteNoise for static file serving",
], RGBColor(0x38, 0xBD, 0xF8))

# ========== SLIDE 4: How to Run ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "3. How to Run (Step by Step)", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

steps = [
    ("Step 1", "Prerequisites", "Python 3.11+, Node.js 20+, PostgreSQL + PostGIS, Redis, Docker (optional)"),
    ("Step 2", "Backend Setup", "cd backend -> python -m venv venv -> pip install -r requirements.txt -> cp .env.example .env -> python manage.py migrate -> python manage.py runserver"),
    ("Step 3", "Frontend Setup", "cd frontend -> npm install -> npm run dev (opens on localhost:5173)"),
    ("Step 4", "Docker (Optional)", "docker-compose up --build (starts PostgreSQL, Redis, backend, Celery, frontend, Nginx)"),
    ("Step 5", "MVP Mode", "USE_MOCK = true in src/lib/axios.ts intercepts all API calls with realistic mock data. No backend needed."),
]

for i, (step, title, desc) in enumerate(steps):
    y = Inches(1.5) + Inches(i * 1.1)
    shape = add_shape(slide, Inches(0.8), y, Inches(11.7), Inches(0.95), CARD_BG)
    add_text(slide, Inches(1.0), y + Inches(0.08), Inches(1.5), Inches(0.35), step, size=14, color=PRIMARY, bold=True)
    add_text(slide, Inches(2.8), y + Inches(0.08), Inches(2.5), Inches(0.35), title, size=16, color=WHITE, bold=True)
    add_text(slide, Inches(5.3), y + Inches(0.08), Inches(7.0), Inches(0.8), desc, size=13, color=GRAY)

# ========== SLIDE 5: Architecture ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "4. Application Architecture", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

# Client layer
add_text(slide, Inches(0.8), Inches(1.5), Inches(11), Inches(0.5), "CLIENT LAYER", size=14, color=SECONDARY, bold=True)
card(slide, Inches(0.8), Inches(1.95), Inches(2.2), Inches(1.5), "React SPA", ["22 pages", "28 components", "6 hooks", "2 stores"], PRIMARY)
card(slide, Inches(3.2), Inches(1.95), Inches(2.2), Inches(1.5), "Mock Layer", ["Axios interceptors", "30+ routes", "200ms delay", "Toggle USE_MOCK"], SECONDARY)
card(slide, Inches(5.6), Inches(1.95), Inches(2.2), Inches(1.5), "State Mgmt", ["Zustand stores", "React Query cache", "localStorage", "sessionStorage"], RGBColor(0x38, 0xBD, 0xF8))
card(slide, Inches(8.0), Inches(1.95), Inches(2.2), Inches(1.5), "Routing", ["React Router v7", "Lazy-loaded pages", "Role-based layouts", "Auth guards"], RGBColor(0xA7, 0x8B, 0xFA))

# Arrows
add_text(slide, Inches(1), Inches(3.55), Inches(11), Inches(0.4), "  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v", size=14, color=GRAY, align=PP_ALIGN.CENTER)

# API layer
add_text(slide, Inches(0.8), Inches(3.9), Inches(11), Inches(0.5), "API LAYER", size=14, color=SECONDARY, bold=True)
card(slide, Inches(0.8), Inches(4.35), Inches(3.5), Inches(1.3), "REST API", ["30+ endpoints", "JWT auth", "Pagination", "Filtering"], PRIMARY)
card(slide, Inches(4.5), Inches(4.35), Inches(3.5), Inches(1.3), "WebSocket API", ["Order tracking", "Chat messaging", "Notifications", "Channels + Redis"], SECONDARY)
card(slide, Inches(8.2), Inches(4.35), Inches(3.5), Inches(1.3), "Nginx Proxy", [":80 -> frontend", "/api/ -> backend", "/ws/ -> WebSocket", "Static caching"], RGBColor(0x38, 0xBD, 0xF8))

# Arrows
add_text(slide, Inches(1), Inches(5.75), Inches(11), Inches(0.4), "  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v  v", size=14, color=GRAY, align=PP_ALIGN.CENTER)

# Data layer
add_text(slide, Inches(0.8), Inches(6.1), Inches(11), Inches(0.5), "DATA LAYER", size=14, color=SECONDARY, bold=True)
card(slide, Inches(0.8), Inches(6.55), Inches(2.5), Inches(0.7), "PostgreSQL + PostGIS", [], PRIMARY)
card(slide, Inches(3.5), Inches(6.55), Inches(2.5), Inches(0.7), "Redis Cache + Broker", [], SECONDARY)
card(slide, Inches(6.2), Inches(6.55), Inches(2.5), Inches(0.7), "Celery Workers", [], RGBColor(0xA7, 0x8B, 0xFA))
card(slide, Inches(8.9), Inches(6.55), Inches(2.5), Inches(0.7), "S3/Cloudinary Files", [], RGBColor(0x38, 0xBD, 0xF8))

# ========== SLIDE 6: Mock Data System ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "5. MVP Mock Data System", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

add_text(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(0.8),
    "The MVP runs entirely client-side with a mock API layer. When USE_MOCK = true, every axios request is intercepted, "
    "matched to a route pattern, and resolved with realistic fake data after a 200ms simulated delay.",
    size=16, color=LIGHT)

card(slide, Inches(0.8), Inches(2.5), Inches(3.7), Inches(4.7), "How It Works", [
    "1. Page calls api.get('/restaurants/')",
    "2. Request interceptor fires",
    "3. matchRoute('GET', '/restaurants/') finds match",
    "4. Returns mockRestaurants after 200ms",
    "5. Response interceptor resolves promise",
    "6. React Query caches the response",
    "7. Page renders restaurant cards",
    "",
    "Mutations (POST/PATCH) also intercepted",
    "and return mock responses.",
], PRIMARY)

card(slide, Inches(4.8), Inches(2.5), Inches(3.7), Inches(4.7), "Mock Data Included", [
    "6 restaurants with Unsplash images",
    "10 menu items (starters to desserts)",
    "3 orders in different statuses",
    "5 notifications (read/unread)",
    "3 chat rooms with messages",
    "3 favorite restaurants",
    "3 reviews with ratings",
    "2 support tickets + 6 FAQs",
    "Wallet with 5 transactions",
    "All 4 dashboard stat types",
    "3 rider delivery requests",
    "3 admin pending verifications",
], SECONDARY)

card(slide, Inches(8.8), Inches(2.5), Inches(3.7), Inches(4.7), "Toggle Mock Mode", [
    "In src/lib/axios.ts:",
    "",
    "const USE_MOCK = true",
    "  // -> All API calls use mock data",
    "",
    "const USE_MOCK = false",
    "  // -> All API calls hit real backend",
    "",
    "No changes needed in pages.",
    "Mock layer is fully transparent.",
    "",
    "To connect real backend:",
    "1. Set USE_MOCK = false",
    "2. Start PostgreSQL + Redis",
    "3. Run backend migrations",
    "4. Start Django server",
], RGBColor(0x38, 0xBD, 0xF8))

# ========== SLIDE 7: User Flow ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "6. Customer Order Flow (Step by Step)", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

flow_steps = [
    ("1", "Landing Page", "User opens app, sees hero section\nwith features and CTA"),
    ("2", "Browse", "Search/filter restaurants by\ncuisine, rating, distance, halal"),
    ("3", "Restaurant", "View menu, read reviews,\nsee delivery time and rating"),
    ("4", "Cart", "Add items, adjust quantities,\nsee subtotal in real-time"),
    ("5", "Checkout", "Select address, payment method,\ndelivery type, place order"),
    ("6", "Tracking", "Real-time map tracking,\nstatus updates, ETA countdown"),
    ("7", "Delivery", "Rider picks up, delivers,\nuser receives food"),
    ("8", "Review", "Rate restaurant, write review,\nearn loyalty points"),
]

for i, (num, title, desc) in enumerate(flow_steps):
    x = Inches(0.5) + Inches(i * 1.6)
    shape = add_shape(slide, x, Inches(1.6), Inches(1.4), Inches(4.0), CARD_BG)
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.45), Inches(1.8), Inches(0.5), Inches(0.5))
    circle.fill.solid()
    circle.fill.fore_color.rgb = PRIMARY
    circle.line.fill.background()
    tf = circle.text_frame
    tf.paragraphs[0].text = num
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_text(slide, x + Inches(0.1), Inches(2.5), Inches(1.2), Inches(0.4), title, size=13, color=PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + Inches(0.1), Inches(2.9), Inches(1.2), Inches(1.5), desc, size=11, color=GRAY, align=PP_ALIGN.CENTER)

    if i < len(flow_steps) - 1:
        arrow = add_text(slide, x + Inches(1.35), Inches(2.1), Inches(0.3), Inches(0.4), ">", size=20, color=SECONDARY, bold=True, align=PP_ALIGN.CENTER)

# Key features at bottom
add_text(slide, Inches(0.8), Inches(5.9), Inches(11), Inches(0.5), "Key Features at Every Step", size=18, color=SECONDARY, bold=True)
features = [
    "JWT Authentication", "Multi-language (EN/AR/FR)", "RTL Support",
    "Real-time WebSocket Updates", "GPS Location Services", "Push Notifications",
    "Loyalty Points System", "Referral Program",
]
for i, feat in enumerate(features):
    col = i % 4
    row = i // 4
    x = Inches(0.8) + Inches(col * 3.1)
    y = Inches(6.4) + Inches(row * 0.45)
    add_text(slide, x, y, Inches(3.0), Inches(0.4), f"  {feat}", size=13, color=LIGHT)

# ========== SLIDE 8: Backend Structure ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "7. Backend App Structure (23 Django Apps)", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

app_groups = [
    ("Auth & Users", ["users", "authentication", "sessions"], PRIMARY),
    ("Core Business", ["restaurants", "menu", "orders"], SECONDARY),
    ("Delivery", ["riders", "delivery"], RGBColor(0x38, 0xBD, 0xF8)),
    ("Payments", ["payments", "wallets"], RGBColor(0xA7, 0x8B, 0xFA)),
    ("Engagement", ["reviews", "coupons", "referrals", "loyalty"], RGBColor(0xF4, 0x72, 0xB6)),
    ("Communication", ["notifications", "chat", "support"], RGBColor(0xFB, 0xBF, 0x24)),
    ("Content & Config", ["cms", "content", "settings", "analytics", "audit", "locations"], GRAY),
]

y_offset = Inches(1.6)
for group_name, apps, color in app_groups:
    card_shape = add_shape(slide, Inches(0.8), y_offset, Inches(11.7), Inches(0.7), CARD_BG)
    add_text(slide, Inches(1.0), y_offset + Inches(0.1), Inches(2.5), Inches(0.5), group_name, size=15, color=color, bold=True)
    apps_text = "  |  ".join(apps)
    add_text(slide, Inches(3.5), y_offset + Inches(0.1), Inches(8.8), Inches(0.5), apps_text, size=13, color=LIGHT)
    y_offset += Inches(0.78)

add_text(slide, Inches(0.8), y_offset + Inches(0.3), Inches(11), Inches(0.5),
    "Each app contains: models.py, views.py, urls.py, serializers.py, filters.py, permissions.py, apps.py, admin.py",
    size=13, color=GRAY)

# ========== SLIDE 9: Frontend Structure ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(0.8), Inches(0.4), Inches(11), Inches(0.8), "8. Frontend File Structure", size=36, color=PRIMARY, bold=True)
add_shape(slide, Inches(0.8), Inches(1.15), Inches(3), Inches(0.04), PRIMARY)

card(slide, Inches(0.8), Inches(1.5), Inches(3.7), Inches(5.5), "Pages (22)", [
    "landing.tsx", "auth/login.tsx", "auth/register.tsx",
    "auth/verify-otp.tsx", "browse.tsx", "restaurant-detail.tsx",
    "cart.tsx", "checkout.tsx", "order-tracking.tsx",
    "orders.tsx", "dashboard.tsx", "restaurant-dashboard.tsx",
    "rider-dashboard.tsx", "admin-dashboard.tsx", "profile.tsx",
    "wallet.tsx", "notifications.tsx", "chat.tsx",
    "favorites.tsx", "support.tsx", "settings.tsx", "reviews.tsx",
], PRIMARY)

card(slide, Inches(4.8), Inches(1.5), Inches(3.7), Inches(2.5), "Components (28)", [
    "ui/ - 14 shadcn primitives",
    "  button, card, input, tabs, toast...",
    "layouts/ - 3 layout wrappers",
    "  app, auth, dashboard",
    "features/ - 11 domain components",
    "  navbar, restaurant-card, map...",
], SECONDARY)

card(slide, Inches(4.8), Inches(4.2), Inches(3.7), Inches(2.8), "Hooks (6) & Stores (2)", [
    "use-auth.ts - login/register/me",
    "use-cart.ts - cart operations",
    "use-orders.ts - order CRUD",
    "use-location.ts - GPS services",
    "use-maps.ts - map utilities",
    "use-socket.ts - WebSocket",
    "---",
    "auth-store.ts - Zustand auth",
    "cart-store.ts - Zustand cart (persisted)",
], RGBColor(0x38, 0xBD, 0xF8))

card(slide, Inches(8.8), Inches(1.5), Inches(3.7), Inches(5.5), "Config & Utils", [
    "lib/axios.ts - API client + mock layer",
    "lib/utils.ts - cn(), formatCurrency()",
    "lib/mock-data.ts - all mock data",
    "i18n/config.ts - EN/AR/FR",
    "router.ts - 22 lazy routes",
    "---",
    "Build & Config:",
    "vite.config.ts - proxy, aliases",
    "tailwind.config.ts - theme tokens",
    "tsconfig.json - path aliases",
    "postcss.config.cjs",
], GRAY)

# ========== SLIDE 10: Summary ==========
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide)
add_text(slide, Inches(1), Inches(1.0), Inches(11), Inches(1.0), "Summary", size=44, color=PRIMARY, bold=True, align=PP_ALIGN.CENTER)
add_shape(slide, Inches(5.5), Inches(2.0), Inches(2.3), Inches(0.05), PRIMARY)

stats = [
    ("23", "Django Apps"),
    ("22", "React Pages"),
    ("30+", "API Endpoints"),
    ("6", "User Roles"),
    ("28", "Components"),
    ("3", "Languages"),
]

for i, (num, label) in enumerate(stats):
    col = i % 3
    row = i // 3
    x = Inches(1.5) + Inches(col * 3.5)
    y = Inches(2.5) + Inches(row * 1.8)
    add_text(slide, x, y, Inches(3.0), Inches(1.0), num, size=48, color=PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x, y + Inches(0.9), Inches(3.0), Inches(0.5), label, size=18, color=GRAY, align=PP_ALIGN.CENTER)

add_text(slide, Inches(1), Inches(5.8), Inches(11), Inches(0.8),
    "The MVP mock layer lets you demo every feature without a backend.\n"
    "Set USE_MOCK = false and run the full Docker stack to go production-ready.",
    size=17, color=LIGHT, align=PP_ALIGN.CENTER)

output_path = r"C:\Users\pc\Desktop\HalalDelivery\HalalDelivery_MVP_Guide.pptx"
prs.save(output_path)
print(f"Saved to {output_path}")
