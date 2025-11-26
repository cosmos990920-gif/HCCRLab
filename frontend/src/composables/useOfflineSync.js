import { ref, computed, reactive, watch } from 'vue'
import { useToast } from './useToast'

/**
 * Offline synchronization composable
 * Handles offline data storage, queue management, and sync when online
 */
export function useOfflineSync() {
  const { showToast } = useToast()
  
  // State management
  const isOnline = ref(navigator.onLine)
  const syncQueue = ref([])
  const offlineData = reactive(new Map())
  const syncInProgress = ref(false)
  const lastSyncTime = ref(null)
  
  // Storage keys
  const STORAGE_KEYS = {
    SYNC_QUEUE: 'offline_sync_queue',
    OFFLINE_DATA: 'offline_data',
    LAST_SYNC: 'last_sync_time'
  }

  // Computed properties
  const hasPendingSync = computed(() => syncQueue.value.length > 0)
  const canSync = computed(() => isOnline.value && !syncInProgress.value)

  /**
   * Initialize offline sync system
   */
  const initOfflineSync = () => {
    // Load persisted data
    loadPersistedData()
    
    // Set up online/offline event listeners
    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)
    
    // Set up periodic sync when online
    if (isOnline.value) {
      startPeriodicSync()
    }
    
    // Watch for queue changes and persist
    watch(syncQueue, persistSyncQueue, { deep: true })
    watch(offlineData, persistOfflineData, { deep: true })
  }

  /**
   * Load persisted data from localStorage
   */
  const loadPersistedData = () => {
    try {
      // Load sync queue
      const persistedQueue = localStorage.getItem(STORAGE_KEYS.SYNC_QUEUE)
      if (persistedQueue) {
        syncQueue.value = JSON.parse(persistedQueue)
      }
      
      // Load offline data
      const persistedData = localStorage.getItem(STORAGE_KEYS.OFFLINE_DATA)
      if (persistedData) {
        const data = JSON.parse(persistedData)
        Object.entries(data).forEach(([key, value]) => {
          offlineData.set(key, value)
        })
      }
      
      // Load last sync time
      const lastSync = localStorage.getItem(STORAGE_KEYS.LAST_SYNC)
      if (lastSync) {
        lastSyncTime.value = new Date(lastSync)
      }
    } catch (error) {
      console.error('Failed to load persisted offline data:', error)
    }
  }

  /**
   * Persist sync queue to localStorage
   */
  const persistSyncQueue = () => {
    try {
      localStorage.setItem(STORAGE_KEYS.SYNC_QUEUE, JSON.stringify(syncQueue.value))
    } catch (error) {
      console.error('Failed to persist sync queue:', error)
    }
  }

  /**
   * Persist offline data to localStorage
   */
  const persistOfflineData = () => {
    try {
      const dataObject = Object.fromEntries(offlineData)
      localStorage.setItem(STORAGE_KEYS.OFFLINE_DATA, JSON.stringify(dataObject))
    } catch (error) {
      console.error('Failed to persist offline data:', error)
    }
  }

  /**
   * Handle online event
   */
  const handleOnline = async () => {
    isOnline.value = true
    showToast('Connection restored. Syncing data...', 'success')
    
    // Start sync process
    await syncPendingOperations()
    startPeriodicSync()
  }

  /**
   * Handle offline event
   */
  const handleOffline = () => {
    isOnline.value = false
    showToast('You are now offline. Changes will be synced when connection is restored.', 'warning', {
      duration: 0,
      showClose: true
    })
    stopPeriodicSync()
  }

  /**
   * Add operation to sync queue
   */
  const queueOperation = (operation) => {
    const queueItem = {
      id: `op_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date().toISOString(),
      operation,
      retryCount: 0,
      maxRetries: 3
    }
    
    syncQueue.value.push(queueItem)
    
    // Try to sync immediately if online
    if (canSync.value) {
      syncPendingOperations()
    }
    
    return queueItem.id
  }

  /**
   * Store data for offline access
   */
  const storeOfflineData = (key, data, options = {}) => {
    const {
      ttl = 24 * 60 * 60 * 1000, // 24 hours default
      priority = 'normal'
    } = options
    
    const offlineItem = {
      data,
      timestamp: Date.now(),
      ttl,
      priority,
      accessed: Date.now()
    }
    
    offlineData.set(key, offlineItem)
  }

  /**
   * Retrieve offline data
   */
  const getOfflineData = (key) => {
    const item = offlineData.get(key)
    if (!item) return null
    
    // Check if data has expired
    if (Date.now() > item.timestamp + item.ttl) {
      offlineData.delete(key)
      return null
    }
    
    // Update access time
    item.accessed = Date.now()
    
    return item.data
  }

  /**
   * Remove offline data
   */
  const removeOfflineData = (key) => {
    offlineData.delete(key)
  }

  /**
   * Clear expired offline data
   */
  const clearExpiredData = () => {
    const now = Date.now()
    const keysToDelete = []
    
    for (const [key, item] of offlineData.entries()) {
      if (now > item.timestamp + item.ttl) {
        keysToDelete.push(key)
      }
    }
    
    keysToDelete.forEach(key => offlineData.delete(key))
    
    return keysToDelete.length
  }

  /**
   * Sync pending operations
   */
  const syncPendingOperations = async () => {
    if (!canSync.value || syncQueue.value.length === 0) {
      return
    }
    
    syncInProgress.value = true
    const successfulSyncs = []
    const failedSyncs = []
    
    try {
      for (const queueItem of [...syncQueue.value]) {
        try {
          await executeOperation(queueItem.operation)
          successfulSyncs.push(queueItem.id)
        } catch (error) {
          console.error('Sync operation failed:', error)
          queueItem.retryCount++
          
          if (queueItem.retryCount >= queueItem.maxRetries) {
            failedSyncs.push(queueItem.id)
          }
        }
      }
      
      // Remove successful and permanently failed operations
      syncQueue.value = syncQueue.value.filter(item => 
        !successfulSyncs.includes(item.id) && !failedSyncs.includes(item.id)
      )
      
      // Update last sync time
      lastSyncTime.value = new Date()
      localStorage.setItem(STORAGE_KEYS.LAST_SYNC, lastSyncTime.value.toISOString())
      
      // Show sync results
      if (successfulSyncs.length > 0) {
        showToast(`Successfully synced ${successfulSyncs.length} operations`, 'success')
      }
      
      if (failedSyncs.length > 0) {
        showToast(`${failedSyncs.length} operations failed to sync and were removed`, 'error')
      }
      
    } catch (error) {
      console.error('Sync process failed:', error)
      showToast('Sync failed. Will retry later.', 'error')
    } finally {
      syncInProgress.value = false
    }
  }

  /**
   * Execute a queued operation
   */
  const executeOperation = async (operation) => {
    const { type, endpoint, method, data, options } = operation
    
    switch (type) {
      case 'api_request':
        // Import API client dynamically to avoid circular dependencies
        const { default: axiosInstance } = await import('@/api/index.js')
        return await axiosInstance({
          method,
          url: endpoint,
          data,
          ...options
        })
      
      case 'custom':
        if (operation.executor && typeof operation.executor === 'function') {
          return await operation.executor()
        }
        throw new Error('Custom operation missing executor function')
      
      default:
        throw new Error(`Unknown operation type: ${type}`)
    }
  }

  /**
   * Create an offline-capable API request
   */
  const createOfflineRequest = (method, endpoint, data = null, options = {}) => {
    const operation = {
      type: 'api_request',
      method: method.toLowerCase(),
      endpoint,
      data,
      options,
      timestamp: new Date().toISOString()
    }
    
    if (isOnline.value) {
      // Execute immediately if online
      return executeOperation(operation)
    } else {
      // Queue for later if offline
      const queueId = queueOperation(operation)
      
      // Return a promise that resolves when the operation is eventually synced
      return new Promise((resolve, reject) => {
        const checkSync = () => {
          const queueItem = syncQueue.value.find(item => item.id === queueId)
          if (!queueItem) {
            // Operation completed successfully
            resolve({ queued: true, queueId })
          } else if (queueItem.retryCount >= queueItem.maxRetries) {
            // Operation failed permanently
            reject(new Error('Operation failed to sync after maximum retries'))
          } else {
            // Still pending, check again later
            setTimeout(checkSync, 1000)
          }
        }
        
        // Start checking after a short delay
        setTimeout(checkSync, 100)
      })
    }
  }

  /**
   * Periodic sync management
   */
  let syncInterval = null
  
  const startPeriodicSync = () => {
    if (syncInterval) return
    
    syncInterval = setInterval(() => {
      if (canSync.value && hasPendingSync.value) {
        syncPendingOperations()
      }
      
      // Clean up expired data
      clearExpiredData()
    }, 30000) // Sync every 30 seconds
  }
  
  const stopPeriodicSync = () => {
    if (syncInterval) {
      clearInterval(syncInterval)
      syncInterval = null
    }
  }

  /**
   * Get sync status information
   */
  const getSyncStatus = () => {
    return {
      isOnline: isOnline.value,
      hasPendingSync: hasPendingSync.value,
      syncInProgress: syncInProgress.value,
      pendingOperations: syncQueue.value.length,
      lastSyncTime: lastSyncTime.value,
      offlineDataCount: offlineData.size
    }
  }

  /**
   * Force sync all pending operations
   */
  const forcSync = async () => {
    if (!isOnline.value) {
      throw new Error('Cannot sync while offline')
    }
    
    return await syncPendingOperations()
  }

  /**
   * Clear all offline data and sync queue
   */
  const clearAllOfflineData = () => {
    syncQueue.value = []
    offlineData.clear()
    lastSyncTime.value = null
    
    // Clear from localStorage
    localStorage.removeItem(STORAGE_KEYS.SYNC_QUEUE)
    localStorage.removeItem(STORAGE_KEYS.OFFLINE_DATA)
    localStorage.removeItem(STORAGE_KEYS.LAST_SYNC)
    
    showToast('All offline data cleared', 'info')
  }

  /**
   * Cleanup function
   */
  const cleanup = () => {
    window.removeEventListener('online', handleOnline)
    window.removeEventListener('offline', handleOffline)
    stopPeriodicSync()
  }

  // Initialize on composable creation
  initOfflineSync()

  return {
    // State
    isOnline: computed(() => isOnline.value),
    hasPendingSync,
    syncInProgress: computed(() => syncInProgress.value),
    lastSyncTime: computed(() => lastSyncTime.value),
    
    // Methods
    queueOperation,
    storeOfflineData,
    getOfflineData,
    removeOfflineData,
    clearExpiredData,
    syncPendingOperations,
    createOfflineRequest,
    getSyncStatus,
    forcSync,
    clearAllOfflineData,
    cleanup
  }
}

/**
 * Global offline sync instance
 */
let globalOfflineSync = null

export function setupGlobalOfflineSync() {
  if (!globalOfflineSync) {
    globalOfflineSync = useOfflineSync()
  }
  return globalOfflineSync
}

export function getGlobalOfflineSync() {
  return globalOfflineSync || setupGlobalOfflineSync()
}