/**
 * Vue composable for time validation in reservation forms.
 * Provides reactive time validation with 7-day limit enforcement.
 */

import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import timeValidationService from '@/services/timeValidationService'

export function useTimeValidation() {
  // Reactive state
  const timeWindow = ref(null)
  const validationResult = ref(null)
  const isValidating = ref(false)
  const realTimeStatus = ref(null)
  
  // Form data
  const startTime = ref(null)
  const endTime = ref(null)
  
  // Real-time update cleanup function
  let cleanupRealTimeUpdates = null

  /**
   * Initialize time validation
   */
  const initialize = async () => {
    try {
      timeWindow.value = await timeValidationService.getCurrentTimeWindow()
      
      // Start real-time updates
      cleanupRealTimeUpdates = timeValidationService.startRealTimeUpdates((newTimeWindow) => {
        timeWindow.value = newTimeWindow
      })
    } catch (error) {
      console.error('Failed to initialize time validation:', error)
    }
  }

  /**
   * Validate current time selection
   */
  const validateTimes = async () => {
    if (!startTime.value || !endTime.value) {
      validationResult.value = null
      realTimeStatus.value = null
      return
    }

    isValidating.value = true
    
    try {
      // Get real-time status for immediate feedback
      realTimeStatus.value = await timeValidationService.getRealTimeStatus(
        startTime.value,
        endTime.value
      )

      // Perform comprehensive validation
      validationResult.value = await timeValidationService.validateWithServer(
        startTime.value,
        endTime.value
      )
    } catch (error) {
      console.error('Validation failed:', error)
      validationResult.value = {
        valid: false,
        errors: ['Validation failed. Please try again.'],
        warnings: []
      }
    } finally {
      isValidating.value = false
    }
  }

  /**
   * Get disabled dates configuration for date picker
   */
  const getDisabledDates = async () => {
    return await timeValidationService.getDisabledDates()
  }

  /**
   * Get suggested time slots
   */
  const getSuggestedTimes = async (duration = 2) => {
    return await timeValidationService.getSuggestedTimes(duration)
  }

  /**
   * Check if a specific time is within the 24-hour window
   */
  const isWithin24Hours = (dateTime) => {
    if (!timeWindow.value || !dateTime) return false
    const date = new Date(dateTime)
    return date <= timeWindow.value.latest && date > timeWindow.value.currentTime
  }

  /**
   * Get the maximum allowed date/time
   */
  const getMaxDateTime = () => {
    return timeWindow.value?.latest || null
  }

  /**
   * Get the minimum allowed date/time
   */
  const getMinDateTime = () => {
    return timeWindow.value?.earliest || null
  }

  /**
   * Format validation errors for display
   */
  const getFormattedErrors = () => {
    if (!validationResult.value?.errors) return []
    
    return validationResult.value.errors.map(error => ({
      message: error,
      type: 'error'
    }))
  }

  /**
   * Format validation warnings for display
   */
  const getFormattedWarnings = () => {
    if (!validationResult.value?.warnings) return []
    
    return validationResult.value.warnings.map(warning => ({
      message: warning,
      type: 'warning'
    }))
  }

  /**
   * Get all validation messages (errors + warnings)
   */
  const getAllMessages = () => {
    return [
      ...getFormattedErrors(),
      ...getFormattedWarnings()
    ]
  }

  /**
   * Check if current selection is valid
   */
  const isValid = computed(() => {
    return validationResult.value?.valid === true
  })

  /**
   * Check if current selection is within 24-hour window
   */
  const isWithinWindow = computed(() => {
    return validationResult.value?.within24h === true
  })

  /**
   * Get validation status for UI feedback
   */
  const validationStatus = computed(() => {
    if (isValidating.value) return 'validating'
    if (!validationResult.value) return 'none'
    if (validationResult.value.valid) return 'valid'
    return 'invalid'
  })

  /**
   * Get time window info for display
   */
  const timeWindowInfo = computed(() => {
    if (!timeWindow.value) return null
    
    return {
      earliest: timeValidationService.formatDateTime(timeWindow.value.earliest),
      latest: timeValidationService.formatDateTime(timeWindow.value.latest),
      current: timeValidationService.formatDateTime(timeWindow.value.currentTime),
      windowHours: timeWindow.value.windowHours,
      bufferMinutes: timeWindow.value.bufferMinutes
    }
  })

  /**
   * Get duration info
   */
  const durationInfo = computed(() => {
    if (!startTime.value || !endTime.value) return null
    
    const start = new Date(startTime.value)
    const end = new Date(endTime.value)
    const duration = end - start
    
    if (duration <= 0) return null
    
    const hours = Math.floor(duration / (60 * 60 * 1000))
    const minutes = Math.floor((duration % (60 * 60 * 1000)) / (60 * 1000))
    
    return { hours, minutes, total: duration }
  })

  /**
   * Set time values and trigger validation
   */
  const setTimes = (start, end) => {
    startTime.value = start
    endTime.value = end
  }

  /**
   * Clear validation state
   */
  const clearValidation = () => {
    validationResult.value = null
    realTimeStatus.value = null
  }

  /**
   * Reset all state
   */
  const reset = () => {
    startTime.value = null
    endTime.value = null
    clearValidation()
  }

  // Watch for time changes and validate automatically
  watch([startTime, endTime], () => {
    validateTimes()
  }, { deep: true })

  // Lifecycle hooks
  onMounted(() => {
    initialize()
  })

  onUnmounted(() => {
    if (cleanupRealTimeUpdates) {
      cleanupRealTimeUpdates()
    }
  })

  return {
    // State
    timeWindow,
    validationResult,
    isValidating,
    realTimeStatus,
    startTime,
    endTime,
    
    // Computed
    isValid,
    isWithinWindow,
    validationStatus,
    timeWindowInfo,
    durationInfo,
    
    // Methods
    initialize,
    validateTimes,
    getDisabledDates,
    getSuggestedTimes,
    isWithin24Hours,
    getMaxDateTime,
    getMinDateTime,
    getFormattedErrors,
    getFormattedWarnings,
    getAllMessages,
    setTimes,
    clearValidation,
    reset
  }
}