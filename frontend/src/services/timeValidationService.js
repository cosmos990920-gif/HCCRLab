/**
 * Time validation service for the enhanced reservation system.
 * Handles 24-hour time limit validation and real-time time checks.
 */

import enhancedReservationAPI from '../api/enhancedReservations'

class TimeValidationService {
  constructor() {
    this.timeWindow = null
    this.lastUpdate = null
    this.updateInterval = 60000 // Update every minute
  }

  /**
   * Get the current available time window from the server
   */
  async getAvailableTimeWindow() {
    try {
      const response = await enhancedReservationAPI.getAvailableTimeWindow()
      // Normalize to 7-day window regardless of server default
      const now = new Date(response.data.current_time)
      const earliest = new Date(response.data.earliest)
      const latest7d = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000)
      this.timeWindow = {
        earliest,
        latest: latest7d,
        currentTime: now,
        windowHours: 7 * 24,
        bufferMinutes: response.data.buffer_minutes
      }
      this.lastUpdate = new Date()
      return this.timeWindow
    } catch (error) {
      console.error('Failed to get available time window:', error)
      // Fallback to client-side calculation
      return this.calculateClientTimeWindow()
    }
  }

  /**
   * Calculate time window on client side as fallback
   */
  calculateClientTimeWindow() {
    const now = new Date()
    const earliest = new Date(now.getTime() + 15 * 60 * 1000) // 15 minutes buffer
    const latest = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000) // 7 days

    this.timeWindow = {
      earliest,
      latest,
      currentTime: now,
      windowHours: 7 * 24,
      bufferMinutes: 15
    }
    this.lastUpdate = new Date()
    return this.timeWindow
  }

  /**
   * Check if time window needs updating
   */
  needsUpdate() {
    if (!this.lastUpdate || !this.timeWindow) return true
    const timeSinceUpdate = new Date() - this.lastUpdate
    return timeSinceUpdate > this.updateInterval
  }

  /**
   * Get cached or fresh time window
   */
  async getCurrentTimeWindow() {
    if (this.needsUpdate()) {
      await this.getAvailableTimeWindow()
    }
    return this.timeWindow
  }

  /**
   * Validate a single datetime against 24-hour limit
   */
  async validateDateTime(dateTime) {
    const timeWindow = await this.getCurrentTimeWindow()
    const date = new Date(dateTime)
    
    const errors = []
    const warnings = []

    // Check if in the past
    if (date <= timeWindow.currentTime) {
      errors.push('Please select a future time for your reservation')
    }

    // Check if beyond 7-day limit
    if (date > timeWindow.latest) {
      errors.push(`Reservations can only be made within 7 days. Please select a time before ${this.formatDateTime(timeWindow.latest)}`)
    }

    // Check if too soon (within buffer)
    if (date < timeWindow.earliest) {
      warnings.push(`Please allow at least ${timeWindow.bufferMinutes} minutes before your reservation starts`)
    }

    return {
      valid: errors.length === 0,
      errors,
      warnings,
      // Keep field name for compatibility; semantics: within 7-day limit
      within24h: date <= timeWindow.latest && date > timeWindow.currentTime
    }
  }

  /**
   * Validate a time range (start and end times)
   */
  async validateTimeRange(startTime, endTime) {
    const timeWindow = await this.getCurrentTimeWindow()
    const start = new Date(startTime)
    const end = new Date(endTime)
    
    const errors = []
    const warnings = []

    // Validate individual times
    const startValidation = await this.validateDateTime(startTime)
    const endValidation = await this.validateDateTime(endTime)

    errors.push(...startValidation.errors)
    errors.push(...endValidation.errors)
    warnings.push(...startValidation.warnings)
    warnings.push(...endValidation.warnings)

    // Check time range logic
    if (end <= start) {
      errors.push('End time must be after start time')
    }

    // Check duration limits
    const duration = end - start
    const maxDuration = 7 * 24 * 60 * 60 * 1000 // 7 days in milliseconds
    const minDuration = 30 * 60 * 1000 // 30 minutes in milliseconds

    if (duration > maxDuration) {
      errors.push('Reservation duration cannot exceed 7 days')
    }

    if (duration < minDuration) {
      errors.push('Reservation duration must be at least 30 minutes')
    }

    return {
      valid: errors.length === 0,
      errors: [...new Set(errors)], // Remove duplicates
      warnings: [...new Set(warnings)],
      // Keep field name for compatibility; semantics: within 7-day limit
      within24h: startValidation.within24h && endValidation.within24h,
      duration: {
        hours: Math.floor(duration / (60 * 60 * 1000)),
        minutes: Math.floor((duration % (60 * 60 * 1000)) / (60 * 1000))
      }
    }
  }

  /**
   * Validate reservation time with server
   */
  async validateWithServer(startTime, endTime) {
    try {
      const response = await enhancedReservationAPI.validateTime({
        start_time: startTime,
        end_time: endTime
      })

      return {
        valid: response.data.valid,
        within24h: response.data.within_24h,
        errors: response.data.errors || [],
        warnings: [],
        suggestions: response.data.suggestions || [],
        timeWindow: {
          earliest: new Date(response.data.time_window.earliest),
          latest: new Date(response.data.time_window.latest),
          currentTime: new Date(response.data.time_window.current_time)
        }
      }
    } catch (error) {
      console.error('Server validation failed:', error)
      // Fallback to client-side validation
      return await this.validateTimeRange(startTime, endTime)
    }
  }

  /**
   * Get disabled dates for date picker
   */
  async getDisabledDates() {
    const timeWindow = await this.getCurrentTimeWindow()
    const today = new Date()
    const maxDate = new Date(timeWindow.latest)

    return {
      // Disable past dates
      disabledDate: (date) => {
        return date < today || date > maxDate
      },
      // Disable past times for today
      disabledTime: (date) => {
        const selectedDate = new Date(date)
        const isToday = selectedDate.toDateString() === today.toDateString()
        
        if (isToday) {
          const currentHour = timeWindow.currentTime.getHours()
          const currentMinute = timeWindow.currentTime.getMinutes()
          
          return {
            disabledHours: () => Array.from({ length: currentHour }, (_, i) => i),
            disabledMinutes: (hour) => {
              if (hour === currentHour) {
                return Array.from({ length: currentMinute + timeWindow.bufferMinutes }, (_, i) => i)
              }
              return []
            }
          }
        }
        return {}
      }
    }
  }

  /**
   * Get suggested times within the valid window
   */
  async getSuggestedTimes(duration = 2) {
    const timeWindow = await this.getCurrentTimeWindow()
    const suggestions = []
    
    // Start from the earliest available time
    let currentTime = new Date(timeWindow.earliest)
    const durationMs = duration * 60 * 60 * 1000 // Convert hours to milliseconds
    
    // Generate suggestions every 2 hours
    while (currentTime < timeWindow.latest) {
      const endTime = new Date(currentTime.getTime() + durationMs)
      
      if (endTime <= timeWindow.latest) {
        suggestions.push({
          start: new Date(currentTime),
          end: new Date(endTime),
          label: `${this.formatTime(currentTime)} - ${this.formatTime(endTime)}`
        })
      }
      
      // Move to next 2-hour slot
      currentTime = new Date(currentTime.getTime() + 2 * 60 * 60 * 1000)
    }
    
    return suggestions.slice(0, 6) // Return max 6 suggestions
  }

  /**
   * Format datetime for display
   */
  formatDateTime(date) {
    return new Intl.DateTimeFormat('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false
    }).format(new Date(date))
  }

  /**
   * Format time for display
   */
  formatTime(date) {
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      hour12: false
    }).format(new Date(date))
  }

  /**
   * Get real-time validation status
   */
  async getRealTimeStatus(startTime, endTime) {
    if (!startTime || !endTime) {
      return { valid: false, message: 'Please select both start and end times' }
    }

    const validation = await this.validateTimeRange(startTime, endTime)
    
    if (!validation.valid) {
      return {
        valid: false,
        message: validation.errors[0],
        type: 'error'
      }
    }

    if (validation.warnings.length > 0) {
      return {
        valid: true,
        message: validation.warnings[0],
        type: 'warning'
      }
    }

    return {
      valid: true,
      message: `Duration: ${validation.duration.hours}h ${validation.duration.minutes}m`,
      type: 'success'
    }
  }

  /**
   * Start real-time updates
   */
  startRealTimeUpdates(callback) {
    const updateInterval = setInterval(async () => {
      await this.getAvailableTimeWindow()
      if (callback) callback(this.timeWindow)
    }, this.updateInterval)

    return () => clearInterval(updateInterval)
  }
}

// Export singleton instance
export default new TimeValidationService()