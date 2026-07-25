import axios from 'axios'
import {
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
} from './mock-data'

const USE_MOCK = true

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

function delay(ms = 200) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function matchRoute(method: string, url: string): { data: unknown; status?: number } | null {
  const m = method.toUpperCase()

  if (m === 'POST' && url.endsWith('/auth/login/')) return { data: { access: 'mock-access-token', refresh: 'mock-refresh-token' } }
  if (m === 'POST' && url.endsWith('/auth/register/')) return { data: { message: 'Registration successful' } }
  if (m === 'GET' && url.endsWith('/auth/me/')) return { data: mockUser }
  if (m === 'PATCH' && url.endsWith('/auth/me/')) return { data: mockUser }

  if (m === 'GET' && /\/restaurants\/\d+\/menu\//.test(url)) return { data: { results: mockMenuItems } }
  if (m === 'GET' && /\/restaurants\/\d+\/$/.test(url)) return { data: mockRestaurants[0] }
  if (m === 'GET' && url.includes('/restaurants/dashboard/stats')) return { data: mockRestaurantDashboardStats }
  if (m === 'GET' && url.includes('/restaurants/menu/items')) return { data: { results: mockMenuDashboardItems } }
  if (m === 'GET' && url.match(/\/restaurants\/?(\?|$)/)) return { data: { results: mockRestaurants } }

  if (m === 'GET' && /\/orders\/\d+\/$/.test(url)) return { data: mockOrders[1] }
  if (m === 'POST' && url.endsWith('/orders/')) return { data: { id: 1004 } }
  if (m === 'GET' && url.match(/\/orders\/?(\?|$)/)) return { data: { results: mockOrders } }

  if (m === 'GET' && url.endsWith('/dashboard/stats/')) return { data: mockDashboardStats }

  if (m === 'GET' && url.endsWith('/riders/stats/')) return { data: mockRiderStats }
  if (m === 'GET' && url.endsWith('/riders/delivery-requests/')) return { data: { results: mockDeliveryRequests } }

  if (m === 'GET' && url.endsWith('/admin/dashboard/stats/')) return { data: mockAdminStats }
  if (m === 'GET' && url.endsWith('/admin/restaurants/pending/')) return { data: { results: mockPendingRestaurants } }

  if (m === 'GET' && url.endsWith('/wallet/')) return { data: mockWallet }
  if (m === 'GET' && url.endsWith('/wallet/transactions/')) return { data: { results: mockTransactions } }
  if (m === 'POST' && url.endsWith('/wallet/top-up/')) return { data: { message: 'Top-up successful' } }

  if (m === 'POST' && /\/notifications\/\d+\/mark-read\//.test(url)) return { data: { message: 'Marked as read' } }
  if (m === 'POST' && url.endsWith('/notifications/mark-all-read/')) return { data: { message: 'All marked as read' } }
  if (m === 'GET' && url.match(/\/notifications\/?(\?|$)/)) return { data: { results: mockNotifications } }

  if (m === 'GET' && url.endsWith('/chat/rooms/')) return { data: { results: mockChatRooms } }
  if (m === 'GET' && /\/chat\/rooms\/\d+\/messages\//.test(url)) return { data: { results: mockMessages } }
  if (m === 'POST' && url.endsWith('/chat/messages/')) return { data: { id: Date.now(), sender: 1, content: 'Hello!', createdAt: new Date().toISOString(), senderName: 'Ahmed Hassan', senderAvatar: '' } }

  if (m === 'GET' && url.match(/\/favorites\/?(\?|$)/)) return { data: { results: mockFavorites } }

  if (m === 'POST' && url.endsWith('/support/tickets/')) return { data: { id: 3, subject: 'New Ticket', status: 'open', priority: 'low', createdAt: new Date().toISOString() } }
  if (m === 'GET' && url.endsWith('/support/tickets/')) return { data: { results: mockTickets } }
  if (m === 'GET' && url.endsWith('/support/faqs/')) return { data: { results: mockFaqs } }

  if (m === 'POST' && url.match(/\/reviews\/?(\?|$)/)) return { data: { id: 4, rating: 5, comment: 'Great!', user: { fullName: 'Ahmed Hassan' }, createdAt: new Date().toISOString() } }
  if (m === 'GET' && url.match(/\/reviews\/?(\?|$)/)) return { data: { results: mockReviews } }

  if (m === 'PATCH' && url.match(/\/settings\/?(\?|$)/)) return { data: mockSettings }
  if (m === 'GET' && url.match(/\/settings\/?(\?|$)/)) return { data: mockSettings }

  if (m === 'GET' && /\/orders\/\d+\/$/.test(url)) return { data: mockTracking }

  return null
}

if (USE_MOCK) {
  api.interceptors.request.use(async (config) => {
    const method = config.method || 'GET'
    const url = config.url || ''

    const fullUrl = url.startsWith('http') ? url : url

    const match = matchRoute(method, fullUrl)
    if (match) {
      await delay()
      const error = new Error('MOCK') as Error & { isAxiosError: boolean; response: { data: unknown; status: number } }
      error.isAxiosError = true
      error.response = { data: match.data, status: match.status || 200 }
      return Promise.reject(error)
    }

    return config
  })
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.message === 'MOCK' && error.response) {
      return error.response
    }

    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
