import { ref } from 'vue'

const toasts = ref([])
let toastId = 0

/**
 * Composable for managing toast notifications
 */
export function useToast() {
  const addToast = (toast) => {
    const id = ++toastId
    const newToast = {
      id,
      type: 'info',
      duration: 5000,
      ...toast
    }
    
    toasts.value.push(newToast)
    
    if (newToast.duration > 0) {
      setTimeout(() => {
        removeToast(id)
      }, newToast.duration)
    }
    
    return id
  }

  const removeToast = (id) => {
    const index = toasts.value.findIndex(toast => toast.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  const clearAllToasts = () => {
    toasts.value.splice(0)
  }

  const success = (message, options = {}) => {
    return addToast({ 
      ...options, 
      message, 
      type: 'success',
      duration: options.duration || 4000
    })
  }

  const error = (message, options = {}) => {
    return addToast({ 
      ...options, 
      message, 
      type: 'error',
      duration: options.duration || 7000
    })
  }

  const warning = (message, options = {}) => {
    return addToast({ 
      ...options, 
      message, 
      type: 'warning',
      duration: options.duration || 5000
    })
  }

  const info = (message, options = {}) => {
    return addToast({ 
      ...options, 
      message, 
      type: 'info',
      duration: options.duration || 5000
    })
  }

  const loading = (message, options = {}) => {
    return addToast({ 
      ...options, 
      message, 
      type: 'info',
      duration: 0, // Persistent until manually removed
      title: options.title || 'Loading...'
    })
  }

  const custom = (options) => {
    return addToast(options)
  }

  // Batch operations
  const showApiError = (error, defaultMessage = 'An error occurred') => {
    let message = defaultMessage
    let title = 'Error'

    if (error.response) {
      // API error response
      if (error.response.data?.message) {
        message = error.response.data.message
      } else if (error.response.data?.error) {
        message = error.response.data.error
      }
      
      if (error.response.status) {
        title = `Error ${error.response.status}`
      }
    } else if (error.message) {
      message = error.message
    }

    return error({ message, title })
  }

  const showValidationErrors = (errors) => {
    if (Array.isArray(errors)) {
      errors.forEach(error => {
        warning(error.message || error)
      })
    } else if (typeof errors === 'object') {
      Object.entries(errors).forEach(([field, messages]) => {
        const fieldMessages = Array.isArray(messages) ? messages : [messages]
        fieldMessages.forEach(message => {
          warning(`${field}: ${message}`)
        })
      })
    } else {
      warning(errors)
    }
  }

  const showOperationFeedback = (operation, options = {}) => {
    const {
      successMessage = 'Operation completed successfully',
      errorMessage = 'Operation failed',
      loadingMessage = 'Processing...'
    } = options

    const loadingToastId = loading(loadingMessage)

    return operation()
      .then((result) => {
        removeToast(loadingToastId)
        success(successMessage)
        return result
      })
      .catch((error) => {
        removeToast(loadingToastId)
        showApiError(error, errorMessage)
        throw error
      })
  }

  // Generic showToast function for backward compatibility
  const showToast = (message, type = 'info', options = {}) => {
    switch (type) {
      case 'success':
        return success(message, options)
      case 'error':
        return error(message, options)
      case 'warning':
        return warning(message, options)
      case 'info':
      default:
        return info(message, options)
    }
  }

  return {
    toasts,
    addToast,
    removeToast,
    clearAllToasts,
    success,
    error,
    warning,
    info,
    loading,
    custom,
    showToast, // Add the missing showToast function
    showApiError,
    showValidationErrors,
    showOperationFeedback
  }
}

// Global toast instance
let globalToast = null

export function setupGlobalToast() {
  if (!globalToast) {
    globalToast = useToast()
    
    // Make it available globally
    if (typeof window !== 'undefined') {
      window.$toast = {
        success: globalToast.success,
        error: globalToast.error,
        warning: globalToast.warning,
        info: globalToast.info,
        loading: globalToast.loading,
        custom: globalToast.custom,
        showApiError: globalToast.showApiError,
        showValidationErrors: globalToast.showValidationErrors,
        showOperationFeedback: globalToast.showOperationFeedback,
        remove: globalToast.removeToast,
        clear: globalToast.clearAllToasts
      }
    }
  }
  
  return globalToast
}

export function getGlobalToast() {
  return globalToast || setupGlobalToast()
}