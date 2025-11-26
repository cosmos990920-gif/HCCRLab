import { useApi } from '@/composables/useApi'
import { ref, computed } from 'vue'

/**
 * Notification service with integrated loading states, error handling, and offline support
 */
export function useNotificationService() {
  const { notifications } = useApi()
  
  // Local state for real-time updates
  const unreadCount = ref(0)
  const recentNotifications = ref([])

  /**
   * Get all notifications with filtering and pagination
   */
  const getNotifications = async (filters = {}, options = {}) => {
    const params = {
      page: filters.page || 1,
      page_size: filters.pageSize || 20,
      is_read: filters.isRead,
      type: filters.type || '',
      priority: filters.priority || '',
      ordering: filters.ordering || '-created_at'
    }

    // Remove empty parameters
    Object.keys(params).forEach(key => {
      if (params[key] === undefined || params[key] === '') delete params[key]
    })

    const result = await notifications.getAll(params, {
      loadingKey: 'notifications-list',
      loadingMessage: 'Loading notifications...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 1000, // 30 seconds
      ...options
    })

    // Update local state
    if (filters.page === 1 || !filters.page) {
      recentNotifications.value = result.results || result
    }

    return result
  }

  /**
   * Get unread notification count
   */
  const getUnreadCount = async (options = {}) => {
    const result = await notifications.getUnreadCount({
      loadingKey: 'notifications-unread-count',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 1000, // 30 seconds
      ...options
    })

    // Update local state
    unreadCount.value = result.count || result

    return result
  }

  /**
   * Mark notification as read
   */
  const markAsRead = async (id, options = {}) => {
    const result = await notifications.markAsRead(id, {
      loadingKey: `notification-read-${id}`,
      ...options
    })

    // Update local state
    const notification = recentNotifications.value.find(n => n.id === id)
    if (notification && !notification.is_read) {
      notification.is_read = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    }

    return result
  }

  /**
   * Mark all notifications as read
   */
  const markAllAsRead = async (options = {}) => {
    const result = await notifications.markAllAsRead({
      loadingKey: 'notifications-mark-all-read',
      loadingMessage: 'Marking all as read...',
      successMessage: 'All notifications marked as read',
      showSuccessToast: true,
      ...options
    })

    // Update local state
    recentNotifications.value.forEach(notification => {
      notification.is_read = true
    })
    unreadCount.value = 0

    return result
  }

  /**
   * Delete notification
   */
  const deleteNotification = async (id, options = {}) => {
    const result = await notifications.delete(id, {
      loadingKey: `notification-delete-${id}`,
      loadingMessage: 'Deleting notification...',
      ...options
    })

    // Update local state
    const index = recentNotifications.value.findIndex(n => n.id === id)
    if (index > -1) {
      const notification = recentNotifications.value[index]
      if (!notification.is_read) {
        unreadCount.value = Math.max(0, unreadCount.value - 1)
      }
      recentNotifications.value.splice(index, 1)
    }

    return result
  }

  /**
   * Get notification preferences
   */
  const getPreferences = async (options = {}) => {
    return await notifications.getPreferences({
      loadingKey: 'notification-preferences',
      loadingMessage: 'Loading notification preferences...',
      useOfflineCache: true,
      offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
      ...options
    })
  }

  /**
   * Update notification preferences
   */
  const updatePreferences = async (preferences, options = {}) => {
    return await notifications.updatePreferences(preferences, {
      loadingKey: 'notification-preferences-update',
      loadingMessage: 'Updating preferences...',
      successMessage: 'Notification preferences updated successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Get unread notifications
   */
  const getUnreadNotifications = async (options = {}) => {
    return await getNotifications({
      isRead: false,
      pageSize: 50 // Get more unread notifications
    }, {
      loadingKey: 'unread-notifications',
      loadingMessage: 'Loading unread notifications...',
      ...options
    })
  }

  /**
   * Get recent notifications (last 24 hours)
   */
  const getRecentNotifications = async (hours = 24, options = {}) => {
    const since = new Date(Date.now() - (hours * 60 * 60 * 1000))
    
    return await getNotifications({
      since: since.toISOString(),
      pageSize: 20
    }, {
      loadingKey: 'recent-notifications',
      loadingMessage: 'Loading recent notifications...',
      useOfflineCache: true,
      offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Get notifications by type
   */
  const getNotificationsByType = async (type, options = {}) => {
    return await getNotifications({
      type,
      pageSize: 50
    }, {
      loadingKey: `notifications-${type}`,
      loadingMessage: `Loading ${type} notifications...`,
      useOfflineCache: true,
      offlineCacheTTL: 5 * 60 * 1000, // 5 minutes
      ...options
    })
  }

  /**
   * Get high priority notifications
   */
  const getHighPriorityNotifications = async (options = {}) => {
    return await getNotifications({
      priority: 'high',
      pageSize: 20
    }, {
      loadingKey: 'high-priority-notifications',
      loadingMessage: 'Loading important notifications...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Bulk mark notifications as read
   */
  const bulkMarkAsRead = async (notificationIds, options = {}) => {
    const promises = notificationIds.map(id => markAsRead(id, { ...options, showSuccessToast: false }))
    
    try {
      await Promise.all(promises)
      
      if (options.showSuccessToast !== false) {
        const { showToast } = await import('@/composables/useToast')
        showToast(`${notificationIds.length} notifications marked as read`, 'success')
      }
      
      return { success: true, count: notificationIds.length }
    } catch (error) {
      console.error('Bulk mark as read failed:', error)
      throw error
    }
  }

  /**
   * Bulk delete notifications
   */
  const bulkDeleteNotifications = async (notificationIds, options = {}) => {
    const promises = notificationIds.map(id => deleteNotification(id, { ...options, showSuccessToast: false }))
    
    try {
      await Promise.all(promises)
      
      if (options.showSuccessToast !== false) {
        const { showToast } = await import('@/composables/useToast')
        showToast(`${notificationIds.length} notifications deleted`, 'success')
      }
      
      return { success: true, count: notificationIds.length }
    } catch (error) {
      console.error('Bulk delete failed:', error)
      throw error
    }
  }

  /**
   * Clear old notifications (older than specified days)
   */
  const clearOldNotifications = async (days = 30, options = {}) => {
    const cutoffDate = new Date(Date.now() - (days * 24 * 60 * 60 * 1000))
    
    // Get old notifications
    const oldNotifications = await getNotifications({
      before: cutoffDate.toISOString(),
      pageSize: 100
    }, { showErrorToast: false })

    if (!oldNotifications.results || oldNotifications.results.length === 0) {
      const { showToast } = await import('@/composables/useToast')
      showToast('No old notifications to clear', 'info')
      return { success: true, count: 0 }
    }

    const notificationIds = oldNotifications.results.map(n => n.id)
    return await bulkDeleteNotifications(notificationIds, {
      ...options,
      showSuccessToast: true
    })
  }

  /**
   * Get notification summary
   */
  const getNotificationSummary = async (options = {}) => {
    try {
      const [unreadResult, recentResult] = await Promise.all([
        getUnreadCount({ showErrorToast: false }),
        getRecentNotifications(24, { showErrorToast: false })
      ])

      const summary = {
        unreadCount: unreadResult.count || unreadResult,
        recentCount: recentResult.results ? recentResult.results.length : recentResult.length,
        hasHighPriority: false,
        types: {}
      }

      // Analyze recent notifications
      const recent = recentResult.results || recentResult
      if (Array.isArray(recent)) {
        recent.forEach(notification => {
          if (notification.priority === 'high') {
            summary.hasHighPriority = true
          }
          
          const type = notification.type || 'general'
          summary.types[type] = (summary.types[type] || 0) + 1
        })
      }

      return summary
    } catch (error) {
      console.error('Failed to get notification summary:', error)
      return {
        unreadCount: 0,
        recentCount: 0,
        hasHighPriority: false,
        types: {}
      }
    }
  }

  /**
   * Set up real-time notification updates (if WebSocket is available)
   */
  const setupRealTimeUpdates = () => {
    // This would typically connect to a WebSocket for real-time updates
    // For now, we'll use polling as a fallback
    const pollInterval = setInterval(async () => {
      try {
        await getUnreadCount({ showErrorToast: false })
      } catch (error) {
        console.error('Failed to poll notification count:', error)
      }
    }, 30000) // Poll every 30 seconds

    return () => {
      clearInterval(pollInterval)
    }
  }

  /**
   * Initialize notification service
   */
  const initializeNotifications = async () => {
    try {
      // Load initial data
      await Promise.all([
        getUnreadCount({ showErrorToast: false }),
        getRecentNotifications(24, { showErrorToast: false })
      ])

      // Set up real-time updates
      const cleanup = setupRealTimeUpdates()

      return cleanup
    } catch (error) {
      console.error('Failed to initialize notifications:', error)
      return () => {} // Return empty cleanup function
    }
  }

  return {
    // State
    unreadCount: computed(() => unreadCount.value),
    recentNotifications: computed(() => recentNotifications.value),
    
    // Core methods
    getNotifications,
    getUnreadCount,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    
    // Preferences
    getPreferences,
    updatePreferences,
    
    // Filtered queries
    getUnreadNotifications,
    getRecentNotifications,
    getNotificationsByType,
    getHighPriorityNotifications,
    
    // Bulk operations
    bulkMarkAsRead,
    bulkDeleteNotifications,
    clearOldNotifications,
    
    // Utilities
    getNotificationSummary,
    initializeNotifications,
    setupRealTimeUpdates
  }
}

export default useNotificationService