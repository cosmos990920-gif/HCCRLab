import apiClient from './apiClient'

class ComputerInventoryService {
  /**
   * Get computer inventory
   */
  async getInventory(params = {}) {
    try {
      const response = await apiClient.get('/computer-inventory/', { params })
      return response.data
    } catch (error) {
      console.error('Error fetching computer inventory:', error)
      throw error
    }
  }

  /**
   * Add new computer to inventory
   */
  async addComputer(computerData) {
    try {
      const response = await apiClient.post('/computer-inventory/', computerData)
      return response.data
    } catch (error) {
      console.error('Error adding computer:', error)
      throw error
    }
  }

  /**
   * Update computer in inventory
   */
  async updateComputer(computerId, computerData) {
    try {
      const response = await apiClient.patch(`/computer-inventory/${computerId}/`, computerData)
      return response.data
    } catch (error) {
      console.error('Error updating computer:', error)
      throw error
    }
  }

  /**
   * Remove computer from inventory
   */
  async removeComputer(computerId) {
    try {
      const response = await apiClient.delete(`/computer-inventory/${computerId}/`)
      return response.data
    } catch (error) {
      console.error('Error removing computer:', error)
      throw error
    }
  }

  /**
   * Update computer status
   */
  async updateComputerStatus(computerId, status, notes = '') {
    try {
      const response = await apiClient.post(`/computer-inventory/${computerId}/update-status/`, {
        status,
        notes
      })
      return response.data
    } catch (error) {
      console.error('Error updating computer status:', error)
      throw error
    }
  }

  /**
   * Get computer availability
   */
  async getComputerAvailability(params = {}) {
    try {
      const response = await apiClient.get('/computer-inventory/availability/', { params })
      return response.data
    } catch (error) {
      console.error('Error fetching computer availability:', error)
      throw error
    }
  }

  /**
   * Get inventory statistics
   */
  async getInventoryStatistics() {
    try {
      const response = await apiClient.get('/computer-inventory/statistics/')
      return response.data
    } catch (error) {
      console.error('Error fetching inventory statistics:', error)
      throw error
    }
  }

  /**
   * Bulk update computer statuses
   */
  async bulkUpdateStatus(computerIds, status, notes = '') {
    try {
      const response = await apiClient.post('/computer-inventory/bulk-update-status/', {
        computer_ids: computerIds,
        status,
        notes
      })
      return response.data
    } catch (error) {
      console.error('Error bulk updating computer status:', error)
      throw error
    }
  }

  /**
   * Get computer usage history
   */
  async getComputerUsageHistory(computerId, params = {}) {
    try {
      const response = await apiClient.get(`/computer-inventory/${computerId}/usage-history/`, { params })
      return response.data
    } catch (error) {
      console.error('Error fetching computer usage history:', error)
      throw error
    }
  }

  /**
   * Schedule computer maintenance
   */
  async scheduleMaintenanceWindow(computerId, maintenanceData) {
    try {
      const response = await apiClient.post(`/computer-inventory/${computerId}/schedule-maintenance/`, maintenanceData)
      return response.data
    } catch (error) {
      console.error('Error scheduling maintenance:', error)
      throw error
    }
  }

  /**
   * Get maintenance schedule
   */
  async getMaintenanceSchedule(params = {}) {
    try {
      const response = await apiClient.get('/computer-inventory/maintenance-schedule/', { params })
      return response.data
    } catch (error) {
      console.error('Error fetching maintenance schedule:', error)
      throw error
    }
  }

  /**
   * Export inventory report
   */
  async exportInventoryReport(format = 'csv', params = {}) {
    try {
      const response = await apiClient.get('/computer-inventory/export/', {
        params: { ...params, format },
        responseType: 'blob'
      })
      return response.data
    } catch (error) {
      console.error('Error exporting inventory report:', error)
      throw error
    }
  }

  /**
   * Get computer types and specifications
   */
  async getComputerTypes() {
    try {
      const response = await apiClient.get('/computer-inventory/types/')
      return response.data
    } catch (error) {
      console.error('Error fetching computer types:', error)
      throw error
    }
  }

  /**
   * Update inventory settings
   */
  async updateInventorySettings(settings) {
    try {
      const response = await apiClient.post('/computer-inventory/settings/', settings)
      return response.data
    } catch (error) {
      console.error('Error updating inventory settings:', error)
      throw error
    }
  }

  /**
   * Get inventory settings
   */
  async getInventorySettings() {
    try {
      const response = await apiClient.get('/computer-inventory/settings/')
      return response.data
    } catch (error) {
      console.error('Error fetching inventory settings:', error)
      throw error
    }
  }

  /**
   * Check computer conflicts
   */
  async checkComputerConflicts(computerId, startDate, endDate) {
    try {
      const response = await apiClient.post(`/computer-inventory/${computerId}/check-conflicts/`, {
        start_date: startDate,
        end_date: endDate
      })
      return response.data
    } catch (error) {
      console.error('Error checking computer conflicts:', error)
      throw error
    }
  }

  /**
   * Reserve computer for maintenance
   */
  async reserveForMaintenance(computerId, maintenanceData) {
    try {
      const response = await apiClient.post(`/computer-inventory/${computerId}/reserve-maintenance/`, maintenanceData)
      return response.data
    } catch (error) {
      console.error('Error reserving computer for maintenance:', error)
      throw error
    }
  }

  /**
   * Release computer from maintenance
   */
  async releaseFromMaintenance(computerId, notes = '') {
    try {
      const response = await apiClient.post(`/computer-inventory/${computerId}/release-maintenance/`, {
        notes
      })
      return response.data
    } catch (error) {
      console.error('Error releasing computer from maintenance:', error)
      throw error
    }
  }

  /**
   * Get low stock alerts
   */
  async getLowStockAlerts() {
    try {
      const response = await apiClient.get('/computer-inventory/low-stock-alerts/')
      return response.data
    } catch (error) {
      console.error('Error fetching low stock alerts:', error)
      throw error
    }
  }

  /**
   * Get utilization metrics
   */
  async getUtilizationMetrics(params = {}) {
    try {
      const response = await apiClient.get('/computer-inventory/utilization-metrics/', { params })
      return response.data
    } catch (error) {
      console.error('Error fetching utilization metrics:', error)
      throw error
    }
  }

  /**
   * Predict maintenance needs
   */
  async predictMaintenanceNeeds(computerId) {
    try {
      const response = await apiClient.get(`/computer-inventory/${computerId}/predict-maintenance/`)
      return response.data
    } catch (error) {
      console.error('Error predicting maintenance needs:', error)
      throw error
    }
  }

  /**
   * Get computer performance metrics
   */
  async getComputerPerformanceMetrics(computerId, params = {}) {
    try {
      const response = await apiClient.get(`/computer-inventory/${computerId}/performance-metrics/`, { params })
      return response.data
    } catch (error) {
      console.error('Error fetching computer performance metrics:', error)
      throw error
    }
  }

  /**
   * Update computer specifications
   */
  async updateComputerSpecifications(computerId, specifications) {
    try {
      const response = await apiClient.patch(`/computer-inventory/${computerId}/specifications/`, {
        specifications
      })
      return response.data
    } catch (error) {
      console.error('Error updating computer specifications:', error)
      throw error
    }
  }

  /**
   * Get computer rental history
   */
  async getComputerRentalHistory(computerId, params = {}) {
    try {
      const response = await apiClient.get(`/computer-inventory/${computerId}/rental-history/`, { params })
      return response.data
    } catch (error) {
      console.error('Error fetching computer rental history:', error)
      throw error
    }
  }

  /**
   * Generate QR code for computer
   */
  async generateComputerQRCode(computerId) {
    try {
      const response = await apiClient.get(`/computer-inventory/${computerId}/qr-code/`, {
        responseType: 'blob'
      })
      return response.data
    } catch (error) {
      console.error('Error generating QR code:', error)
      throw error
    }
  }

  /**
   * Scan computer QR code
   */
  async scanComputerQRCode(qrData) {
    try {
      const response = await apiClient.post('/computer-inventory/scan-qr/', {
        qr_data: qrData
      })
      return response.data
    } catch (error) {
      console.error('Error scanning QR code:', error)
      throw error
    }
  }
}

export const computerInventoryService = new ComputerInventoryService()
export default computerInventoryService