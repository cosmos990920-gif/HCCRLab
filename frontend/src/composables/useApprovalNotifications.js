import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useNotification } from './useNotification'
import { enhancedReservationAPI } from '@/api/enhancedReservations'

/**
 * Composable for handling approval-related notifications and real-time updates
 */
export function useApprovalNotifications() {
  const { showSuccess, showError, showInfo } = useNotification()
  
  // State
  const pendingApprovals = ref([])
  const recentDecisions = ref([])
  const notificationSettings = ref({
    emailNotifications: true,
    browserNotifications: true,
    soundNotifications: false
  })
  
  // Polling interval for real-time updates
  let pollInterval = null
  const pollIntervalMs = 30000 // 30 seconds
  
  // Computed properties
  const pendingCount = computed(() => pendingApprovals.value.length)
  const hasNewDecisions = computed(() => recentDecisions.value.some(d => !d.viewed))
  
  /**
   * Load pending approvals for administrators
   */
  const loadPendingApprovals = async () => {
    try {
      const response = await enhancedReservationAPI.getAll({
        workflow_status: 'pending_approval',
        ordering: '-created_at'
      })
      
      const newPendingApprovals = response.results || response
      
      // Check for new approvals since last load
      if (pendingApprovals.value.length > 0) {
        const newApprovalIds = newPendingApprovals.map(a => a.id)
        const existingIds = pendingApprovals.value.map(a => a.id)
        const newIds = newApprovalIds.filter(id => !existingIds.includes(id))
        
        if (newIds.length > 0) {
          showNotificationForNewApprovals(newIds.length)
        }
      }
      
      pendingApprovals.value = newPendingApprovals
      
    } catch (error) {
      console.error('Error loading pending approvals:', error)
    }
  }
  
  /**
   * Load recent approval decisions
   */
  const loadRecentDecisions = async () => {
    try {
      const response = await enhancedReservationAPI.getAll({
        workflow_status__in: 'approved,rejected',
        ordering: '-updated_at',
        page_size: 10
      })
      
      recentDecisions.value = (response.results || response).map(decision => ({
        ...decision,
        viewed: false
      }))
      
    } catch (error) {
      console.error('Error loading recent decisions:', error)
    }
  }
  
  /**
   * Show notification for new approval requests
   */
  const showNotificationForNewApprovals = (count) => {
    const message = count === 1 
      ? 'New reservation approval request received'
      : `${count} new reservation approval requests received`
    
    // Show browser notification if enabled and permission granted
    if (notificationSettings.value.browserNotifications && 'Notification' in window) {
      if (Notification.permission === 'granted') {
        new Notification('Cardiff Robot Warehouse', {
          body: message,
          icon: '/favicon.ico',
          tag: 'approval-request'
        })
      }
    }
    
    // Show in-app notification
    showInfo(message, {
      duration: 5000,
      showClose: true
    })
    
    // Play sound if enabled
    if (notificationSettings.value.soundNotifications) {
      playNotificationSound()
    }
  }
  
  /**
   * Show notification for approval decision updates
   */
  const showApprovalDecisionNotification = (reservation, decision, actor) => {
    const deviceName = reservation.reservation?.device?.name || 'Unknown Device'
    const userName = reservation.reservation?.user?.username || 'Unknown User'
    
    const message = decision === 'approved'
      ? `Reservation for ${deviceName} by ${userName} has been approved`
      : `Reservation for ${deviceName} by ${userName} has been rejected`
    
    const type = decision === 'approved' ? 'success' : 'warning'
    
    if (type === 'success') {
      showSuccess(message, { duration: 4000 })
    } else {
      showError(message, { duration: 4000 })
    }
    
    // Update recent decisions
    recentDecisions.value.unshift({
      ...reservation,
      decision,
      actor,
      timestamp: new Date().toISOString(),
      viewed: false
    })
    
    // Keep only last 10 decisions
    if (recentDecisions.value.length > 10) {
      recentDecisions.value = recentDecisions.value.slice(0, 10)
    }
  }
  
  /**
   * Request browser notification permission
   */
  const requestNotificationPermission = async () => {
    if ('Notification' in window) {
      const permission = await Notification.requestPermission()
      return permission === 'granted'
    }
    return false
  }
  
  /**
   * Play notification sound
   */
  const playNotificationSound = () => {
    try {
      const audio = new Audio('/sounds/notification.mp3')
      audio.volume = 0.3
      audio.play().catch(e => {
        console.log('Could not play notification sound:', e)
      })
    } catch (error) {
      console.log('Notification sound not available:', error)
    }
  }
  
  /**
   * Mark approval decision as viewed
   */
  const markDecisionAsViewed = (decisionId) => {
    const decision = recentDecisions.value.find(d => d.id === decisionId)
    if (decision) {
      decision.viewed = true
    }
  }
  
  /**
   * Clear all recent decisions
   */
  const clearRecentDecisions = () => {
    recentDecisions.value = []
  }
  
  /**
   * Update notification settings
   */
  const updateNotificationSettings = (settings) => {
    notificationSettings.value = { ...notificationSettings.value, ...settings }
    
    // Save to localStorage
    localStorage.setItem('approvalNotificationSettings', JSON.stringify(notificationSettings.value))
  }
  
  /**
   * Load notification settings from localStorage
   */
  const loadNotificationSettings = () => {
    try {
      const saved = localStorage.getItem('approvalNotificationSettings')
      if (saved) {
        notificationSettings.value = { ...notificationSettings.value, ...JSON.parse(saved) }
      }
    } catch (error) {
      console.error('Error loading notification settings:', error)
    }
  }
  
  /**
   * Start real-time polling for updates
   */
  const startPolling = () => {
    if (pollInterval) {
      clearInterval(pollInterval)
    }
    
    pollInterval = setInterval(() => {
      loadPendingApprovals()
      loadRecentDecisions()
    }, pollIntervalMs)
  }
  
  /**
   * Stop real-time polling
   */
  const stopPolling = () => {
    if (pollInterval) {
      clearInterval(pollInterval)
      pollInterval = null
    }
  }
  
  /**
   * Initialize the approval notifications system
   */
  const initialize = async () => {
    loadNotificationSettings()
    
    // Request notification permission if browser notifications are enabled
    if (notificationSettings.value.browserNotifications) {
      await requestNotificationPermission()
    }
    
    // Load initial data
    await Promise.all([
      loadPendingApprovals(),
      loadRecentDecisions()
    ])
    
    // Start polling for updates
    startPolling()
  }
  
  /**
   * Cleanup function
   */
  const cleanup = () => {
    stopPolling()
  }
  
  // Lifecycle hooks
  onMounted(() => {
    initialize()
  })
  
  onUnmounted(() => {
    cleanup()
  })
  
  return {
    // State
    pendingApprovals: computed(() => pendingApprovals.value),
    recentDecisions: computed(() => recentDecisions.value),
    notificationSettings: computed(() => notificationSettings.value),
    
    // Computed
    pendingCount,
    hasNewDecisions,
    
    // Methods
    loadPendingApprovals,
    loadRecentDecisions,
    showApprovalDecisionNotification,
    requestNotificationPermission,
    markDecisionAsViewed,
    clearRecentDecisions,
    updateNotificationSettings,
    startPolling,
    stopPolling,
    initialize,
    cleanup
  }
}

export default useApprovalNotifications