import axios from 'axios'
import { useErrorHandling } from '@/composables/useErrorHandling'
import { useLoadingState } from '@/composables/useLoadingState'
import { getGlobalToast } from '@/composables/useToast'

// API Configuration
// 规范化 baseURL，避免外部传入已带有 /api 时与下方 url 再次拼接导致 /api/api
const RAW_BASE_URL = process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000'
const NORMALIZED_BASE_URL = RAW_BASE_URL.replace(/\/$/, '').replace(/\/api$/, '')

const API_CONFIG = {
  baseURL: NORMALIZED_BASE_URL,
  timeout: 30000, // 30 seconds
  retryAttempts: 3,
  retryDelay: 1000, // 1 second base delay
  cacheTimeout: 5 * 60 * 1000, // 5 minutes
}

// Create axios instance with enhanced configuration
const axiosInstance = axios.create({
  baseURL: API_CONFIG.baseURL,
  timeout: API_CONFIG.timeout,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-Requested-With': 'XMLHttpRequest',
  }
})

// Token management utilities
class TokenManager {
  static getAccessToken() {
    return localStorage.getItem('access_token')
  }

  static getRefreshToken() {
    return localStorage.getItem('refresh_token')
  }

  static setTokens(accessToken, refreshToken) {
    localStorage.setItem('access_token', accessToken)
    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken)
    }
  }

  static clearTokens() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  static isTokenExpired(token) {
    if (!token) return true

    try {
      // Robust base64url decoding with padding fix
      const base64Url = token.split('.')[1]
      if (!base64Url) return true

      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
      const padded = base64 + '==='.slice((base64.length + 3) % 4)
      const jsonPayload = decodeURIComponent(
        atob(padded)
          .split('')
          .map(c => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      )
      const payload = JSON.parse(jsonPayload)
      const currentTime = Date.now() / 1000
      if (typeof payload.exp !== 'number') return true
      return payload.exp < currentTime
    } catch (error) {
      return true
    }
  }

  static async refreshAccessToken() {
    const refreshToken = this.getRefreshToken()
    if (!refreshToken || this.isTokenExpired(refreshToken)) {
      throw new Error('No valid refresh token available')
    }

    try {
      const response = await axios.post(`${API_CONFIG.baseURL}/api/auth/refresh/`, {
        refresh: refreshToken
      })

      const { access, refresh } = response.data
      this.setTokens(access, refresh || refreshToken)
      return access
    } catch (error) {
      this.clearTokens()
      throw error
    }
  }
}

// Simplified request interceptor
axiosInstance.interceptors.request.use(
  (config) => {
    // Add request timestamp for tracking
    config.metadata = { startTime: Date.now() }

    // Attach JWT access token if available
    try {
      const accessToken = TokenManager.getAccessToken()
      if (accessToken && !TokenManager.isTokenExpired(accessToken)) {
        config.headers['Authorization'] = `Bearer ${accessToken}`
      }
    } catch (_) {
      // noop
    }

    // Add basic headers
    config.headers['X-Request-ID'] = `req_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`

    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Simplified response interceptor
axiosInstance.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const originalRequest = error.config || {}
    const toast = getGlobalToast()

    const showFriendlyToast = (msg, type = 'warning') => {
      if (originalRequest && originalRequest.suppressErrorToast) return
      try { toast[type](msg) } catch (_) {}
    }

    const translateMessage = (msg) => {
      if (!msg) return 'Request failed. Please try again later.'
      const s = String(msg)
      if (/Time conflicts/i.test(s)) return 'Selected time conflicts with existing reservations. Please choose another slot or device.'
      if (/Device not found/i.test(s)) return 'Device not found or has been removed.'
      if (/Device is not active/i.test(s)) return 'Device is not active and cannot be reserved.'
      if (/Selected venue is not active/i.test(s)) return 'Selected venue is not active.'
      if (/requires selecting a venue/i.test(s)) return 'This device requires selecting a venue first.'
      if (/Authentication failed/i.test(s)) return 'Authentication failed. Please check your credentials.'
      return s
    }

    const normalizeApiError = (err) => {
      const res = err.response
      const data = res?.data || {}
      let message = 'Request failed. Please try again later.'
      if (data?.field_errors) {
        const firstField = Object.keys(data.field_errors)[0]
        const firstMsg = Array.isArray(data.field_errors[firstField]) ? data.field_errors[firstField][0] : data.field_errors[firstField]
        message = `Please check the field: ${firstField} - ${firstMsg}`
      } else if (data?.details?.non_field_errors) {
        const first = Array.isArray(data.details.non_field_errors) ? data.details.non_field_errors[0] : data.details.non_field_errors
        message = first || message
      } else if (typeof data?.message === 'string' && data.message.trim()) {
        message = data.message
      } else if (res?.status === 500) {
        message = 'Internal server error. Please try again later.'
      } else if (res?.status === 404) {
        message = 'Resource not found or has been removed.'
      } else if (res?.status === 403) {
        message = 'You do not have permission to perform this action.'
      } else if (res?.status === 401) {
        message = 'Authentication expired. Please log in again.'
      }
      return { message: translateMessage(message) }
    }

    // If unauthorized, try to refresh token once and retry
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        const newAccess = await TokenManager.refreshAccessToken()
        if (newAccess) {
          originalRequest.headers = originalRequest.headers || {}
          originalRequest.headers['Authorization'] = `Bearer ${newAccess}`
          return axiosInstance(originalRequest)
        }
      } catch (e) {
        // Clear tokens and redirect to login
        TokenManager.clearTokens()
        if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }
    }

    // Friendly toast for other errors
    try {
      const { message } = normalizeApiError(error)
      showFriendlyToast(message, (error.response?.status >= 500) ? 'error' : 'warning')
    } catch (_) {}
    // Keep console log for debugging only
    console.debug('API Error:', error.response?.status, error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// Cache management
class CacheManager {
  constructor() {
    this.cache = new Map()
    this.cacheTimestamps = new Map()
  }

  set(key, data, ttl = API_CONFIG.cacheTimeout) {
    this.cache.set(key, data)
    this.cacheTimestamps.set(key, Date.now() + ttl)
  }

  get(key) {
    const timestamp = this.cacheTimestamps.get(key)
    if (!timestamp || Date.now() > timestamp) {
      this.cache.delete(key)
      this.cacheTimestamps.delete(key)
      return null
    }
    return this.cache.get(key)
  }

  delete(key) {
    this.cache.delete(key)
    this.cacheTimestamps.delete(key)
  }

  clear() {
    this.cache.clear()
    this.cacheTimestamps.clear()
  }

  invalidatePattern(pattern) {
    const regex = new RegExp(pattern)
    for (const key of this.cache.keys()) {
      if (regex.test(key)) {
        this.delete(key)
      }
    }
  }
}

const cacheManager = new CacheManager()

// Retry utility with exponential backoff
class RetryManager {
  static async executeWithRetry(operation, options = {}) {
    const {
      maxAttempts = API_CONFIG.retryAttempts,
      baseDelay = API_CONFIG.retryDelay,
      maxDelay = 30000,
      retryCondition = (error) => error.apiError?.retry === true
    } = options

    let lastError

    for (let attempt = 1; attempt <= maxAttempts; attempt++) {
      try {
        return await operation()
      } catch (error) {
        lastError = error

        if (attempt === maxAttempts || !retryCondition(error)) {
          throw error
        }

        const delay = Math.min(baseDelay * Math.pow(2, attempt - 1), maxDelay)
        await new Promise(resolve => setTimeout(resolve, delay))
      }
    }

    throw lastError
  }
}

// Base API class with common functionality
class BaseAPI {
  static async request(config, options = {}) {
    const {
      useCache = false,
      cacheKey = null,
      cacheTTL = API_CONFIG.cacheTimeout,
      retry = true,
      loadingKey = null
    } = options

    // Check cache for GET requests
    if (useCache && config.method === 'get' && cacheKey) {
      const cachedData = cacheManager.get(cacheKey)
      if (cachedData) {
        return cachedData
      }
    }

    const operation = async () => {
      const response = await axiosInstance(config)
      return response.data
    }

    let result
    if (retry) {
      result = await RetryManager.executeWithRetry(operation)
    } else {
      result = await operation()
    }

    // Cache successful GET responses
    if (useCache && config.method === 'get' && cacheKey) {
      cacheManager.set(cacheKey, result, cacheTTL)
    }

    // Invalidate related cache entries for mutations
    if (['post', 'put', 'patch', 'delete'].includes(config.method?.toLowerCase())) {
      const resourcePath = config.url.split('/').slice(0, -1).join('/')
      cacheManager.invalidatePattern(`^${resourcePath}`)
    }

    return result
  }
}

// Enhanced Device API
class DeviceAPI extends BaseAPI {
  static async getAll(params = {}) {
    const queryString = new URLSearchParams(params).toString()
    const cacheKey = `devices/list${queryString ? `?${queryString}` : ''}`

    return this.request({
      method: 'get',
      url: '/api/devices/',
      params
    }, {
      useCache: true,
      cacheKey,
      cacheTTL: 2 * 60 * 1000 // 2 minutes for device list
    })
  }

  static async getById(id) {
    return this.request({
      method: 'get',
      url: `/api/devices/${id}/`
    }, {
      useCache: true,
      cacheKey: `devices/${id}`,
      cacheTTL: 5 * 60 * 1000 // 5 minutes for device details
    })
  }

  static async getCategories() {
    return this.request({
      method: 'get',
      url: '/api/device-categories/'
    }, {
      useCache: true,
      cacheKey: 'devices/categories',
      cacheTTL: 30 * 60 * 1000 // 30 minutes for categories
    })
  }

  static async getLocations() {
    return this.request({
      method: 'get',
      url: '/api/locations/'
    }, {
      useCache: true,
      cacheKey: 'devices/locations',
      cacheTTL: 30 * 60 * 1000 // 30 minutes for locations
    })
  }

  static async checkAvailability(id, startTime, endTime) {
    return this.request({
      method: 'get',
      url: `/api/devices/${id}/availability/`,
      params: { start_date: startTime, end_date: endTime }
    }, {
      useCache: true,
      cacheKey: `devices/${id}/availability/${startTime}/${endTime}`,
      cacheTTL: 1 * 60 * 1000 // 1 minute for availability
    })
  }

  static async getUsageStatistics(id) {
    return this.request({
      method: 'get',
      url: `/api/devices/${id}/statistics/`
    }, {
      useCache: true,
      cacheKey: `devices/${id}/statistics`,
      cacheTTL: 10 * 60 * 1000 // 10 minutes for statistics
    })
  }

  static async search(query, filters = {}) {
    const params = { q: query, ...filters }
    const queryString = new URLSearchParams(params).toString()

    return this.request({
      method: 'get',
      url: '/api/devices/search/',
      params
    }, {
      useCache: true,
      cacheKey: `devices/search?${queryString}`,
      cacheTTL: 2 * 60 * 1000 // 2 minutes for search results
    })
  }
}

// Enhanced Reservation API
class ReservationAPI extends BaseAPI {
  static async getAll(params = {}) {
    const queryString = new URLSearchParams(params).toString()
    const cacheKey = `reservations/list${queryString ? `?${queryString}` : ''}`

    return this.request({
      method: 'get',
      url: '/api/reservations/',
      params
    }, {
      useCache: true,
      cacheKey,
      cacheTTL: 1 * 60 * 1000 // 1 minute for reservations
    })
  }

  static async getById(id) {
    return this.request({
      method: 'get',
      url: `/api/reservations/${id}/`
    }, {
      useCache: true,
      cacheKey: `reservations/${id}`,
      cacheTTL: 1 * 60 * 1000 // 1 minute for reservation details
    })
  }

  static async create(data) {
    return this.request({
      method: 'post',
      url: '/api/reservations/',
      data
    })
  }

  static async update(id, data) {
    return this.request({
      method: 'put',
      url: `/api/reservations/${id}/`,
      data
    })
  }

  static async cancel(id, reason = '') {
    return this.request({
      method: 'post',
      url: `/api/reservations/${id}/cancel/`,
      data: { reason }
    })
  }

  static async approve(id, notes = '') {
    return this.request({
      method: 'post',
      url: `/api/reservations/${id}/approve/`,
      data: { notes }
    })
  }

  static async reject(id, reason = '') {
    return this.request({
      method: 'post',
      url: `/api/reservations/${id}/reject/`,
      data: { reason }
    })
  }

  static async getCalendarView(startDate, endDate, deviceId = null) {
    const params = { start_date: startDate, end_date: endDate }
    if (deviceId) params.device_id = deviceId

    return this.request({
      method: 'get',
      url: '/api/reservations/calendar/',
      params
    }, {
      useCache: true,
      cacheKey: `reservations/calendar/${startDate}/${endDate}/${deviceId || 'all'}`,
      cacheTTL: 2 * 60 * 1000 // 2 minutes for calendar view
    })
  }

  static async getUserReservations(userId = null, status = null) {
    // Backend does not expose /api/reservations/user/; use /api/reservations/
    // Non-staff users automatically get their own reservations; optional filters apply
    const params = {}
    if (userId) params.user = userId === 'current' ? 'current' : userId
    if (status) params.status = status

    return this.request({
      method: 'get',
      url: '/api/reservations/',
      params
    }, {
      useCache: true,
      cacheKey: `reservations/list-user-${userId || 'current'}/${status || 'all'}`,
      cacheTTL: 1 * 60 * 1000 // 1 minute for user reservations
    })
  }
}

// Enhanced Feedback API
class FeedbackAPI extends BaseAPI {
  static async getAll(params = {}, options = {}) {
    const queryString = new URLSearchParams(params).toString()
    const cacheKey = `feedback/list${queryString ? `?${queryString}` : ''}`

    return this.request({
      method: 'get',
      url: '/api/feedback/',
      params
    }, {
      useCache: Object.prototype.hasOwnProperty.call(options, 'useCache') ? options.useCache : true,
      cacheKey,
      cacheTTL: options.cacheTTL || 2 * 60 * 1000,
      ...options
    })
  }

  static async getById(id) {
    return this.request({
      method: 'get',
      url: `/api/feedback/${id}/`
    }, {
      useCache: true,
      cacheKey: `feedback/${id}`,
      cacheTTL: 5 * 60 * 1000 // 5 minutes for feedback details
    })
  }

  static async create(data) {
    return this.request({
      method: 'post',
      url: '/api/feedback/',
      data
    })
  }

  static async update(id, data) {
    return this.request({
      method: 'put',
      url: `/api/feedback/${id}/`,
      data
    })
  }

  static async addResponse(id, response) {
    return this.request({
      method: 'post',
      url: `/api/feedback/${id}/respond/`,
      data: { response }
    })
  }

  static async respond(id, responseData) {
    return this.request({
      method: 'post',
      url: `/api/feedback/${id}/respond/`,
      data: responseData
    })
  }

  static async markAsRead(id) {
    return this.request({
      method: 'post',
      url: `/api/feedback/${id}/mark_read/`
    })
  }

  static async markAsUnread(id) {
    return this.request({
      method: 'post',
      url: `/api/feedback/${id}/mark_unread/`
    })
  }

  static async getUnreadCount() {
    return this.request({
      method: 'get',
      url: '/api/feedback/unread_count/'
    }, {
      useCache: true,
      cacheKey: 'feedback/unread-count',
      cacheTTL: 30 * 1000 // 30 seconds for unread count
    })
  }

  static async getCategories() {
    return this.request({
      method: 'get',
      url: '/api/feedback/categories/'
    }, {
      useCache: true,
      cacheKey: 'feedback/categories',
      cacheTTL: 30 * 60 * 1000 // 30 minutes for categories
    })
  }

  static async getStatistics() {
    return this.request({
      method: 'get',
      url: '/api/feedback/statistics/'
    }, {
      useCache: true,
      cacheKey: 'feedback/statistics',
      cacheTTL: 10 * 60 * 1000 // 10 minutes for statistics
    })
  }
}

// Enhanced Notification API
class NotificationAPI extends BaseAPI {
  static async getAll(params = {}) {
    const queryString = new URLSearchParams(params).toString()
    const cacheKey = `notifications/list${queryString ? `?${queryString}` : ''}`

    return this.request({
      method: 'get',
      url: '/api/notifications/',
      params
    }, {
      // Disable cache to ensure immediate visibility of new notifications
      useCache: false,
      cacheKey
    })
  }

  static async getUnreadCount() {
    return this.request({
      method: 'get',
      url: '/api/notifications/unread_count/'
    }, {
      useCache: true,
      cacheKey: 'notifications/unread-count',
      cacheTTL: 30 * 1000 // 30 seconds for unread count
    })
  }

  static async markAsRead(id) {
    return this.request({
      method: 'patch',
      url: `/api/notifications/${id}/`,
      data: { is_read: true }
    })
  }

  static async markAllAsRead() {
    return this.request({
      method: 'post',
      url: '/api/notifications/mark_all_read/'
    })
  }

  static async delete(id) {
    return this.request({
      method: 'delete',
      url: `/api/notifications/${id}/`
    })
  }

  static async getPreferences() {
    return this.request({
      method: 'get',
      url: '/api/notifications/preferences/'
    }, {
      useCache: true,
      cacheKey: 'notifications/preferences',
      cacheTTL: 10 * 60 * 1000 // 10 minutes for preferences
    })
  }

  static async updatePreferences(preferences) {
    return this.request({
      method: 'put',
      url: '/api/notifications/preferences/',
      data: preferences
    })
  }
}

// Monitoring/System Config API
class MonitoringAPI extends BaseAPI {
  static async getSystemConfig() {
    return this.request({
      method: 'get',
      url: '/api/monitoring/system_config/'
    }, {
      useCache: true,
      cacheKey: 'monitoring/system_config',
      cacheTTL: 60 * 1000
    })
  }

  static async setAutoApprove(enabled) {
    return this.request({
      method: 'post',
      url: '/api/monitoring/set_auto_approve/',
      data: { enabled: !!enabled }
    })
  }
}

// User API
class UserAPI extends BaseAPI {
  static async getProfile() {
    return this.request({
      method: 'get',
      url: '/api/users/profile/'
    }, {
      useCache: true,
      cacheKey: 'users/profile',
      cacheTTL: 5 * 60 * 1000 // 5 minutes for profile
    })
  }

  static async updateProfile(data) {
    return this.request({
      method: 'put',
      url: '/api/users/profile/',
      data
    })
  }

  static async changePassword(data) {
    return this.request({
      method: 'post',
      url: '/api/users/change-password/',
      data
    })
  }

  static async getActivityLog(params = {}) {
    return this.request({
      method: 'get',
      url: '/api/users/activity/',
      params
    }, {
      useCache: true,
      cacheKey: `users/activity/${JSON.stringify(params)}`,
      cacheTTL: 2 * 60 * 1000 // 2 minutes for activity log
    })
  }
}

// Authentication API
class AuthAPI extends BaseAPI {
  static async register(userData) {
    return this.request({
      method: 'post',
      url: '/api/auth/register/',
      data: userData
    }, { retry: false })
  }

  static async login(credentials) {
    return this.request({
      method: 'post',
      url: '/api/auth/login/',
      data: credentials
    }, { retry: false })
  }

  static async logout() {
    // Get refresh token to send for blacklisting
    const refreshToken = TokenManager.getRefreshToken()
    
    return this.request({
      method: 'post',
      url: '/api/auth/logout/',
      data: refreshToken ? { refresh_token: refreshToken } : {}
    }, { retry: false })
  }

  static async refreshToken(refreshToken) {
    return this.request({
      method: 'post',
      url: '/api/auth/refresh/',
      data: { refresh: refreshToken }
    }, { retry: false })
  }

  static async getCurrentUser() {
    return this.request({
      method: 'get',
      url: '/api/auth/user/'
    }, {
      useCache: true,
      cacheKey: 'auth/user',
      cacheTTL: 5 * 60 * 1000 // 5 minutes for current user
    })
  }

  static async resetPassword(email) {
    return this.request({
      method: 'post',
      url: '/api/auth/password-reset/',
      data: { email }
    }, { retry: false })
  }

  static async confirmPasswordReset(token, newPassword) {
    return this.request({
      method: 'post',
      url: '/api/auth/password-reset-confirm/',
      data: { token, new_password: newPassword }
    }, { retry: false })
  }

  static async verifyEmail(token) {
    return this.request({
      method: 'post',
      url: '/api/auth/verify-email/',
      data: { token }
    }, { retry: false })
  }

  static async resendVerificationEmail() {
    return this.request({
      method: 'post',
      url: '/api/auth/resend-verification/'
    }, { retry: false })
  }
}

// Export configured axios instance and API services
export default axiosInstance

export const api = {
  devices: DeviceAPI,
  reservations: ReservationAPI,
  feedback: FeedbackAPI,
  notifications: NotificationAPI,
  users: UserAPI,
  auth: AuthAPI,
  monitoring: MonitoringAPI
}

// Import and export new API services
export { deviceAPI } from './devices'
export { categoryAPI } from './categories'
export { locationAPI } from './locations'
export { venueAPI } from './venues'
export { enhancedReservationAPI } from './enhancedReservations'
export { computerRentalAPI } from './computerRentals'

// Export individual API classes for direct use
export {
  DeviceAPI,
  ReservationAPI,
  FeedbackAPI,
  NotificationAPI,
  UserAPI,
  AuthAPI,
  TokenManager,
  CacheManager,
  RetryManager
}