/**
 * Computer Rentals API Service
 */
import { apiClient } from './client'

export const computerRentalAPI = {
  /**
   * Get list of computer rentals
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  list(params = {}) {
    return apiClient.get('/api/computer-rentals/', { params })
  },

  /**
   * Get computer rental by ID
   * @param {string} id - Rental ID
   * @returns {Promise} API response
   */
  get(id) {
    return apiClient.get(`/api/computer-rentals/${id}/`)
  },

  /**
   * Create new computer rental
   * @param {Object} data - Rental data
   * @returns {Promise} API response
   */
  create(data) {
    return apiClient.post('/api/computer-rentals/', data)
  },

  /**
   * Update computer rental
   * @param {string} id - Rental ID
   * @param {Object} data - Updated data
   * @returns {Promise} API response
   */
  update(id, data) {
    return apiClient.patch(`/api/computer-rentals/${id}/`, data)
  },

  /**
   * Delete computer rental
   * @param {string} id - Rental ID
   * @returns {Promise} API response
   */
  delete(id) {
    return apiClient.delete(`/api/computer-rentals/${id}/`)
  },

  /**
   * Check available computers
   * @param {Object} data - Availability query data
   * @returns {Promise} API response
   */
  checkAvailability(data) {
    return apiClient.post('/api/computer-rentals/available_computers/', data)
  },

  /**
   * Calculate rental cost
   * @param {Object} data - Cost calculation data
   * @returns {Promise} API response
   */
  calculateCost(data) {
    return apiClient.post('/api/computer-rentals/calculate_cost/', data)
  },

  /**
   * Update rental status (admin only)
   * @param {string} id - Rental ID
   * @param {Object} data - Status update data
   * @returns {Promise} API response
   */
  updateStatus(id, data) {
    return apiClient.post(`/api/computer-rentals/${id}/update_status/`, data)
  },

  /**
   * Get rental statistics
   * @returns {Promise} API response
   */
  getStatistics() {
    return apiClient.get('/api/computer-rentals/rental_statistics/')
  },

  /**
   * Get user's computer rentals
   * @param {Object} params - Query parameters
   * @returns {Promise} API response
   */
  getUserRentals(params = {}) {
    return this.list({
      ...params,
      user: 'current' // Backend will filter by current user
    })
  },

  /**
   * Cancel computer rental
   * @param {string} id - Rental ID
   * @param {string} reason - Cancellation reason
   * @returns {Promise} API response
   */
  cancel(id, reason = '') {
    return apiClient.post(`/api/computer-rentals/${id}/cancel/`, { reason })
  },

  /**
   * Return computer rental
   * @param {string} id - Rental ID
   * @param {Object} data - Return data
   * @returns {Promise} API response
   */
  returnRental(id, data = {}) {
    return apiClient.post(`/api/computer-rentals/${id}/return/`, data)
  },

  /**
   * Get available computer types
   * @returns {Array} Computer type options
   */
  getComputerTypes() {
    return [
      {
        key: 'laptop_basic',
        name: 'Basic Laptop',
        description: '8GB RAM, Intel i5, 256GB SSD',
        dailyRate: 15.00,
        deposit: 100.00
      },
      {
        key: 'laptop_advanced',
        name: 'Advanced Laptop',
        description: '16GB RAM, Intel i7, NVIDIA GPU, 512GB SSD',
        dailyRate: 25.00,
        deposit: 200.00
      },
      {
        key: 'desktop_basic',
        name: 'Basic Desktop',
        description: '8GB RAM, Intel i5, 256GB SSD',
        dailyRate: 20.00,
        deposit: 150.00
      },
      {
        key: 'desktop_workstation',
        name: 'Workstation Desktop',
        description: '32GB RAM, AMD Ryzen 9, NVIDIA RTX, 1TB SSD',
        dailyRate: 35.00,
        deposit: 300.00
      },
      {
        key: 'tablet',
        name: 'Tablet',
        description: '8GB RAM, 128GB storage, includes stylus',
        dailyRate: 12.00,
        deposit: 150.00
      },
      {
        key: 'chromebook',
        name: 'Chromebook',
        description: '4GB RAM, 64GB storage, Chrome OS',
        dailyRate: 10.00,
        deposit: 80.00
      }
    ]
  },

  /**
   * Extend computer rental
   * @param {string} id - Rental ID
   * @param {Object} data - Extension data
   * @returns {Promise} API response
   */
  extendRental(id, data) {
    return apiClient.post(`/api/computer-rentals/${id}/extend/`, data)
  },

  /**
   * Download rental receipt
   * @param {string} id - Rental ID
   * @returns {Promise} API response with PDF blob
   */
  downloadReceipt(id) {
    return apiClient.get(`/api/computer-rentals/${id}/receipt/`, {
      responseType: 'blob'
    })
  },

  /**
   * Get rental status options
   * @returns {Array} Status options
   */
  getStatusOptions() {
    return [
      { key: 'pending', name: 'Pending Approval', color: 'warning' },
      { key: 'approved', name: 'Approved', color: 'success' },
      { key: 'active', name: 'Active Rental', color: 'primary' },
      { key: 'returned', name: 'Returned', color: 'info' },
      { key: 'overdue', name: 'Overdue', color: 'danger' },
      { key: 'cancelled', name: 'Cancelled', color: 'info' }
    ]
  }
}

export default computerRentalAPI