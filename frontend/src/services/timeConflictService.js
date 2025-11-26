/**
 * Time Conflict Detection Service
 * Time conflict detection service - frontend API wrapper
 */

import apiClient from './api'

class TimeConflictService {
  /**
   * Check combined time conflicts for device and venue
   * @param {Object} params - conflict detection params
   * @param {string} params.device_id - device ID
   * @param {string} params.venue_id - venue ID (optional)
   * @param {string} params.start_time - start time (ISO)
   * @param {string} params.end_time - end time (ISO)
   * @param {string} params.exclude_reservation_id - exclude reservation ID (for updates)
   * @returns {Promise<Object>} conflict result
   */
  async checkComprehensiveConflicts(params) {
    try {
      const response = await apiClient.post('/api/reservations/check_conflicts/', params)
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error checking comprehensive conflicts:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to check conflicts',
        details: error.response?.data
      }
    }
  }

  /**
   * Check device time conflicts
   * @param {string} deviceId - device ID
   * @param {string} startTime - start time
   * @param {string} endTime - end time
   * @param {string} excludeReservationId - exclude reservation ID
   * @returns {Promise<Object>} device conflict result
   */
  async checkDeviceConflicts(deviceId, startTime, endTime, excludeReservationId = null) {
    return this.checkComprehensiveConflicts({
      device_id: deviceId,
      start_time: startTime,
      end_time: endTime,
      exclude_reservation_id: excludeReservationId
    })
  }

  /**
   * Check venue time conflicts
   * @param {Object} params - venue conflict params
   * @returns {Promise<Object>} venue conflict result
   */
  async checkVenueConflicts(params) {
    try {
      const response = await apiClient.post('/api/enhanced-reservations/check_venue_conflicts/', params)
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error checking venue conflicts:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to check venue conflicts',
        details: error.response?.data
      }
    }
  }

  /**
   * Get real-time conflict status
   * @param {string} deviceId - device ID
   * @param {string} venueId - venue ID (optional)
   * @returns {Promise<Object>} real-time status
   */
  async getRealTimeStatus(deviceId, venueId = null) {
    try {
      const params = { device_id: deviceId }
      if (venueId) {
        params.venue_id = venueId
      }

      const response = await apiClient.get('/api/reservations/real_time_status/', { params })
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error getting real-time status:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to get real-time status',
        details: error.response?.data
      }
    }
  }

  /**
   * Find alternatives (time slots or device)
   * @param {Object} params - find params
   * @returns {Promise<Object>} alternatives
   */
  async findAlternatives(params) {
    try {
      const response = await apiClient.post('/api/reservations/find_alternatives/', params)
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error finding alternatives:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to find alternatives',
        details: error.response?.data
      }
    }
  }

  /**
   * Find alternative venues
   * @param {Object} params - find params
   * @returns {Promise<Object>} alternative venues
   */
  async findAlternativeVenues(params) {
    try {
      const response = await apiClient.post('/api/enhanced-reservations/find_alternative_venues/', params)
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error finding alternative venues:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to find alternative venues',
        details: error.response?.data
      }
    }
  }

  /**
   * Get detailed conflict analysis for a reservation
   * @param {string} enhancedReservationId - enhanced reservation ID
   * @returns {Promise<Object>} conflict analysis result
   */
  async getConflictAnalysis(enhancedReservationId) {
    try {
      const response = await apiClient.get(`/api/enhanced-reservations/${enhancedReservationId}/conflict_analysis/`)
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      console.error('Error getting conflict analysis:', error)
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to get conflict analysis',
        details: error.response?.data
      }
    }
  }

  /**
   * Real-time time conflict check (for form validation)
   * @param {Object} reservationData - reservation data
   * @param {Function} onConflictDetected - conflict callback
   * @param {Function} onNoConflict - no-conflict callback
   * @returns {Promise<void>}
   */
  async validateReservationTime(reservationData, onConflictDetected, onNoConflict) {
    if (!reservationData.device_id || !reservationData.start_time || !reservationData.end_time) {
      return
    }

    const result = await this.checkComprehensiveConflicts({
      device_id: reservationData.device_id,
      venue_id: reservationData.venue_id,
      start_time: reservationData.start_time,
      end_time: reservationData.end_time,
      exclude_reservation_id: reservationData.exclude_reservation_id
    })

    if (result.success) {
      if (result.data.has_conflict) {
        onConflictDetected(result.data)
      } else {
        onNoConflict(result.data)
      }
    } else {
      console.error('Validation error:', result.error)
    }
  }

  /**
   * Format conflict info to user-friendly text
   * @param {Object} conflictData - conflict data
   * @returns {Array<string>} formatted messages
   */
  formatConflictMessages(conflictData) {
    const messages = []

    if (conflictData.device_conflicts?.has_conflict) {
      const deviceConflicts = conflictData.device_conflicts.conflicts
      messages.push(`Device has ${deviceConflicts.length} conflicting reservation(s):`)
      
      deviceConflicts.forEach(conflict => {
        const startTime = new Date(conflict.start_time).toLocaleString()
        const endTime = new Date(conflict.end_time).toLocaleString()
        messages.push(`• ${conflict.user_name}: ${startTime} - ${endTime} (${conflict.purpose})`)
      })
    }

    if (conflictData.venue_conflicts?.has_conflict) {
      const venueConflicts = conflictData.venue_conflicts.conflicts
      messages.push(`Venue has ${venueConflicts.length} conflicting reservation(s):`)
      
      venueConflicts.forEach(conflict => {
        const startTime = new Date(conflict.start_time).toLocaleString()
        const endTime = new Date(conflict.end_time).toLocaleString()
        messages.push(`• ${conflict.user_name} (${conflict.device_name}): ${startTime} - ${endTime}`)
      })
    }

    return messages
  }

  /**
   * Format suggestions
   * @param {Array} suggestions - suggestions list
   * @returns {Array<Object>} formatted suggestions
   */
  formatSuggestions(suggestions) {
    return suggestions.map(suggestion => ({
      ...suggestion,
      formatted_time: suggestion.suggested_start_time && suggestion.suggested_end_time
        ? `${new Date(suggestion.suggested_start_time).toLocaleTimeString()} - ${new Date(suggestion.suggested_end_time).toLocaleTimeString()}`
        : null,
      priority_class: this.getPriorityClass(suggestion.priority)
    }))
  }

  /**
   * Get CSS class for priority
   * @param {string} priority - priority
   * @returns {string} CSS class name
   */
  getPriorityClass(priority) {
    switch (priority) {
      case 'high':
        return 'priority-high'
      case 'medium':
        return 'priority-medium'
      case 'low':
        return 'priority-low'
      default:
        return 'priority-normal'
    }
  }

  /**
   * Check if time is within business hours
   * @param {Date} startTime - start time
   * @param {Date} endTime - end time
   * @returns {Object} result
   */
  validateBusinessHours(startTime, endTime) {
    const start = new Date(startTime)
    const end = new Date(endTime)
    
    // Business hours: Mon-Fri 9:00-18:00
    const isWeekday = start.getDay() >= 1 && start.getDay() <= 5
    const startHour = start.getHours()
    const endHour = end.getHours()
    
    const isValidTime = startHour >= 9 && endHour <= 18
    const isSameDay = start.toDateString() === end.toDateString()
    
    return {
      isValid: isWeekday && isValidTime && isSameDay,
      errors: [
        ...(!isWeekday ? ['Reservations are only allowed on weekdays'] : []),
        ...(!isValidTime ? ['Reservations must be between 9:00 AM and 6:00 PM'] : []),
        ...(!isSameDay ? ['Reservation must start and end on the same day'] : [])
      ]
    }
  }

  /**
   * Check whether reservation duration is reasonable
   * @param {Date} startTime - start time
   * @param {Date} endTime - end time
   * @param {number} maxHours - max hours
   * @returns {Object} result
   */
  validateDuration(startTime, endTime, maxHours = 8) {
    const start = new Date(startTime)
    const end = new Date(endTime)
    const durationHours = (end - start) / (1000 * 60 * 60)
    
    const minDuration = 0.5 // 30 minutes
    const isValidDuration = durationHours >= minDuration && durationHours <= maxHours
    
    return {
      isValid: isValidDuration,
      duration: durationHours,
      errors: [
        ...(durationHours < minDuration ? ['Minimum reservation duration is 30 minutes'] : []),
        ...(durationHours > maxHours ? [`Maximum reservation duration is ${maxHours} hours`] : [])
      ]
    }
  }

  /**
   * Check if within 24-hour limit
   * @param {Date} startTime - start time
   * @returns {Object} result
   */
  validate24HourLimit(startTime) {
    const now = new Date()
    const start = new Date(startTime)
    const hoursFromNow = (start - now) / (1000 * 60 * 60)
    
    const isWithin24Hours = hoursFromNow <= 24 && hoursFromNow > 0
    
    return {
      isValid: isWithin24Hours,
      hoursFromNow: hoursFromNow,
      errors: [
        ...(hoursFromNow <= 0 ? ['Cannot reserve past time'] : []),
        ...(hoursFromNow > 24 ? ['Reservations can only be made within 24 hours'] : [])
      ]
    }
  }

  /**
   * Comprehensive validation for reservation time
   * @param {Object} reservationData - reservation data
   * @returns {Object} result
   */
  validateReservationData(reservationData) {
    const { start_time, end_time, device } = reservationData
    
    if (!start_time || !end_time) {
      return {
        isValid: false,
        errors: ['Start time and end time are required']
      }
    }

    const startTime = new Date(start_time)
    const endTime = new Date(end_time)

    // Basic time validation
    if (startTime >= endTime) {
      return {
        isValid: false,
        errors: ['End time must be after start time']
      }
    }

    // 24-hour limit validation
    const hourLimitCheck = this.validate24HourLimit(startTime)
    
    // Business hours validation
    const businessHoursCheck = this.validateBusinessHours(startTime, endTime)
    
    // 时长验证
    const maxHours = device?.max_reservation_hours || 8
    const durationCheck = this.validateDuration(startTime, endTime, maxHours)

    const allErrors = [
      ...hourLimitCheck.errors,
      ...businessHoursCheck.errors,
      ...durationCheck.errors
    ]

    return {
      isValid: allErrors.length === 0,
      errors: allErrors,
      details: {
        hourLimit: hourLimitCheck,
        businessHours: businessHoursCheck,
        duration: durationCheck
      }
    }
  }
}

// Create singleton instance
const timeConflictService = new TimeConflictService()

export default timeConflictService