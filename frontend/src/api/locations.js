/**
 * Locations API Service
 */
import { apiClient } from './client'

export const locationAPI = {
  /**
   * Get list of locations
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  list(params = {}) {
    return apiClient.get('/locations/', { params })
  },

  /**
   * Get location by ID
   * @param {string} id - Location ID
   * @returns {Promise} API response
   */
  get(id) {
    return apiClient.get(`/locations/${id}/`)
  },

  /**
   * Get location details with image
   * @param {string} id - Location ID
   * @returns {Promise} API response
   */
  getDetails(id) {
    return apiClient.get(`/locations/${id}/details/`)
  },

  /**
   * Upload location image
   * @param {string} id - Location ID
   * @param {FormData} formData - Location image data
   * @returns {Promise} API response
   */
  uploadImage(id, formData) {
    return apiClient.post(`/locations/${id}/upload_image/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * Remove location image
   * @param {string} id - Location ID
   * @returns {Promise} API response
   */
  removeImage(id) {
    return apiClient.delete(`/locations/${id}/remove_image/`)
  },

  /**
   * Get locations with images
   * @returns {Promise} API response
   */
  getWithImages() {
    return apiClient.get('/locations/with_images/')
  },

  /**
   * Get location statistics
   * @param {string} id - Location ID
   * @returns {Promise} API response
   */
  getStatistics(id) {
    return apiClient.get(`/locations/${id}/statistics/`)
  }
}

export default locationAPI