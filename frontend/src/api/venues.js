/**
 * Venues API Service
 */
import { apiClient } from './client'

export const venueAPI = {
  /**
   * Get list of venues
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  list(params = {}) {
    return apiClient.get('/api/venues/', { params })
  },

  /**
   * Get venue by ID
   * @param {string} id - Venue ID
   * @returns {Promise} API response
   */
  get(id) {
    return apiClient.get(`/api/venues/${id}/`)
  },

  /**
   * Create new venue (admin only)
   * @param {Object} data - Venue data
   * @returns {Promise} API response
   */
  create(data) {
    return apiClient.post('/api/venues/', data)
  },

  /**
   * Update venue (admin only)
   * @param {string} id - Venue ID
   * @param {Object} data - Updated data
   * @returns {Promise} API response
   */
  update(id, data) {
    return apiClient.patch(`/api/venues/${id}/`, data)
  },

  /**
   * Delete venue (admin only)
   * @param {string} id - Venue ID
   * @returns {Promise} API response
   */
  delete(id) {
    return apiClient.delete(`/api/venues/${id}/`)
  },

  /**
   * Check venue availability
   * @param {Object} data - Availability query data
   * @returns {Promise} API response
   */
  checkAvailability(data) {
    return apiClient.post('/api/venues/check_availability/', data)
  },

  /**
   * Get venue usage statistics
   * @returns {Promise} API response
   */
  getUsageStatistics() {
    return apiClient.get('/api/venues/usage_statistics/')
  },

  /**
   * Get current reservations for a venue
   * @param {string} id - Venue ID
   * @returns {Promise} API response
   */
  getCurrentReservations(id) {
    return apiClient.get(`/api/venues/${id}/current_reservations/`)
  },

  /**
   * Get venues by location
   * @param {string} locationId - Location ID
   * @param {Object} params - Additional parameters
   * @returns {Promise} API response
   */
  getByLocation(locationId, params = {}) {
    return this.list({
      ...params,
      location_id: locationId
    })
  },

  /**
   * Get available venues for time range
   * @param {Object} timeRange - Start and end time
   * @param {string} locationId - Optional location filter
   * @returns {Promise} API response
   */
  getAvailableVenues(timeRange, locationId = null) {
    const data = {
      start_time: timeRange.startTime,
      end_time: timeRange.endTime
    }
    
    if (locationId) {
      data.location_id = locationId
    }
    
    return this.checkAvailability(data)
  },

  /**
   * Get venue capacity information
   * @param {string} id - Venue ID
   * @returns {Promise} API response
   */
  getCapacityInfo(id) {
    return this.getCurrentReservations(id).then(response => ({
      ...response,
      data: {
        ...response.data,
        available_capacity: response.data.venue.capacity - response.data.current_reservations.length
      }
    }))
  }
}

export default venueAPI