import { ref, computed } from 'vue'

/**
 * Composable for managing loading states
 */
export function useLoadingState(initialState = false) {
  const isLoading = ref(initialState)
  const loadingMessage = ref('')
  const loadingProgress = ref(null)
  const loadingError = ref(null)

  const setLoading = (loading, message = '', progress = null) => {
    isLoading.value = loading
    loadingMessage.value = message
    loadingProgress.value = progress
    if (loading) {
      loadingError.value = null
    }
  }

  const setError = (error) => {
    loadingError.value = error
    isLoading.value = false
    loadingMessage.value = ''
    loadingProgress.value = null
  }

  const clearError = () => {
    loadingError.value = null
  }

  const reset = () => {
    isLoading.value = false
    loadingMessage.value = ''
    loadingProgress.value = null
    loadingError.value = null
  }

  const withLoading = async (operation, message = 'Loading...') => {
    try {
      setLoading(true, message)
      const result = await operation()
      return result
    } catch (error) {
      setError(error)
      throw error
    } finally {
      setLoading(false)
    }
  }

  return {
    isLoading: computed(() => isLoading.value),
    loadingMessage: computed(() => loadingMessage.value),
    loadingProgress: computed(() => loadingProgress.value),
    loadingError: computed(() => loadingError.value),
    hasError: computed(() => loadingError.value !== null),
    setLoading,
    setError,
    clearError,
    reset,
    withLoading
  }
}

/**
 * Composable for managing multiple loading states
 */
export function useMultipleLoadingStates() {
  const loadingStates = ref(new Map())

  const setLoading = (key, loading, message = '', progress = null) => {
    if (!loadingStates.value.has(key)) {
      loadingStates.value.set(key, {
        isLoading: false,
        message: '',
        progress: null,
        error: null
      })
    }
    
    const state = loadingStates.value.get(key)
    state.isLoading = loading
    state.message = message
    state.progress = progress
    if (loading) {
      state.error = null
    }
  }

  const setError = (key, error) => {
    if (!loadingStates.value.has(key)) {
      loadingStates.value.set(key, {
        isLoading: false,
        message: '',
        progress: null,
        error: null
      })
    }
    
    const state = loadingStates.value.get(key)
    state.error = error
    state.isLoading = false
    state.message = ''
    state.progress = null
  }

  const getLoadingState = (key) => {
    const state = loadingStates.value.get(key)
    if (!state) {
      return {
        isLoading: false,
        message: '',
        progress: null,
        error: null,
        hasError: false
      }
    }
    
    return {
      isLoading: state.isLoading,
      message: state.message,
      progress: state.progress,
      error: state.error,
      hasError: state.error !== null
    }
  }

  const isAnyLoading = computed(() => {
    for (const state of loadingStates.value.values()) {
      if (state.isLoading) return true
    }
    return false
  })

  const clearState = (key) => {
    loadingStates.value.delete(key)
  }

  const clearAllStates = () => {
    loadingStates.value.clear()
  }

  return {
    setLoading,
    setError,
    getLoadingState,
    isAnyLoading,
    clearState,
    clearAllStates
  }
}

/**
 * Composable for async operations with loading states
 */
export function useAsyncOperation() {
  const { isLoading, loadingMessage, loadingError, setLoading, setError, reset } = useLoadingState()

  const execute = async (operation, options = {}) => {
    const {
      loadingMessage: message = 'Loading...',
      errorMessage = 'An error occurred',
      showToast = true,
      onSuccess,
      onError
    } = options

    try {
      setLoading(true, message)
      const result = await operation()
      
      if (showToast && window.$toast) {
        window.$toast.success('Operation completed successfully')
      }
      
      if (onSuccess) {
        onSuccess(result)
      }
      
      return result
    } catch (error) {
      console.error('Async operation error:', error)
      setError(error)
      
      if (showToast && window.$toast) {
        const message = error.message || errorMessage
        window.$toast.error(message)
      }
      
      if (onError) {
        onError(error)
      }
      
      throw error
    } finally {
      setLoading(false)
    }
  }

  return {
    isLoading,
    loadingMessage,
    loadingError,
    execute,
    reset
  }
}

/**
 * Composable for optimistic UI updates
 */
export function useOptimisticUpdate() {
  const pendingUpdates = ref(new Map())

  const addOptimisticUpdate = (key, optimisticData, operation) => {
    pendingUpdates.value.set(key, {
      data: optimisticData,
      operation,
      timestamp: Date.now()
    })

    // Execute the actual operation
    operation()
      .then(() => {
        // Success - remove the optimistic update
        pendingUpdates.value.delete(key)
      })
      .catch((error) => {
        // Error - revert the optimistic update
        pendingUpdates.value.delete(key)
        
        if (window.$toast) {
          window.$toast.error('Operation failed and has been reverted')
        }
        
        throw error
      })
  }

  const getOptimisticData = (key) => {
    const update = pendingUpdates.value.get(key)
    return update ? update.data : null
  }

  const hasPendingUpdate = (key) => {
    return pendingUpdates.value.has(key)
  }

  const clearOptimisticUpdate = (key) => {
    pendingUpdates.value.delete(key)
  }

  const clearAllOptimisticUpdates = () => {
    pendingUpdates.value.clear()
  }

  return {
    addOptimisticUpdate,
    getOptimisticData,
    hasPendingUpdate,
    clearOptimisticUpdate,
    clearAllOptimisticUpdates
  }
}