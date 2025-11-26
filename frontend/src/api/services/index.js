// Export all API services
export { default as useDeviceService } from './deviceService'
export { default as useReservationService } from './reservationService'
export { default as useFeedbackService } from './feedbackService'
export { default as useNotificationService } from './notificationService'

// Re-export composables for convenience
export { useApi } from '@/composables/useApi'
export { useAuth } from '@/composables/useAuth'
export { useOfflineSync } from '@/composables/useOfflineSync'
export { useErrorHandling } from '@/composables/useErrorHandling'
export { useLoadingState } from '@/composables/useLoadingState'
export { useToast } from '@/composables/useToast'

/**
 * Initialize all API services and set up global state
 */
export async function initializeApiServices() {
  try {
    // Initialize global composables
    const { setupGlobalToast } = await import('@/composables/useToast')
    const { setupGlobalOfflineSync } = await import('@/composables/useOfflineSync')
    const { setupGlobalApi } = await import('@/composables/useApi')
    
    // Set up global instances
    setupGlobalToast()
    setupGlobalOfflineSync()
    setupGlobalApi()
    
    // Initialize authentication
    const { useAuth } = await import('@/composables/useAuth')
    const auth = useAuth()
    await auth.initAuth()
    
    // Initialize notifications if user is authenticated
    if (auth.isAuthenticated.value) {
      const { useNotificationService } = await import('./notificationService')
      const notificationService = useNotificationService()
      await notificationService.initializeNotifications()
    }
    
    console.log('API services initialized successfully')
    return true
    
  } catch (error) {
    console.error('Failed to initialize API services:', error)
    return false
  }
}

/**
 * Get all API services in a single object
 */
export function useAllApiServices() {
  const deviceService = useDeviceService()
  const reservationService = useReservationService()
  const feedbackService = useFeedbackService()
  const notificationService = useNotificationService()
  
  return {
    devices: deviceService,
    reservations: reservationService,
    feedback: feedbackService,
    notifications: notificationService
  }
}

/**
 * Create a service factory for dependency injection
 */
export function createApiServiceFactory() {
  const services = new Map()
  
  const getService = (serviceName) => {
    if (services.has(serviceName)) {
      return services.get(serviceName)
    }
    
    let service
    switch (serviceName) {
      case 'devices':
        service = useDeviceService()
        break
      case 'reservations':
        service = useReservationService()
        break
      case 'feedback':
        service = useFeedbackService()
        break
      case 'notifications':
        service = useNotificationService()
        break
      default:
        throw new Error(`Unknown service: ${serviceName}`)
    }
    
    services.set(serviceName, service)
    return service
  }
  
  const clearServices = () => {
    services.clear()
  }
  
  return {
    getService,
    clearServices,
    hasService: (name) => services.has(name),
    getServiceNames: () => Array.from(services.keys())
  }
}

// Global service factory instance
let globalServiceFactory = null

export function getGlobalServiceFactory() {
  if (!globalServiceFactory) {
    globalServiceFactory = createApiServiceFactory()
  }
  return globalServiceFactory
}

/**
 * Utility function to get a specific service
 */
export function getApiService(serviceName) {
  const factory = getGlobalServiceFactory()
  return factory.getService(serviceName)
}

/**
 * Health check for all API services
 */
export async function checkApiHealth() {
  const healthStatus = {
    overall: 'healthy',
    services: {},
    timestamp: new Date().toISOString()
  }
  
  try {
    // Test basic API connectivity
    const { api } = await import('@/api/index')
    
    // Test each service
    const services = ['devices', 'reservations', 'feedback', 'notifications']
    
    for (const serviceName of services) {
      try {
        const service = getApiService(serviceName)
        
        // Perform a lightweight test operation
        switch (serviceName) {
          case 'devices':
            await service.getCategories({ showErrorToast: false })
            break
          case 'reservations':
            await service.getReservations({ page_size: 1 }, { showErrorToast: false })
            break
          case 'feedback':
            await service.getFeedbackCategories({ showErrorToast: false })
            break
          case 'notifications':
            await service.getUnreadCount({ showErrorToast: false })
            break
        }
        
        healthStatus.services[serviceName] = 'healthy'
      } catch (error) {
        console.error(`Health check failed for ${serviceName}:`, error)
        healthStatus.services[serviceName] = 'unhealthy'
        healthStatus.overall = 'degraded'
      }
    }
    
  } catch (error) {
    console.error('API health check failed:', error)
    healthStatus.overall = 'unhealthy'
  }
  
  return healthStatus
}

/**
 * Clear all cached data across services
 */
export async function clearAllCaches() {
  try {
    // Clear API cache
    const { CacheManager } = await import('@/api/index')
    const cacheManager = new CacheManager()
    cacheManager.clear()
    
    // Clear offline sync data
    const { getGlobalOfflineSync } = await import('@/composables/useOfflineSync')
    const offlineSync = getGlobalOfflineSync()
    offlineSync.clearAllOfflineData()
    
    // Clear service factory
    const factory = getGlobalServiceFactory()
    factory.clearServices()
    
    console.log('All caches cleared successfully')
    return true
    
  } catch (error) {
    console.error('Failed to clear caches:', error)
    return false
  }
}

/**
 * Export configuration and utilities
 */
export const API_CONFIG = {
  // Service configuration
  services: {
    devices: {
      cacheTTL: 5 * 60 * 1000, // 5 minutes
      retryAttempts: 3
    },
    reservations: {
      cacheTTL: 1 * 60 * 1000, // 1 minute
      retryAttempts: 3
    },
    feedback: {
      cacheTTL: 2 * 60 * 1000, // 2 minutes
      retryAttempts: 2
    },
    notifications: {
      cacheTTL: 30 * 1000, // 30 seconds
      retryAttempts: 2,
      pollInterval: 30 * 1000 // 30 seconds
    }
  },
  
  // Global configuration
  global: {
    timeout: 30000, // 30 seconds
    retryDelay: 1000, // 1 second
    maxRetries: 3,
    offlineSupport: true,
    cacheEnabled: true
  }
}