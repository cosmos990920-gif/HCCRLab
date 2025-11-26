/**
 * Categories API Service
 */
import { apiClient } from './client'

export const categoryAPI = {
  /**
   * Get list of device categories
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  async list(params = {}) {
    return apiClient.get('/api/device-categories/', { params })
  },

  /**
   * Get category by ID
   * @param {string} id - Category ID
   * @returns {Promise} API response
   */
  async getById(id) {
    return apiClient.get(`/api/device-categories/${id}/`)
  },

  /**
   * Create new category (admin only)
   * @param {Object} data - Category data
   * @returns {Promise} API response
   */
  async create(data) {
    return apiClient.post('/api/device-categories/', data)
  },

  /**
   * Update category (admin only)
   * @param {string} id - Category ID
   * @param {Object} data - Updated data
   * @returns {Promise} API response
   */
  async update(id, data) {
    return apiClient.patch(`/api/device-categories/${id}/`, data)
  },

  /**
   * Delete category (admin only)
   * @param {string} id - Category ID
   * @returns {Promise} API response
   */
  async remove(id) {
    return apiClient.delete(`/api/device-categories/${id}/`)
  },

  /**
   * Get category statistics
   * @param {string} id - Category ID
   * @returns {Promise} API response
   */
  async getStatistics(id) {
    return apiClient.get(`/api/device-categories/${id}/statistics/`)
  }
}

export default categoryAPI