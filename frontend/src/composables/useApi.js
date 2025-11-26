import { ref, computed, reactive } from 'vue'
import { useErrorHandling } from './useErrorHandling'
import { useLoadingState, useMultipleLoadingStates } from './useLoadingState'
import { useToast } from './useToast'
import { useOfflineSync } from './useOfflineSync'
import { api } from '@/api/index.js'

/**
 * Enhanced API composable with integrated error handling, loading states, and offline support
 */
export function useApi() {
  const { handleError } = useErrorHandling()
  const { showToast, showApiError, showOperationFeedback } = useToast()
  const { 
    isOnline, 
    storeOfflineData, 
    getOfflineData, 
    createOfflineRequest 
  } = useOfflineSync()
  
  // Global loading states for different operations
  const { setLoading, getLoadingState, isAnyLoading } = useMultipleLoadingStates()
  
  // Request tracking
  const activeRequests = reactive(new Map())
  const requestHistory = ref([])
  
  /**
   * Execute API request with comprehensive error handling and loading states
   */
  const executeRequest = async (
    apiCall, 
    options = {}
  ) => {
    const {
      loadingKey = 'default',
      loadingMessage = 'Loading...',
      successMessage = null,
      errorMessage = 'Operation failed',
      showSuccessToast = false,
      showErrorToast = true,
      useOfflineCache = false,
      offlineCacheKey = null,
      offlineCacheTTL = 5 * 60 * 1000, // 5 minutes
      retryOnFailure = true,
      optimisticUpdate = null,
      onSuccess = null,
      onError = null,
      onFinally = null
    } = options

    const requestId = `req_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
    const startTime = Date.now()
    
    // Set loading state
    setLoading(loadingKey, true, loadingMessage)
    
    // Track active request
    activeRequests.set(requestId, {
      startTime,
      loadingKey,
      options
    })

    try {
      // Check offline cache first if enabled
      if (useOfflineCache && offlineCacheKey && !isOnline.value) {
        const cachedData = getOfflineData(offlineCacheKey)
        if (cachedData) {
          setLoading(loadingKey, false)
          activeRequests.delete(requestId)
          
          showToast('Showing cached data (offline)', 'info')
          return cachedData
        }
      }

      // Apply optimistic update if provided
      if (optimisticUpdate && typeof optimisticUpdate === 'function') {
        optimisticUpdate()
      }

      // Execute the API call
      let result
      if (typeof apiCall === 'function') {
        result = await apiCall()
      } else {
        result = await apiCall
      }

      // Store in offline cache if enabled
      if (useOfflineCache && offlineCacheKey && isOnline.value) {
        storeOfflineData(offlineCacheKey, result, { ttl: offlineCacheTTL })
      }

      // Record successful request
      recordRequest(requestId, 'success', Date.now() - startTime, null)

      // Show success message
      if (showSuccessToast && successMessage) {
        showToast(successMessage, 'success')
      }

      // Call success callback
      if (onSuccess && typeof onSuccess === 'function') {
        onSuccess(result)
      }

      return result

    } catch (error) {
      // Record failed request
      recordRequest(requestId, 'error', Date.now() - startTime, error)

      // Handle the error
      const errorResult = await handleError(error, {
        requestId,
        loadingKey,
        apiCall: typeof apiCall === 'function' ? apiCall.name : 'unknown'
      })

      // Revert optimistic update if it failed
      if (optimisticUpdate && typeof optimisticUpdate.revert === 'function') {
        optimisticUpdate.revert()
      }

      // Show error message
      if (showErrorToast) {
        if (error.apiError) {
          showToast(error.apiError.message || errorMessage, 'error')
        } else {
          showApiError(error, errorMessage)
        }
      }

      // Call error callback
      if (onError && typeof onError === 'function') {
        onError(error, errorResult)
      }

      // Retry logic
      if (retryOnFailure && errorResult.canRetry && errorResult.shouldRetry) {
        showToast('Retrying operation...', 'info')
        
        // Wait for retry delay
        if (errorResult.retryDelay > 0) {
          await new Promise(resolve => setTimeout(resolve, errorResult.retryDelay))
        }
        
        // Retry the request
        return executeRequest(apiCall, {
          ...options,
          retryOnFailure: false // Prevent infinite retry loops
        })
      }

      throw error

    } finally {
      // Clear loading state
      setLoading(loadingKey, false)
      
      // Remove from active requests
      activeRequests.delete(requestId)
      
      // Call finally callback
      if (onFinally && typeof onFinally === 'function') {
        onFinally()
      }
    }
  }

  /**
   * Record request for analytics and debugging
   */
  const recordRequest = (requestId, status, duration, error) => {
    const record = {
      id: requestId,
      timestamp: new Date().toISOString(),
      status,
      duration,
      error: error ? {
        message: error.message,
        type: error.apiError?.type,
        statusCode: error.apiError?.statusCode
      } : null
    }
    
    requestHistory.value.unshift(record)
    
    // Keep only last 100 requests
    if (requestHistory.value.length > 100) {
      requestHistory.value = requestHistory.value.slice(0, 100)
    }
  }

  /**
   * Device API methods with integrated functionality
   */
  const devices = {
    async getAll(params = {}, options = {}) {
      return executeRequest(
        () => api.devices.getAll(params),
        {
          loadingKey: 'devices-list',
          loadingMessage: 'Loading devices...',
          useOfflineCache: true,
          offlineCacheKey: `devices-list-${JSON.stringify(params)}`,
          ...options
        }
      )
    },

    async getById(id, options = {}) {
      return executeRequest(
        () => api.devices.getById(id),
        {
          loadingKey: `device-${id}`,
          loadingMessage: 'Loading device details...',
          useOfflineCache: true,
          offlineCacheKey: `device-${id}`,
          ...options
        }
      )
    },

    async getCategories(options = {}) {
      return executeRequest(
        () => api.devices.getCategories(),
        {
          loadingKey: 'device-categories',
          loadingMessage: 'Loading categories...',
          useOfflineCache: true,
          offlineCacheKey: 'device-categories',
          offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
          ...options
        }
      )
    },

    async getLocations(options = {}) {
      return executeRequest(
        () => api.devices.getLocations(),
        {
          loadingKey: 'device-locations',
          loadingMessage: 'Loading locations...',
          useOfflineCache: true,
          offlineCacheKey: 'device-locations',
          offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
          ...options
        }
      )
    },

    async checkAvailability(id, startTime, endTime, options = {}) {
      return executeRequest(
        () => api.devices.checkAvailability(id, startTime, endTime),
        {
          loadingKey: `device-availability-${id}`,
          loadingMessage: 'Checking availability...',
          useOfflineCache: true,
          offlineCacheKey: `device-availability-${id}-${startTime}-${endTime}`,
          offlineCacheTTL: 1 * 60 * 1000, // 1 minute
          ...options
        }
      )
    },

    async search(query, filters = {}, options = {}) {
      return executeRequest(
        () => api.devices.search(query, filters),
        {
          loadingKey: 'device-search',
          loadingMessage: 'Searching devices...',
          useOfflineCache: true,
          offlineCacheKey: `device-search-${query}-${JSON.stringify(filters)}`,
          offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
          ...options
        }
      )
    }
  }

  /**
   * Reservation API methods with integrated functionality
   */
  const reservations = {
    async getAll(params = {}, options = {}) {
      return executeRequest(
        () => api.reservations.getAll(params),
        {
          loadingKey: 'reservations-list',
          loadingMessage: 'Loading reservations...',
          useOfflineCache: true,
          offlineCacheKey: `reservations-list-${JSON.stringify(params)}`,
          offlineCacheTTL: 1 * 60 * 1000, // 1 minute
          ...options
        }
      )
    },

    async getById(id, options = {}) {
      return executeRequest(
        () => api.reservations.getById(id),
        {
          loadingKey: `reservation-${id}`,
          loadingMessage: 'Loading reservation details...',
          useOfflineCache: true,
          offlineCacheKey: `reservation-${id}`,
          ...options
        }
      )
    },

    async create(data, options = {}) {
      return executeRequest(
        isOnline.value 
          ? () => api.reservations.create(data)
          : () => createOfflineRequest('post', '/api/reservations/', data),
        {
          loadingKey: 'reservation-create',
          loadingMessage: 'Creating reservation...',
          successMessage: 'Reservation created successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async update(id, data, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.reservations.update(id, data)
          : () => createOfflineRequest('put', `/api/reservations/${id}/`, data),
        {
          loadingKey: `reservation-update-${id}`,
          loadingMessage: 'Updating reservation...',
          successMessage: 'Reservation updated successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async cancel(id, reason = '', options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.reservations.cancel(id, reason)
          : () => createOfflineRequest('patch', `/api/reservations/${id}/`, { 
              status: 'cancelled', 
              cancellation_reason: reason 
            }),
        {
          loadingKey: `reservation-cancel-${id}`,
          loadingMessage: 'Cancelling reservation...',
          successMessage: 'Reservation cancelled successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async getCalendarView(startDate, endDate, deviceId = null, options = {}) {
      return executeRequest(
        () => api.reservations.getCalendarView(startDate, endDate, deviceId),
        {
          loadingKey: 'reservation-calendar',
          loadingMessage: 'Loading calendar...',
          useOfflineCache: true,
          offlineCacheKey: `reservation-calendar-${startDate}-${endDate}-${deviceId || 'all'}`,
          offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
          ...options
        }
      )
    },

    async getUserReservations(userId = null, status = null, options = {}) {
      return executeRequest(
        () => api.reservations.getUserReservations(userId, status),
        {
          loadingKey: 'user-reservations',
          loadingMessage: 'Loading your reservations...',
          useOfflineCache: true,
          offlineCacheKey: `user-reservations-${userId || 'current'}-${status || 'all'}`,
          offlineCacheTTL: 1 * 60 * 1000, // 1 minute
          ...options
        }
      )
    }
  }

  /**
   * Feedback API methods with integrated functionality
   */
  const feedback = {
    async getAll(params = {}, options = {}) {
      return executeRequest(
        () => api.feedback.getAll(params),
        {
          loadingKey: 'feedback-list',
          loadingMessage: 'Loading feedback...',
          useOfflineCache: true,
          offlineCacheKey: `feedback-list-${JSON.stringify(params)}`,
          ...options
        }
      )
    },

    async getById(id, options = {}) {
      return executeRequest(
        () => api.feedback.getById(id),
        {
          loadingKey: `feedback-${id}`,
          loadingMessage: 'Loading feedback details...',
          useOfflineCache: true,
          offlineCacheKey: `feedback-${id}`,
          ...options
        }
      )
    },

    async create(data, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.feedback.create(data)
          : () => createOfflineRequest('post', '/api/feedback/', data),
        {
          loadingKey: 'feedback-create',
          loadingMessage: 'Submitting feedback...',
          successMessage: 'Feedback submitted successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async update(id, data, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.feedback.update(id, data)
          : () => createOfflineRequest('patch', `/api/feedback/${id}/`, data),
        {
          loadingKey: `feedback-update-${id}`,
          loadingMessage: 'Updating feedback...',
          successMessage: 'Feedback updated successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async respond(id, responseData, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.feedback.respond(id, responseData)
          : () => createOfflineRequest('post', `/api/feedback/${id}/respond/`, responseData),
        {
          loadingKey: `feedback-respond-${id}`,
          loadingMessage: 'Sending response...',
          successMessage: 'Response sent successfully',
          showSuccessToast: true,
          ...options
        }
      )
    },

    async markAsRead(id, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.feedback.markAsRead(id)
          : () => createOfflineRequest('post', `/api/feedback/${id}/mark_read/`),
        {
          loadingKey: `feedback-mark-read-${id}`,
          loadingMessage: 'Marking as read...',
          ...options
        }
      )
    },

    async markAsUnread(id, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.feedback.markAsUnread(id)
          : () => createOfflineRequest('post', `/api/feedback/${id}/mark_unread/`),
        {
          loadingKey: `feedback-mark-unread-${id}`,
          loadingMessage: 'Marking as unread...',
          ...options
        }
      )
    },

    async getUnreadCount(options = {}) {
      return executeRequest(
        () => api.feedback.getUnreadCount(),
        {
          loadingKey: 'feedback-unread-count',
          useOfflineCache: true,
          offlineCacheKey: 'feedback-unread-count',
          offlineCacheTTL: 30 * 1000, // 30 seconds
          ...options
        }
      )
    },

    async getCategories(options = {}) {
      return executeRequest(
        () => api.feedback.getCategories(),
        {
          loadingKey: 'feedback-categories',
          loadingMessage: 'Loading feedback categories...',
          useOfflineCache: true,
          offlineCacheKey: 'feedback-categories',
          offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
          ...options
        }
      )
    },

    async getStatistics(options = {}) {
      return executeRequest(
        () => api.feedback.getStatistics(),
        {
          loadingKey: 'feedback-statistics',
          loadingMessage: 'Loading feedback statistics...',
          useOfflineCache: true,
          offlineCacheKey: 'feedback-statistics',
          offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
          ...options
        }
      )
    }
  }

  /**
   * Notification API methods with integrated functionality
   */
  const notifications = {
    async getAll(params = {}, options = {}) {
      return executeRequest(
        () => api.notifications.getAll(params),
        {
          loadingKey: 'notifications-list',
          loadingMessage: 'Loading notifications...',
          useOfflineCache: true,
          offlineCacheKey: `notifications-list-${JSON.stringify(params)}`,
          offlineCacheTTL: 30 * 1000, // 30 seconds
          ...options
        }
      )
    },

    async getUnreadCount(options = {}) {
      return executeRequest(
        () => api.notifications.getUnreadCount(),
        {
          loadingKey: 'notifications-unread-count',
          useOfflineCache: true,
          offlineCacheKey: 'notifications-unread-count',
          offlineCacheTTL: 30 * 1000, // 30 seconds
          ...options
        }
      )
    },

    async markAsRead(id, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.notifications.markAsRead(id)
          : () => createOfflineRequest('patch', `/api/notifications/${id}/`, { is_read: true }),
        {
          loadingKey: `notification-read-${id}`,
          ...options
        }
      )
    },

    async markAllAsRead(options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.notifications.markAllAsRead()
          : () => createOfflineRequest('post', '/api/notifications/mark-all-read/'),
        {
          loadingKey: 'notifications-mark-all-read',
          loadingMessage: 'Marking all as read...',
          successMessage: 'All notifications marked as read',
          showSuccessToast: true,
          ...options
        }
      )
    }
  }

  /**
   * User API methods with integrated functionality
   */
  const users = {
    async getProfile(options = {}) {
      return executeRequest(
        () => api.users.getProfile(),
        {
          loadingKey: 'user-profile',
          loadingMessage: 'Loading profile...',
          useOfflineCache: true,
          offlineCacheKey: 'user-profile',
          offlineCacheTTL: 5 * 60 * 1000, // 5 minutes
          ...options
        }
      )
    },

    async updateProfile(data, options = {}) {
      return executeRequest(
        isOnline.value
          ? () => api.users.updateProfile(data)
          : () => createOfflineRequest('put', '/api/users/profile/', data),
        {
          loadingKey: 'user-profile-update',
          loadingMessage: 'Updating profile...',
          successMessage: 'Profile updated successfully',
          showSuccessToast: true,
          ...options
        }
      )
    }
  }

  /**
   * Authentication API methods with integrated functionality
   */
  const auth = {
    async getCurrentUser(options = {}) {
      return executeRequest(
        () => api.auth.getCurrentUser(),
        {
          loadingKey: 'auth-current-user',
          useOfflineCache: true,
          offlineCacheKey: 'auth-current-user',
          offlineCacheTTL: 5 * 60 * 1000, // 5 minutes
          showErrorToast: false, // Don't show error toast for auth checks
          ...options
        }
      )
    },

    async login(credentials, options = {}) {
      return executeRequest(
        () => api.auth.login(credentials),
        {
          loadingKey: 'auth-login',
          loadingMessage: 'Signing in...',
          successMessage: 'Successfully signed in',
          showSuccessToast: true,
          retryOnFailure: false,
          ...options
        }
      )
    },

    async logout(options = {}) {
      return executeRequest(
        () => api.auth.logout(),
        {
          loadingKey: 'auth-logout',
          loadingMessage: 'Signing out...',
          retryOnFailure: false,
          ...options
        }
      )
    }
  }

  /**
   * Get loading state for a specific operation
   */
  const getOperationLoadingState = (key) => {
    return getLoadingState(key)
  }

  /**
   * Check if any API operation is currently loading
   */
  const isLoading = computed(() => isAnyLoading.value)

  /**
   * Get request statistics
   */
  const getRequestStats = () => {
    const total = requestHistory.value.length
    const successful = requestHistory.value.filter(r => r.status === 'success').length
    const failed = requestHistory.value.filter(r => r.status === 'error').length
    const averageDuration = total > 0 
      ? requestHistory.value.reduce((sum, r) => sum + r.duration, 0) / total 
      : 0

    return {
      total,
      successful,
      failed,
      successRate: total > 0 ? (successful / total) * 100 : 0,
      averageDuration: Math.round(averageDuration)
    }
  }

  /**
   * Clear request history
   */
  const clearRequestHistory = () => {
    requestHistory.value = []
  }

  return {
    // API methods
    devices,
    reservations,
    feedback,
    notifications,
    users,
    auth,
    
    // Utilities
    executeRequest,
    getOperationLoadingState,
    isLoading,
    getRequestStats,
    clearRequestHistory,
    
    // State
    activeRequests: computed(() => activeRequests),
    requestHistory: computed(() => requestHistory.value),
    isOnline
  }
}

/**
 * Global API instance
 */
let globalApi = null

export function setupGlobalApi() {
  if (!globalApi) {
    globalApi = useApi()
  }
  return globalApi
}

export function getGlobalApi() {
  return globalApi || setupGlobalApi()
}