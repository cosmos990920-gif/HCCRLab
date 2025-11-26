/**
 * API Client - Axios instance with authentication and error handling
 */
import axios from 'axios'
import { getGlobalToast } from '@/composables/useToast'

// Create axios instance
// 规范化 baseURL，去掉尾部 / 和末尾 /api，避免与各服务里以 /api 开头的路径重复
const RAW_BASE_URL = process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000'
const NORMALIZED_BASE_URL = RAW_BASE_URL.replace(/\/$/, '').replace(/\/api$/, '')

export const apiClient = axios.create({
  baseURL: NORMALIZED_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  }
})

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    const toast = getGlobalToast()
    const cfg = error.config || {}
    const show = (msg, type = 'warning') => {
      if (cfg.suppressErrorToast) return
      try { toast[type](msg) } catch (_) {}
    }
    // Handle common errors
    if (error.response?.status === 401) {
      // Unauthorized - redirect to login
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
      show('Authentication expired. Please log in again.', 'warning')
    } else if (error.response) {
      const data = error.response.data || {}
      let msg = 'Request failed. Please try again later.'
      if (data.field_errors) {
        const k = Object.keys(data.field_errors)[0]
        const v = Array.isArray(data.field_errors[k]) ? data.field_errors[k][0] : data.field_errors[k]
        msg = `Please check the field: ${k} - ${v}`
      } else if (data.details?.non_field_errors) {
        const first = Array.isArray(data.details.non_field_errors) ? data.details.non_field_errors[0] : data.details.non_field_errors
        msg = first || msg
      } else if (typeof data.message === 'string' && data.message.trim()) {
        msg = data.message
      } else if (error.response.status === 404) {
        msg = 'Resource not found or has been removed.'
      } else if (error.response.status >= 500) {
        msg = 'Internal server error. Please try again later.'
      }
      show(msg, error.response.status >= 500 ? 'error' : 'warning')
    }
    
    return Promise.reject(error)
  }
)

export default apiClient