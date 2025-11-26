/**
 * Enhanced Reservations API Service
 */
import { apiClient } from './client'

export const enhancedReservationAPI = {
  /**
   * Get list of enhanced reservations
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  list(params = {}) {
    return apiClient.get('/api/enhanced-reservations/', { params })
  },

  /**
   * Get enhanced reservation by ID
   * @param {string} id - Reservation ID
   * @returns {Promise} API response
   */
  get(id) {
    return apiClient.get(`/api/enhanced-reservations/${id}/`)
  },

  /**
   * Create new enhanced reservation
   * @param {Object} data - Reservation data
   * @returns {Promise} API response
   */
  create(data) {
    return apiClient.post('/api/enhanced-reservations/', data)
  },

  /**
   * Update enhanced reservation
   * @param {string} id - Reservation ID
   * @param {Object} data - Updated data
   * @returns {Promise} API response
   */
  update(id, data) {
    return apiClient.patch(`/api/enhanced-reservations/${id}/`, data)
  },

  /**
   * Delete enhanced reservation
   * @param {string} id - Reservation ID
   * @returns {Promise} API response
   */
  delete(id) {
    return apiClient.delete(`/api/enhanced-reservations/${id}/`)
  },

  /**
   * Update workflow status
   * @param {string} id - Reservation ID
   * @param {Object} data - Status update data
   * @returns {Promise} API response
   */
  updateWorkflowStatus(id, data) {
    return apiClient.post(`/api/enhanced-reservations/${id}/update_workflow_status/`, data)
  },

  /**
   * Select venue for reservation
   * @param {string} id - Reservation ID
   * @param {Object} data - Venue selection data
   * @returns {Promise} API response
   */
  selectVenue(id, data) {
    return apiClient.post(`/api/enhanced-reservations/${id}/select_venue/`, data)
  },

  /**
   * Get workflow statistics
   * @returns {Promise} API response
   */
  getWorkflowStatistics() {
    return apiClient.get('/api/enhanced-reservations/workflow_statistics/')
  },

  /**
   * Get user's enhanced reservations
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  getUserReservations(params = {}) {
    return this.list({
      ...params,
      user: 'current' // Backend will filter by current user
    })
  },

  /**
   * Cancel enhanced reservation
   * @param {string} id - Reservation ID
   * @param {string} reason - Cancellation reason
   * @returns {Promise} API response
   */
  cancel(id, reason = '') {
    return apiClient.post(`/api/enhanced-reservations/${id}/cancel/`, { reason })
  },

  /**
   * Get reservation conflicts
   * @param {Object} data - Time and device data
   * @returns {Promise} API response
   */
  checkConflicts(data) {
    return apiClient.post('/api/enhanced-reservations/check_conflicts/', data)
  },

  /**
   * Validate reservation time against 24-hour limit
   * @param {Object} data - Time validation data
   * @returns {Promise} API response
   */
  validateTime(data) {
    return apiClient.post('/api/enhanced-reservations/validate_time/', data)
  },

  /**
   * Get available time window for reservations
   * @returns {Promise} API response
   */
  getAvailableTimeWindow() {
    return apiClient.get('/api/enhanced-reservations/available_time_window/')
  }
}

export default enhancedReservationAPI