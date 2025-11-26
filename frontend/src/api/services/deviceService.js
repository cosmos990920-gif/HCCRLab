import { useApi } from '@/composables/useApi'

/**
 * Device service with integrated loading states, error handling, and offline support
 */
export function useDeviceService() {
  const { devices } = useApi()

  /**
   * Get all devices with filtering and pagination
   */
  const getDevices = async (filters = {}, options = {}) => {
    const params = {
      page: filters.page || 1,
      page_size: filters.pageSize || 20,
      search: filters.search || '',
      category: filters.category || '',
      location: filters.location || '',
      status: filters.status || '',
      ordering: filters.ordering || '-created_at'
    }

    // Remove empty parameters
    Object.keys(params).forEach(key => {
      if (!params[key]) delete params[key]
    })

    return await devices.getAll(params, {
      loadingKey: 'device-list',
      loadingMessage: 'Loading devices...',
      useOfflineCache: true,
      ...options
    })
  }

  /**
   * Get device by ID with detailed information
   */
  const getDevice = async (id, options = {}) => {
    return await devices.getById(id, {
      loadingKey: `device-${id}`,
      loadingMessage: 'Loading device details...',
      useOfflineCache: true,
      ...options
    })
  }

  /**
   * Search devices with advanced filtering
   */
  const searchDevices = async (query, filters = {}, options = {}) => {
    if (!query || query.trim().length < 2) {
      throw new Error('Search query must be at least 2 characters long')
    }

    return await devices.search(query, filters, {
      loadingKey: 'device-search',
      loadingMessage: 'Searching devices...',
      useOfflineCache: true,
      ...options
    })
  }

  /**
   * Get device categories for filtering
   */
  const getCategories = async (options = {}) => {
    return await devices.getCategories({
      loadingKey: 'device-categories',
      loadingMessage: 'Loading categories...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
      ...options
    })
  }

  /**
   * Get device locations for filtering
   */
  const getLocations = async (options = {}) => {
    return await devices.getLocations({
      loadingKey: 'device-locations',
      loadingMessage: 'Loading locations...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
      ...options
    })
  }

  /**
   * Check device availability for a specific time range
   */
  const checkAvailability = async (deviceId, startTime, endTime, options = {}) => {
    if (!deviceId || !startTime || !endTime) {
      throw new Error('Device ID, start time, and end time are required')
    }

    if (new Date(startTime) >= new Date(endTime)) {
      throw new Error('Start time must be before end time')
    }

    return await devices.checkAvailability(deviceId, startTime, endTime, {
      loadingKey: `device-availability-${deviceId}`,
      loadingMessage: 'Checking availability...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Get device usage statistics
   */
  const getDeviceStatistics = async (deviceId, options = {}) => {
    return await devices.getUsageStatistics(deviceId, {
      loadingKey: `device-stats-${deviceId}`,
      loadingMessage: 'Loading statistics...',
      useOfflineCache: true,
      offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
      ...options
    })
  }

  /**
   * Get popular devices based on usage
   */
  const getPopularDevices = async (limit = 10, options = {}) => {
    return await getDevices({
      ordering: '-reservation_count',
      page_size: limit
    }, {
      loadingKey: 'popular-devices',
      loadingMessage: 'Loading popular devices...',
      useOfflineCache: true,
      offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
      ...options
    })
  }

  /**
   * Get recently added devices
   */
  const getRecentDevices = async (limit = 10, options = {}) => {
    return await getDevices({
      ordering: '-created_at',
      page_size: limit
    }, {
      loadingKey: 'recent-devices',
      loadingMessage: 'Loading recent devices...',
      useOfflineCache: true,
      offlineCacheTTL: 5 * 60 * 1000, // 5 minutes
      ...options
    })
  }

  /**
   * Get available devices for a specific time range
   */
  const getAvailableDevices = async (startTime, endTime, filters = {}, options = {}) => {
    const params = {
      ...filters,
      available_from: startTime,
      available_to: endTime,
      status: 'available'
    }

    return await getDevices(params, {
      loadingKey: 'available-devices',
      loadingMessage: 'Finding available devices...',
      useOfflineCache: true,
      offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Get device recommendations based on user history
   */
  const getRecommendedDevices = async (limit = 5, options = {}) => {
    // This would typically use a recommendation algorithm
    // For now, return popular devices in categories the user has used
    return await getPopularDevices(limit, {
      loadingKey: 'recommended-devices',
      loadingMessage: 'Loading recommendations...',
      useOfflineCache: true,
      offlineCacheTTL: 15 * 60 * 1000, // 15 minutes
      ...options
    })
  }

  return {
    // Core methods
    getDevices,
    getDevice,
    searchDevices,
    getCategories,
    getLocations,
    checkAvailability,
    getDeviceStatistics,
    
    // Convenience methods
    getPopularDevices,
    getRecentDevices,
    getAvailableDevices,
    getRecommendedDevices
  }
}

export default useDeviceService