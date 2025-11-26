/**
 * API Client Service
 * 统一的API客户端服务
 */

import axios from 'axios'
import { getGlobalToast } from '@/composables/useToast'

// 创建axios实例
// 规范化 baseURL，去掉尾部 / 和末尾 /api，避免与各服务里的 /api 前缀重复
const RAW_BASE_URL = process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000'
const NORMALIZED_BASE_URL = RAW_BASE_URL.replace(/\/$/, '').replace(/\/api$/, '')

const apiClient = axios.create({
  baseURL: NORMALIZED_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    // 添加认证token
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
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

    const data = error.response?.data || {}
    if (error.response?.status === 401) {
      // 清除token并重定向到登录页
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
      show('Authentication expired. Please log in again.', 'warning')
    } else if (error.response) {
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