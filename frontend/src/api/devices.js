/**
 * Devices API Service
 */
import { apiClient } from './client'

export const deviceAPI = {
  /**
   * Get list of devices
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  async list(params = {}) {
    return apiClient.get('/api/devices/', { params })
  },

  /**
   * Get device by ID
   * @param {string} id - Device ID
   * @returns {Promise} API response
   */
  async getById(id) {
    return apiClient.get(`/api/devices/${id}/`)
  },

  /**
   * Search devices
   * @param {string} query - Search query
   * @param {Object} filters - Additional filters
   * @returns {Promise} API response
   */
  async search(query, filters = {}) {
    return apiClient.get('/api/devices/search/', {
      params: { q: query, ...filters }
    })
  },

  /**
   * Check device availability
   * @param {string} id - Device ID
   * @param {Object} timeRange - Time range to check
   * @returns {Promise} API response
   */
  async checkAvailability(id, params) {
    return apiClient.get(`/api/devices/${id}/availability/`, {
      params
    })
  },

  /**
   * Get device statistics
   * @param {string} id - Device ID
   * @returns {Promise} API response
   */
  async getStatistics(id) {
    return apiClient.get(`/api/devices/${id}/statistics/`)
  },

  /**
   * Get popular devices
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  getPopular(params = {}) {
    return this.list({
      ...params,
      ordering: '-reservation_count'
    })
  },

  /**
   * Get recent devices
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  getRecent(params = {}) {
    return this.list({
      ...params,
      ordering: '-created_at'
    })
  },

  /**
   * Get available devices for time range
   * @param {Object} timeRange - Time range
   * @param {Object} filters - Additional filters
   * @returns {Promise} API response
   */
  getAvailable(timeRange, filters = {}) {
    return this.list({
      ...filters,
      available_from: timeRange.startTime,
      available_to: timeRange.endTime,
      status: 'available'
    })
  }
}

export default deviceAPI