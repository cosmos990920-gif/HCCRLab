// Comprehensive error handling composable

import { ref, computed } from 'vue'
import { useToast } from './useToast'
import { useRouter } from 'vue-router'
import routerSingleton from '@/router'

/**
 * Error types for categorization
 */
export const ERROR_TYPES = {
  NETWORK: 'network',
  AUTHENTICATION: 'authentication',
  AUTHORIZATION: 'authorization',
  VALIDATION: 'validation',
  SERVER: 'server',
  CLIENT: 'client',
  UNKNOWN: 'unknown'
}

/**
 * Error severity levels
 */
export const ERROR_SEVERITY = {
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high',
  CRITICAL: 'critical'
}

/**
 * Composable for comprehensive error handling
 */
export function useErrorHandling() {
  const { showToast } = useToast()
  // useRouter() only works inside component setup; fall back to singleton router if unavailable
  let router
  try { router = useRouter() } catch (_) { router = routerSingleton }
  
  const errors = ref([])
  const isOnline = ref(navigator.onLine)
  const retryAttempts = ref(new Map())
  const maxRetryAttempts = 3

  // Computed properties
  const hasErrors = computed(() => errors.value.length > 0)
  const criticalErrors = computed(() => 
    errors.value.filter(error => error.severity === ERROR_SEVERITY.CRITICAL)
  )
  const hasCriticalErrors = computed(() => criticalErrors.value.length > 0)

  /**
   * Create a standardized error object
   * @param {Error|string} error - Error object or message
   * @param {string} type - Error type
   * @param {string} severity - Error severity
   * @param {Object} context - Additional context
   * @returns {Object} Standardized error object
   */
  const createError = (error, type = ERROR_TYPES.UNKNOWN, severity = ERROR_SEVERITY.MEDIUM, context = {}) => {
    const errorObj = {
      id: Date.now() + Math.random(),
      message: typeof error === 'string' ? error : error.message,
      type,
      severity,
      context,
      timestamp: new Date().toISOString(),
      stack: error instanceof Error ? error.stack : null,
      userAgent: navigator.userAgent,
      url: window.location.href,
      userId: context.userId || null,
      sessionId: context.sessionId || null
    }

    return errorObj
  }

  /**
   * Add error to the error list
   * @param {Object} error - Error object
   */
  const addError = (error) => {
    errors.value.push(error)
    
    // Limit error history to prevent memory issues
    if (errors.value.length > 100) {
      errors.value = errors.value.slice(-50)
    }
  }

  /**
   * Remove error from the list
   * @param {string} errorId - Error ID to remove
   */
  const removeError = (errorId) => {
    const index = errors.value.findIndex(error => error.id === errorId)
    if (index > -1) {
      errors.value.splice(index, 1)
    }
  }

  /**
   * Clear all errors
   */
  const clearErrors = () => {
    errors.value = []
    retryAttempts.value.clear()
  }

  /**
   * Handle network errors
   * @param {Error} error - Network error
   * @param {Object} context - Request context
   * @returns {Object} Error handling result
   */
  const handleNetworkError = async (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.NETWORK,
      isOnline.value ? ERROR_SEVERITY.MEDIUM : ERROR_SEVERITY.HIGH,
      context
    )

    addError(errorObj)

    // Check if it's a connectivity issue
    if (!isOnline.value) {
      showToast('You appear to be offline. Please check your internet connection.', 'warning', {
        duration: 0, // Don't auto-dismiss
        showClose: true
      })
      
      return {
        canRetry: true,
        shouldRetry: false,
        retryDelay: 5000,
        userMessage: 'Connection lost. Please check your internet connection.'
      }
    }

    // Handle specific HTTP status codes
    if (error.response) {
      const status = error.response.status
      
      switch (status) {
        case 408: // Request Timeout
        case 429: // Too Many Requests
        case 502: // Bad Gateway
        case 503: // Service Unavailable
        case 504: // Gateway Timeout
          return {
            canRetry: true,
            shouldRetry: true,
            retryDelay: getRetryDelay(context.url),
            userMessage: 'Service temporarily unavailable. Retrying...'
          }
        
        case 500: // Internal Server Error
          return {
            canRetry: true,
            shouldRetry: false,
            retryDelay: 0,
            userMessage: 'Server error occurred. Please try again later.'
          }
        
        default:
          return {
            canRetry: false,
            shouldRetry: false,
            retryDelay: 0,
            userMessage: `Request failed with status ${status}`
          }
      }
    }

    return {
      canRetry: true,
      shouldRetry: true,
      retryDelay: getRetryDelay(context.url),
      userMessage: 'Network error occurred. Retrying...'
    }
  }

  /**
   * Handle authentication errors
   * @param {Error} error - Authentication error
   * @param {Object} context - Request context
   */
  const handleAuthError = (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.AUTHENTICATION,
      ERROR_SEVERITY.HIGH,
      context
    )

    addError(errorObj)

    showToast('Your session has expired. Please log in again.', 'error')
    
    // Redirect to login page (fallback to hard redirect if router is unavailable)
    try {
      if (router && typeof router.push === 'function') {
        router.push('/login')
      } else {
        window.location.href = '/login'
      }
    } catch (_) {
      window.location.href = '/login'
    }
    
    return {
      canRetry: false,
      shouldRetry: false,
      retryDelay: 0,
      userMessage: 'Authentication required. Redirecting to login...'
    }
  }

  /**
   * Handle authorization errors
   * @param {Error} error - Authorization error
   * @param {Object} context - Request context
   */
  const handleAuthorizationError = (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.AUTHORIZATION,
      ERROR_SEVERITY.MEDIUM,
      context
    )

    addError(errorObj)

    showToast('You do not have permission to perform this action.', 'error')
    
    return {
      canRetry: false,
      shouldRetry: false,
      retryDelay: 0,
      userMessage: 'Access denied. You do not have permission for this action.'
    }
  }

  /**
   * Handle validation errors
   * @param {Error} error - Validation error
   * @param {Object} context - Request context
   */
  const handleValidationError = (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.VALIDATION,
      ERROR_SEVERITY.LOW,
      context
    )

    addError(errorObj)

    // Extract validation messages if available
    let message = 'Please check your input and try again.'
    if (error.response && error.response.data && error.response.data.errors) {
      const validationErrors = error.response.data.errors
      if (Array.isArray(validationErrors)) {
        message = validationErrors.join(', ')
      } else if (typeof validationErrors === 'object') {
        message = Object.values(validationErrors).flat().join(', ')
      }
    }

    showToast(message, 'warning')
    
    return {
      canRetry: false,
      shouldRetry: false,
      retryDelay: 0,
      userMessage: message,
      validationErrors: error.response?.data?.errors || {}
    }
  }

  /**
   * Handle server errors
   * @param {Error} error - Server error
   * @param {Object} context - Request context
   */
  const handleServerError = (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.SERVER,
      ERROR_SEVERITY.HIGH,
      context
    )

    addError(errorObj)

    showToast('A server error occurred. Our team has been notified.', 'error')
    
    // Report to error tracking service
    reportError(errorObj)
    
    return {
      canRetry: true,
      shouldRetry: false,
      retryDelay: 0,
      userMessage: 'Server error occurred. Please try again later.'
    }
  }

  /**
   * Handle client-side errors
   * @param {Error} error - Client error
   * @param {Object} context - Error context
   */
  const handleClientError = (error, context = {}) => {
    const errorObj = createError(
      error,
      ERROR_TYPES.CLIENT,
      ERROR_SEVERITY.MEDIUM,
      context
    )

    addError(errorObj)

    console.error('Client error:', error)
    
    // Report critical client errors
    if (context.critical) {
      reportError(errorObj)
      showToast('An unexpected error occurred. Please refresh the page.', 'error')
    }
    
    return {
      canRetry: false,
      shouldRetry: false,
      retryDelay: 0,
      userMessage: 'An unexpected error occurred.'
    }
  }

  /**
   * Main error handler that routes to specific handlers
   * @param {Error} error - Error to handle
   * @param {Object} context - Error context
   * @returns {Object} Error handling result
   */
  const handleError = async (error, context = {}) => {
    console.error('Error occurred:', error, context)

    // Determine error type based on error properties
    if (error.response) {
      const status = error.response.status
      
      if (status === 401) {
        return handleAuthError(error, context)
      } else if (status === 403) {
        return handleAuthorizationError(error, context)
      } else if (status >= 400 && status < 500) {
        return handleValidationError(error, context)
      } else if (status >= 500) {
        return handleServerError(error, context)
      }
    }

    // Network or connection errors
    if (error.code === 'NETWORK_ERROR' || error.message.includes('Network Error')) {
      return await handleNetworkError(error, context)
    }

    // Default to client error
    return handleClientError(error, context)
  }

  /**
   * Get retry delay with exponential backoff
   * @param {string} url - Request URL for tracking attempts
   * @returns {number} Delay in milliseconds
   */
  const getRetryDelay = (url) => {
    const attempts = retryAttempts.value.get(url) || 0
    const delay = Math.min(1000 * Math.pow(2, attempts), 30000) // Max 30 seconds
    return delay
  }

  /**
   * Retry a failed operation
   * @param {Function} operation - Operation to retry
   * @param {Object} context - Operation context
   * @returns {Promise} Operation result
   */
  const retryOperation = async (operation, context = {}) => {
    const url = context.url || 'unknown'
    const attempts = retryAttempts.value.get(url) || 0
    
    if (attempts >= maxRetryAttempts) {
      throw new Error(`Max retry attempts (${maxRetryAttempts}) exceeded for ${url}`)
    }

    retryAttempts.value.set(url, attempts + 1)
    
    try {
      const result = await operation()
      retryAttempts.value.delete(url) // Clear on success
      return result
    } catch (error) {
      const delay = getRetryDelay(url)
      
      if (attempts < maxRetryAttempts - 1) {
        await new Promise(resolve => setTimeout(resolve, delay))
        return retryOperation(operation, context)
      } else {
        throw error
      }
    }
  }

  /**
   * Report error to external service
   * @param {Object} error - Error object to report
   */
  const reportError = (error) => {
    // In a real application, this would send to an error tracking service
    // like Sentry, Bugsnag, or a custom endpoint
    console.log('Reporting error:', error)
    
    // Example: Send to error tracking service
    // errorTrackingService.captureException(error)
  }

  /**
   * Create a recovery action
   * @param {string} label - Action label
   * @param {Function} action - Action function
   * @param {string} type - Action type
   * @returns {Object} Recovery action object
   */
  const createRecoveryAction = (label, action, type = 'button') => {
    return {
      label,
      action,
      type,
      id: Date.now() + Math.random()
    }
  }

  /**
   * Get recovery suggestions for an error
   * @param {Object} error - Error object
   * @returns {Array} Array of recovery actions
   */
  const getRecoveryActions = (error) => {
    const actions = []

    switch (error.type) {
      case ERROR_TYPES.NETWORK:
        if (!isOnline.value) {
          actions.push(
            createRecoveryAction('Check Connection', () => {
              window.location.reload()
            })
          )
        } else {
          actions.push(
            createRecoveryAction('Retry', () => {
              // Retry the failed operation
              if (error.context.retryFunction) {
                error.context.retryFunction()
              }
            })
          )
        }
        break

      case ERROR_TYPES.AUTHENTICATION:
        actions.push(
          createRecoveryAction('Login Again', () => {
            router.push('/login')
          })
        )
        break

      case ERROR_TYPES.SERVER:
        actions.push(
          createRecoveryAction('Refresh Page', () => {
            window.location.reload()
          }),
          createRecoveryAction('Go Home', () => {
            router.push('/')
          })
        )
        break

      case ERROR_TYPES.VALIDATION:
        actions.push(
          createRecoveryAction('Try Again', () => {
            // Clear form errors or reset form
            if (error.context.resetFunction) {
              error.context.resetFunction()
            }
          })
        )
        break

      default:
        actions.push(
          createRecoveryAction('Refresh Page', () => {
            window.location.reload()
          })
        )
    }

    return actions
  }

  /**
   * Monitor online status
   */
  const monitorOnlineStatus = () => {
    const handleOnline = () => {
      isOnline.value = true
      showToast('Connection restored', 'success')
    }

    const handleOffline = () => {
      isOnline.value = false
      showToast('Connection lost', 'warning', { duration: 0 })
    }

    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)

    return () => {
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    }
  }

  /**
   * Set up global error handlers
   */
  const setupGlobalErrorHandlers = () => {
    // Handle unhandled promise rejections
    window.addEventListener('unhandledrejection', (event) => {
      console.error('Unhandled promise rejection:', event.reason)
      handleClientError(event.reason, { critical: true })
      event.preventDefault()
    })

    // Handle JavaScript errors
    window.addEventListener('error', (event) => {
      console.error('JavaScript error:', event.error)
      handleClientError(event.error, { critical: true })
    })

    // Handle Vue errors (if using Vue 3)
    if (window.Vue && window.Vue.config) {
      window.Vue.config.errorHandler = (error, instance, info) => {
        console.error('Vue error:', error, info)
        handleClientError(error, { critical: true, vueInfo: info })
      }
    }
  }

  // Initialize
  monitorOnlineStatus()
  setupGlobalErrorHandlers()

  return {
    // State
    errors,
    isOnline,
    hasErrors,
    criticalErrors,
    hasCriticalErrors,
    
    // Error handling
    handleError,
    handleNetworkError,
    handleAuthError,
    handleAuthorizationError,
    handleValidationError,
    handleServerError,
    handleClientError,
    
    // Error management
    addError,
    removeError,
    clearErrors,
    createError,
    
    // Recovery
    retryOperation,
    getRecoveryActions,
    createRecoveryAction,
    
    // Utilities
    reportError,
    ERROR_TYPES,
    ERROR_SEVERITY
  }
}