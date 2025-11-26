/**
 * Business Time Rules Service
 * 
 * Handles API calls for business time rule management including
 * working hours, holidays, and special time restrictions.
 */

import apiClient from './apiClient'

class BusinessTimeRulesService {
  constructor() {
    this.baseURL = '/api/business-time-rules'
  }

  // Working Hours Management
  async getWorkingHours() {
    try {
      const response = await apiClient.get(`${this.baseURL}/working_hours/`)
      return response
    } catch (error) {
      console.error('Error fetching working hours:', error)
      throw error
    }
  }

  async updateWorkingHours(config) {
    try {
      const response = await apiClient.post(`${this.baseURL}/working_hours/`, config)
      return response
    } catch (error) {
      console.error('Error updating working hours:', error)
      throw error
    }
  }

  // Holiday Management
  async getHolidays(year = new Date().getFullYear()) {
    try {
      const response = await apiClient.get(`${this.baseURL}/holidays/`, {
        params: { year }
      })
      return response
    } catch (error) {
      console.error('Error fetching holidays:', error)
      throw error
    }
  }

  async addHoliday(holidayData) {
    try {
      const response = await apiClient.post(`${this.baseURL}/holidays/add/`, holidayData)
      return response
    } catch (error) {
      console.error('Error adding holiday:', error)
      throw error
    }
  }

  async removeHoliday(holidayId) {
    try {
      const response = await apiClient.delete(`${this.baseURL}/holidays/${holidayId}/remove/`)
      return response
    } catch (error) {
      console.error('Error removing holiday:', error)
      throw error
    }
  }

  // Business Time Rules CRUD
  async getRules(params = {}) {
    try {
      const response = await apiClient.get(`${this.baseURL}/`, { params })
      return response
    } catch (error) {
      console.error('Error fetching business time rules:', error)
      throw error
    }
  }

  async getRule(ruleId) {
    try {
      const response = await apiClient.get(`${this.baseURL}/${ruleId}/`)
      return response
    } catch (error) {
      console.error('Error fetching business time rule:', error)
      throw error
    }
  }

  async createRule(ruleData) {
    try {
      const response = await apiClient.post(`${this.baseURL}/`, ruleData)
      return response
    } catch (error) {
      console.error('Error creating business time rule:', error)
      throw error
    }
  }

  async updateRule(ruleId, ruleData) {
    try {
      const response = await apiClient.put(`${this.baseURL}/${ruleId}/`, ruleData)
      return response
    } catch (error) {
      console.error('Error updating business time rule:', error)
      throw error
    }
  }

  async deleteRule(ruleId) {
    try {
      const response = await apiClient.delete(`${this.baseURL}/${ruleId}/`)
      return response
    } catch (error) {
      console.error('Error deleting business time rule:', error)
      throw error
    }
  }

  // Special Rules Management
  async getSpecialRules(params = {}) {
    try {
      const response = await apiClient.get(`${this.baseURL}/`, {
        params: {
          ...params,
          rule_type__in: 'special_hours,maintenance_window,blackout_period'
        }
      })
      return response
    } catch (error) {
      console.error('Error fetching special rules:', error)
      throw error
    }
  }

  async createMaintenanceWindow(data) {
    try {
      const ruleData = {
        ...data,
        rule_type: 'maintenance_window',
        allows_reservations: false,
        priority: 1
      }
      const response = await apiClient.post(`${this.baseURL}/`, ruleData)
      return response
    } catch (error) {
      console.error('Error creating maintenance window:', error)
      throw error
    }
  }

  async createBlackoutPeriod(data) {
    try {
      const ruleData = {
        ...data,
        rule_type: 'blackout_period',
        allows_reservations: false,
        priority: 1
      }
      const response = await apiClient.post(`${this.baseURL}/`, ruleData)
      return response
    } catch (error) {
      console.error('Error creating blackout period:', error)
      throw error
    }
  }

  async createSpecialHours(data) {
    try {
      const ruleData = {
        ...data,
        rule_type: 'special_hours',
        allows_reservations: true,
        priority: 2
      }
      const response = await apiClient.post(`${this.baseURL}/`, ruleData)
      return response
    } catch (error) {
      console.error('Error creating special hours:', error)
      throw error
    }
  }

  // Rule Validation and Conflicts
  async validateRule(ruleData) {
    try {
      const response = await apiClient.post(`${this.baseURL}/validate/`, ruleData)
      return response
    } catch (error) {
      console.error('Error validating rule:', error)
      throw error
    }
  }

  async getRuleConflicts() {
    try {
      const response = await apiClient.get(`${this.baseURL}/conflicts/`)
      return response
    } catch (error) {
      console.error('Error fetching rule conflicts:', error)
      throw error
    }
  }

  async resolveConflict(conflictId, resolution) {
    try {
      const response = await apiClient.post(`${this.baseURL}/conflicts/${conflictId}/resolve/`, {
        resolution
      })
      return response
    } catch (error) {
      console.error('Error resolving conflict:', error)
      throw error
    }
  }

  // Time Validation for Reservations
  async validateReservationTime(deviceId, venueId, startTime, endTime) {
    try {
      const response = await apiClient.post(`${this.baseURL}/validate_reservation_time/`, {
        device_id: deviceId,
        venue_id: venueId,
        start_time: startTime,
        end_time: endTime
      })
      return response
    } catch (error) {
      console.error('Error validating reservation time:', error)
      throw error
    }
  }

  async getAvailableTimeSlots(deviceId, date, durationHours = 1, venueId = null) {
    try {
      const response = await apiClient.get(`${this.baseURL}/available_time_slots/`, {
        params: {
          device_id: deviceId,
          date: date,
          duration_hours: durationHours,
          venue_id: venueId
        }
      })
      return response
    } catch (error) {
      console.error('Error fetching available time slots:', error)
      throw error
    }
  }

  // Rule Summary and Statistics
  async getActiveRulesSummary() {
    try {
      const response = await apiClient.get(`${this.baseURL}/active_rules_summary/`)
      return response
    } catch (error) {
      console.error('Error fetching active rules summary:', error)
      throw error
    }
  }

  async getRuleStatistics(startDate, endDate) {
    try {
      const response = await apiClient.get(`${this.baseURL}/statistics/`, {
        params: {
          start_date: startDate,
          end_date: endDate
        }
      })
      return response
    } catch (error) {
      console.error('Error fetching rule statistics:', error)
      throw error
    }
  }

  // Time Rule Exceptions
  async getExceptions(ruleId = null) {
    try {
      const params = ruleId ? { rule_id: ruleId } : {}
      const response = await apiClient.get('/api/time-rule-exceptions/', { params })
      return response
    } catch (error) {
      console.error('Error fetching time rule exceptions:', error)
      throw error
    }
  }

  async createException(exceptionData) {
    try {
      const response = await apiClient.post('/api/time-rule-exceptions/', exceptionData)
      return response
    } catch (error) {
      console.error('Error creating time rule exception:', error)
      throw error
    }
  }

  async updateException(exceptionId, exceptionData) {
    try {
      const response = await apiClient.put(`/api/time-rule-exceptions/${exceptionId}/`, exceptionData)
      return response
    } catch (error) {
      console.error('Error updating time rule exception:', error)
      throw error
    }
  }

  async deleteException(exceptionId) {
    try {
      const response = await apiClient.delete(`/api/time-rule-exceptions/${exceptionId}/`)
      return response
    } catch (error) {
      console.error('Error deleting time rule exception:', error)
      throw error
    }
  }

  // Utility Methods
  formatTimeForAPI(timeString) {
    // Convert time string to API format
    if (!timeString) return null
    
    // Handle both HH:MM and HH:MM:SS formats
    const parts = timeString.split(':')
    if (parts.length === 2) {
      return `${timeString}:00`
    }
    return timeString
  }

  formatDateForAPI(dateString) {
    // Convert date string to API format (YYYY-MM-DD)
    if (!dateString) return null
    
    const date = new Date(dateString)
    return date.toISOString().split('T')[0]
  }

  formatDateTimeForAPI(dateTimeString) {
    // Convert datetime string to API format
    if (!dateTimeString) return null
    
    const date = new Date(dateTimeString)
    return date.toISOString()
  }

  parseAPITime(timeString) {
    // Parse API time format to display format
    if (!timeString) return ''
    
    return timeString.substring(0, 5) // Extract HH:MM from HH:MM:SS
  }

  parseAPIDate(dateString) {
    // Parse API date format to display format
    if (!dateString) return ''
    
    return dateString // API already returns YYYY-MM-DD
  }

  parseAPIDateTime(dateTimeString) {
    // Parse API datetime format to display format
    if (!dateTimeString) return ''
    
    const date = new Date(dateTimeString)
    return date.toISOString().slice(0, 16) // Extract YYYY-MM-DDTHH:MM
  }

  // Rule Type Helpers
  getRuleTypeOptions() {
    return [
      { value: 'working_hours', label: 'Working Hours', icon: 'fas fa-clock' },
      { value: 'holiday', label: 'Holiday', icon: 'fas fa-calendar-alt' },
      { value: 'special_hours', label: 'Special Hours', icon: 'fas fa-star' },
      { value: 'maintenance_window', label: 'Maintenance Window', icon: 'fas fa-tools' },
      { value: 'blackout_period', label: 'Blackout Period', icon: 'fas fa-ban' }
    ]
  }

  getPriorityOptions() {
    return [
      { value: 1, label: 'Highest', color: '#dc2626' },
      { value: 2, label: 'High', color: '#ea580c' },
      { value: 3, label: 'Normal', color: '#059669' },
      { value: 4, label: 'Low', color: '#0284c7' },
      { value: 5, label: 'Lowest', color: '#6b7280' }
    ]
  }

  getWeekdayOptions() {
    return [
      { value: 0, label: 'Monday', short: 'Mon' },
      { value: 1, label: 'Tuesday', short: 'Tue' },
      { value: 2, label: 'Wednesday', short: 'Wed' },
      { value: 3, label: 'Thursday', short: 'Thu' },
      { value: 4, label: 'Friday', short: 'Fri' },
      { value: 5, label: 'Saturday', short: 'Sat' },
      { value: 6, label: 'Sunday', short: 'Sun' }
    ]
  }

  // Validation Helpers
  validateTimeRange(startTime, endTime) {
    if (!startTime || !endTime) {
      return { valid: false, error: 'Both start and end times are required' }
    }

    const start = new Date(`2000-01-01T${startTime}:00`)
    const end = new Date(`2000-01-01T${endTime}:00`)

    if (start >= end) {
      return { valid: false, error: 'End time must be after start time' }
    }

    const hours = (end - start) / (1000 * 60 * 60)
    if (hours > 24) {
      return { valid: false, error: 'Time range cannot exceed 24 hours' }
    }

    return { valid: true }
  }

  validateDateRange(startDate, endDate) {
    if (!startDate) {
      return { valid: false, error: 'Start date is required' }
    }

    if (endDate && new Date(startDate) > new Date(endDate)) {
      return { valid: false, error: 'End date must be after start date' }
    }

    return { valid: true }
  }

  validateRuleName(name, existingRules = []) {
    if (!name || name.trim().length === 0) {
      return { valid: false, error: 'Rule name is required' }
    }

    if (name.trim().length < 3) {
      return { valid: false, error: 'Rule name must be at least 3 characters long' }
    }

    if (existingRules.some(rule => rule.name.toLowerCase() === name.toLowerCase())) {
      return { valid: false, error: 'A rule with this name already exists' }
    }

    return { valid: true }
  }
}

// Create and export a singleton instance
const businessTimeRulesService = new BusinessTimeRulesService()
export { businessTimeRulesService }
export default businessTimeRulesService