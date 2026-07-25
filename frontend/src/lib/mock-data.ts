const mockUser = {
  id: 1,
  email: 'demo@halaldelivery.com',
  name: 'Fatima Tadesse',
  phone: '+1234567890',
  role: 'CUSTOMER',
  avatar: '',
  addresses: [
    { id: 1, label: 'Home', address: '123 Bole Rd, Addis Ababa' },
    { id: 2, label: 'Work', address: '456 Africa Ave, Addis Ababa' },
  ],
}

const mockRestaurants = [
  {
    id: 1,
    name: 'Addis Ababa Kitchen',
    image: 'https://images.unsplash.com/photo-1604329760661-e71dc83f8f26?w=400',
    cuisine: 'Ethiopian',
    rating: 4.8,
    reviewCount: 324,
    deliveryTime: 25,
    distance: 1.2,
    isHalal: true,
    description: 'Authentic Ethiopian cuisine with traditional recipes from the highlands. Our injera is made fresh daily from teff flour, and every wot is simmered to perfection with hand-ground spices.',
    address: '789 Bole Medhanealem, Addis Ababa',
  },
  {
    id: 2,
    name: 'Habesha 2000',
    image: 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400',
    cuisine: 'Ethiopian Traditional',
    rating: 4.6,
    reviewCount: 218,
    deliveryTime: 30,
    distance: 2.1,
    isHalal: true,
    description: 'Experience the rich flavors of Ethiopian tradition. From spicy kitfo to comforting shiro, every dish tells a story of Ethiopian heritage.',
    address: '321 Meskel Square, Addis Ababa',
  },
  {
    id: 3,
    name: 'Injera House',
    image: 'https://images.unsplash.com/photo-1512058564366-18510be2db19?w=400',
    cuisine: 'Ethiopian & Eritrean',
    rating: 4.7,
    reviewCount: 189,
    deliveryTime: 20,
    distance: 0.8,
    isHalal: true,
    description: 'The best injera in town, soft and spongy with the perfect tang. Pair it with our signature doro wot or misir wot for an unforgettable meal.',
    address: '567 Piassa, Addis Ababa',
  },
  {
    id: 4,
    name: 'Meskel Restaurant',
    image: 'https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=400',
    cuisine: 'Ethiopian Fine Dining',
    rating: 4.5,
    reviewCount: 156,
    deliveryTime: 35,
    distance: 3.4,
    isHalal: true,
    description: 'Elevated Ethiopian dining with a modern twist. Our chef combines traditional flavors with contemporary presentation for a unique culinary experience.',
    address: '890 Kazanchis, Addis Ababa',
  },
  {
    id: 5,
    name: 'Yod Abyssinia',
    image: 'https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=400',
    cuisine: 'Ethiopian Cultural',
    rating: 4.4,
    reviewCount: 98,
    deliveryTime: 40,
    distance: 4.2,
    isHalal: true,
    description: 'Cultural Ethiopian dining experience with live music and traditional coffee ceremony. Taste the authentic flavors of Ethiopia in a warm atmosphere.',
    address: '432 Old Airport Rd, Addis Ababa',
  },
  {
    id: 6,
    name: 'Abyssinia Cafe',
    image: 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400',
    cuisine: 'Ethiopian Coffee & Snacks',
    rating: 4.9,
    reviewCount: 412,
    deliveryTime: 15,
    distance: 0.5,
    isHalal: true,
    description: 'Ethiopian coffee at its finest, roasted and brewed using the traditional jebena ceremony. Light meals and pastries to accompany your buna.',
    address: '111 Entoto Ave, Addis Ababa',
  },
]

const mockMenuItems = [
  { id: 1, name: 'Doro Wot', description: 'Spicy chicken stew slow-cooked with berbere spice, served on injera', price: 14.99, image: '', category: 'Wot', isHalal: true, popular: true },
  { id: 2, name: 'Kitfo', description: 'Ethiopian steak tartare seasoned with mitmita spice and kibbeh butter, served with ayib and gomen', price: 18.99, image: '', category: 'Kitfo', isHalal: true, popular: true },
  { id: 3, name: 'Misir Wot', description: 'Red lentil stew simmered in berbere and onion sauce, vegan and hearty', price: 9.99, image: '', category: 'Wot', isHalal: true, popular: false },
  { id: 4, name: 'Beyaynetu', description: 'Traditional vegetarian platter with 8 different dishes on injera', price: 12.99, image: '', category: 'Platters', isHalal: true, popular: true },
  { id: 5, name: 'Tibs', description: 'Sautéed beef cubes with rosemary, jalapeño, and onion', price: 16.99, image: '', category: 'Tibs', isHalal: true, popular: true },
  { id: 6, name: 'Shiro Wot', description: 'Creamy chickpea flour stew with garlic, ginger, and berbere', price: 8.99, image: '', category: 'Wot', isHalal: true, popular: false },
  { id: 7, name: 'Gomen', description: 'Collard greens sautéed with garlic and ginger', price: 5.99, image: '', category: 'Sides', isHalal: true, popular: false },
  { id: 8, name: 'Azifa', description: 'Green lentil salad with mustard, lemon, and green chili', price: 7.99, image: '', category: 'Salads', isHalal: true, popular: false },
  { id: 9, name: 'Fasolia', description: 'String beans and carrots sautéed with garlic and onion', price: 6.99, image: '', category: 'Sides', isHalal: true, popular: false },
  { id: 10, name: 'Key Sir', description: 'Cabbage, carrots, and potatoes sautéed with turmeric and garlic', price: 7.49, image: '', category: 'Sides', isHalal: true, popular: false },
  { id: 11, name: 'Dinich Wot', description: 'Potato stew with berbere spice and onion', price: 8.49, image: '', category: 'Wot', isHalal: true, popular: false },
  { id: 12, name: 'Zilzil Tibs', description: 'Strips of tender beef sautéed with peppers, onions, and rosemary', price: 19.99, image: '', category: 'Tibs', isHalal: true, popular: true },
  { id: 13, name: 'Awaze Tibs', description: 'Spicy tibs marinated in awaze chili paste', price: 17.99, image: '', category: 'Tibs', isHalal: true, popular: true },
  { id: 14, name: 'Tegabino', description: 'Melted cheese dish with berbere and butter, served with injera', price: 11.99, image: '', category: 'Special', isHalal: true, popular: false },
  { id: 15, name: 'Buticha', description: 'Chickpea puree with lemon juice and spices, served cold', price: 6.49, image: '', category: 'Starters', isHalal: true, popular: false },
  { id: 16, name: 'Ethiopian Coffee', description: 'Freshly roasted and brewed jebena coffee, traditional ceremony style', price: 3.99, image: '', category: 'Drinks', isHalal: true, popular: true },
  { id: 17, name: 'Tej', description: 'Ethiopian honey wine, sweet and fragrant', price: 8.99, image: '', category: 'Drinks', isHalal: true, popular: false },
  { id: 18, name: 'Tella', description: 'Traditional Ethiopian beer brewed with teff and gesho', price: 4.99, image: '', category: 'Drinks', isHalal: true, popular: false },
  { id: 19, name: 'Ambo', description: 'Ethiopian sparkling mineral water', price: 1.99, image: '', category: 'Drinks', isHalal: true, popular: false },
  { id: 20, name: 'Kifto', description: 'Lean minced beef seasoned with mitmita, served raw or lightly cooked with injera', price: 17.99, image: '', category: 'Kitfo', isHalal: true, popular: true },
]

const mockOrders = [
  {
    id: 1001,
    restaurant: { id: 1, name: 'Addis Ababa Kitchen', image: 'https://images.unsplash.com/photo-1604329760661-e71dc83f8f26?w=200' },
    status: 'delivered',
    total: 32.97,
    createdAt: new Date(Date.now() - 86400000).toISOString(),
    estimatedDelivery: '30 min',
    items: [
      { name: 'Doro Wot', quantity: 1, price: 14.99 },
      { name: 'Misir Wot', quantity: 1, price: 9.99 },
      { name: 'Ethiopian Coffee', quantity: 1, price: 3.99 },
    ],
  },
  {
    id: 1002,
    restaurant: { id: 3, name: 'Injera House', image: 'https://images.unsplash.com/photo-1512058564366-18510be2db19?w=200' },
    status: 'preparing',
    total: 24.98,
    createdAt: new Date(Date.now() - 1800000).toISOString(),
    estimatedDelivery: '20 min',
    items: [
      { name: 'Kitfo', quantity: 1, price: 18.99 },
      { name: 'Tella', quantity: 1, price: 4.99 },
    ],
  },
  {
    id: 1003,
    restaurant: { id: 2, name: 'Habesha 2000', image: 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=200' },
    status: 'confirmed',
    total: 41.97,
    createdAt: new Date(Date.now() - 3600000).toISOString(),
    estimatedDelivery: '35 min',
    items: [
      { name: 'Beyaynetu', quantity: 2, price: 12.99 },
      { name: 'Zilzil Tibs', quantity: 1, price: 19.99 },
    ],
  },
]

const mockNotifications = [
  { id: 1, title: 'Order Confirmed', message: 'Your order #1002 from Injera House has been confirmed and is being prepared.', read: false, created_at: new Date(Date.now() - 600000).toISOString(), link: '/order/1002' },
  { id: 2, title: 'Delivery on the way!', message: 'Rider Abebe is picking up your order from Addis Ababa Kitchen.', read: false, created_at: new Date(Date.now() - 3600000).toISOString(), link: '/order/1001' },
  { id: 3, title: 'Order Delivered', message: 'Your order #1001 has been delivered. Enjoy your meal!', read: true, created_at: new Date(Date.now() - 86400000).toISOString(), link: '/order/1001' },
  { id: 4, title: 'New Promotion', message: 'Get 20% off your next order with code HABESHA20. Valid for this week only!', read: true, created_at: new Date(Date.now() - 172800000).toISOString() },
  { id: 5, title: 'Rate Your Experience', message: 'How was your order from Addis Ababa Kitchen? Leave a review and earn loyalty points.', read: true, created_at: new Date(Date.now() - 259200000).toISOString(), link: '/reviews' },
]

const mockChatRooms = [
  { id: 1, name: 'Addis Ababa Kitchen', type: 'restaurant', lastMessage: 'Your injera is being prepared fresh!', unread: 2 },
  { id: 2, name: 'Customer Support', type: 'support', lastMessage: 'How can we help you today?', unread: 0 },
  { id: 3, name: 'Injera House', type: 'restaurant', lastMessage: 'Thank you for your order!', unread: 0 },
]

const mockMessages = [
  { id: 1, sender: 2, content: 'Hello! Welcome to Addis Ababa Kitchen. How can I help you?', createdAt: new Date(Date.now() - 600000).toISOString(), senderName: 'Addis Ababa Kitchen', senderAvatar: '' },
  { id: 2, sender: 1, content: 'Hi! I wanted to check on my order status.', createdAt: new Date(Date.now() - 540000).toISOString(), senderName: 'Fatima Tadesse', senderAvatar: '' },
  { id: 3, sender: 2, content: 'Your injera is being prepared fresh!', createdAt: new Date(Date.now() - 480000).toISOString(), senderName: 'Addis Ababa Kitchen', senderAvatar: '' },
]

const mockFavorites = [
  { id: 1, name: 'Addis Ababa Kitchen', image: 'https://images.unsplash.com/photo-1604329760661-e71dc83f8f26?w=400', cuisine: 'Ethiopian', rating: 4.8, deliveryTime: 25 },
  { id: 3, name: 'Injera House', image: 'https://images.unsplash.com/photo-1512058564366-18510be2db19?w=400', cuisine: 'Ethiopian & Eritrean', rating: 4.7, deliveryTime: 20 },
  { id: 6, name: 'Abyssinia Cafe', image: 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400', cuisine: 'Ethiopian Coffee & Snacks', rating: 4.9, deliveryTime: 15 },
]

const mockReviews = [
  { id: 1, rating: 5, comment: 'Best doro wot in Addis! The berbere was perfectly balanced and the injera was soft and spongy. A truly authentic experience.', user: { name: 'Fatima Tadesse' }, createdAt: new Date(Date.now() - 86400000).toISOString() },
  { id: 2, rating: 4, comment: 'The kitfo was amazing and the ayib cheese was fresh. Delivery was quick. Will order again!', user: { name: 'Tigist Mekonnen' }, createdAt: new Date(Date.now() - 172800000).toISOString() },
  { id: 3, rating: 5, comment: 'Beyaynetu platter is incredible - so many flavors and textures. The shiro was the best I have ever had.', user: { name: 'Yonas Mulugeta' }, createdAt: new Date(Date.now() - 259200000).toISOString() },
]

const mockTickets = [
  { id: 1, subject: 'Late Delivery', status: 'resolved', priority: 'medium', createdAt: new Date(Date.now() - 604800000).toISOString() },
  { id: 2, subject: 'Wrong Item Received', status: 'in_progress', priority: 'high', createdAt: new Date(Date.now() - 259200000).toISOString() },
]

const mockFaqs = [
  { id: 1, question: 'How do I track my order?', answer: 'You can track your order in real-time by going to the Orders section and clicking on your active order. The map will show the rider\'s current location.', category: 'Orders' },
  { id: 2, question: 'What payment methods are accepted?', answer: 'We accept credit/debit cards, mobile money (Telebirr, CBE Birr), digital wallets, and cash on delivery.', category: 'Payments' },
  { id: 3, question: 'How do I become a restaurant partner?', answer: 'Visit our website and click on "Partner with Us". Fill out the application form and our team will review it within 48 hours.', category: 'Partners' },
  { id: 4, question: 'Can I schedule an order for later?', answer: 'Yes! You can schedule orders up to 7 days in advance. Just select your preferred delivery time during checkout.', category: 'Orders' },
  { id: 5, question: 'What is the refund policy?', answer: 'If your order has issues, you can request a refund within 24 hours of delivery. Go to the order details and click "Report Issue".', category: 'Payments' },
  { id: 6, question: 'How do I change my delivery address?', answer: 'Go to Profile > Saved Addresses to add, edit, or remove delivery addresses.', category: 'Account' },
]

const mockWallet = {
  balance: 47.50,
  total_spent: 234.99,
  total_topups: 300.00,
  rewards: 15.00,
}

const mockTransactions = [
  { id: 1, amount: -32.97, type: 'debit', description: 'Order #1001 - Addis Ababa Kitchen', createdAt: new Date(Date.now() - 86400000).toISOString(), status: 'completed' },
  { id: 2, amount: 50.00, type: 'credit', description: 'Wallet Top-up', createdAt: new Date(Date.now() - 172800000).toISOString(), status: 'completed' },
  { id: 3, amount: -24.98, type: 'debit', description: 'Order #1000 - Injera House', createdAt: new Date(Date.now() - 345600000).toISOString(), status: 'completed' },
  { id: 4, amount: 100.00, type: 'credit', description: 'Wallet Top-up', createdAt: new Date(Date.now() - 604800000).toISOString(), status: 'completed' },
  { id: 5, amount: 15.00, type: 'credit', description: 'Referral Bonus', createdAt: new Date(Date.now() - 864000000).toISOString(), status: 'completed' },
]

const mockSettings = {
  language: 'en',
  notifications_enabled: true,
}

const mockDashboardStats = {
  totalOrders: 23,
  totalSpent: 456.78,
  favoriteRestaurants: 6,
  reviewsWritten: 12,
}

const mockRestaurantDashboardStats = {
  todayOrders: 47,
  todayRevenue: 892.50,
  averageRating: 4.7,
  preparationTime: 18,
}

const mockMenuDashboardItems = [
  { id: 1, name: 'Doro Wot', price: 14.99, orders: 156, rating: 4.8 },
  { id: 2, name: 'Kitfo', price: 18.99, orders: 98, rating: 4.7 },
  { id: 5, name: 'Tibs', price: 16.99, orders: 67, rating: 4.9 },
  { id: 4, name: 'Beyaynetu', price: 12.99, orders: 203, rating: 4.6 },
  { id: 9, name: 'Shiro Wot', price: 8.99, orders: 134, rating: 4.8 },
]

const mockRiderStats = {
  today_earnings: 85.50,
  deliveries_today: 12,
  weekly_earnings: 425.00,
}

const mockDeliveryRequests = [
  { id: 1, orderId: 1004, restaurant: { name: 'Addis Ababa Kitchen', address: '789 Bole Medhanealem' }, customer: { name: 'Sara Ahmed', address: '321 Atlas Hotel St' }, distance: 2.3, earnings: 7.50, status: 'pending', createdAt: new Date(Date.now() - 60000).toISOString() },
  { id: 2, orderId: 1005, restaurant: { name: 'Habesha 2000', address: '321 Meskel Square' }, customer: { name: 'Haile Mariam', address: '555 Churchill Ave' }, distance: 3.1, earnings: 9.20, status: 'pending', createdAt: new Date(Date.now() - 120000).toISOString() },
  { id: 3, orderId: 1006, restaurant: { name: 'Injera House', address: '567 Piassa' }, customer: { name: 'Rahel Gebremedhin', address: '777 Lideta' }, distance: 1.8, earnings: 6.00, status: 'pending', createdAt: new Date(Date.now() - 180000).toISOString() },
]

const mockAdminStats = {
  totalUsers: 12453,
  totalRestaurants: 342,
  totalOrders: 89234,
  totalRevenue: 1245678.90,
  pendingVerifications: 15,
}

const mockPendingRestaurants = [
  { id: 101, name: 'Dire Dawa Kitchen', owner_name: 'Abebe Bikila', submitted_at: new Date(Date.now() - 172800000).toISOString() },
  { id: 102, name: 'Lalibela Cafe', owner_name: 'Meskerem Assegued', submitted_at: new Date(Date.now() - 259200000).toISOString() },
  { id: 103, name: 'Harar Spice', owner_name: 'Dawit Kebede', submitted_at: new Date(Date.now() - 345600000).toISOString() },
]

const mockTracking = {
  id: 1002,
  status: 'preparing' as const,
  estimated_arrival: '15 min',
  distance_remaining: '1.2 km',
  rider_latitude: 9.0054,
  rider_longitude: 38.7636,
  restaurant_latitude: 9.0064,
  restaurant_longitude: 38.7626,
  restaurant_name: 'Injera House',
}

export {
  mockUser,
  mockRestaurants,
  mockMenuItems,
  mockOrders,
  mockNotifications,
  mockChatRooms,
  mockMessages,
  mockFavorites,
  mockReviews,
  mockTickets,
  mockFaqs,
  mockWallet,
  mockTransactions,
  mockSettings,
  mockDashboardStats,
  mockRestaurantDashboardStats,
  mockMenuDashboardItems,
  mockRiderStats,
  mockDeliveryRequests,
  mockAdminStats,
  mockPendingRestaurants,
  mockTracking,
}
