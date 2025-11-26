import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useAuth } from './useAuth'
import { useToast } from './useToast'
import { useApi } from './useApi'

/**
 * Real-time updates composable
 * Handles WebSocket connections and polling fallback for real-time data updates
 */
export function useRealTimeUpdates() {
  const { isAuthenticated, user } = useAuth()
  const { showToast } = useToast()
  const { isOnline } = useApi()

  // State
  const isConnected = ref(false)
  const connectionStatus = ref('disconnected') // 'disconnected', 'connecting', 'connected', 'error'
  const lastUpdate = ref(null)
  const updateQueue = ref([])
  const subscribers = ref(new Map())
  const reconnectAttempts = ref(0)
  const maxReconnectAttempts = 5
  const reconnectDelay = ref(1000)

  // WebSocket instance
  let websocket = null
  let reconnectTimer = null
  let heartbeatTimer = null
  let pollingTimer = null

  // Computed
  const shouldUseWebSocket = computed(() => {
    // 完全禁用WebSocket连接，只使用轮询
    // 这样可以避免Docker环境中的WebSocket连接问题
    return false
  })

  const canConnect = computed(() => {
    return shouldUseWebSocket.value && connectionStatus.value !== 'connecting'
  })

  /**
   * Initialize real-time updates
   */
  const initRealTimeUpdates = () => {
    if (shouldUseWebSocket.value) {
      connectWebSocket()
    } else {
      startPolling()
    }
  }

  /**
   * Connect to WebSocket server
   */
  const connectWebSocket = () => {
    if (!canConnect.value || websocket?.readyState === WebSocket.CONNECTING) {
      return
    }

    try {
      connectionStatus.value = 'connecting'
      
      // Get WebSocket URL
      const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      // 在开发环境中使用后端端口8000，避免Docker容器IP问题
      const wsHost = process.env.VUE_APP_WS_HOST || 
                    (process.env.NODE_ENV === 'development' || process.env.VUE_APP_DEBUG === 'true' || window.location.hostname === 'localhost' 
                     ? 'localhost:8000' : window.location.host)
      const wsUrl = `${wsProtocol}//${wsHost}/ws/updates/`

      websocket = new WebSocket(wsUrl)

      websocket.onopen = handleWebSocketOpen
      websocket.onmessage = handleWebSocketMessage
      websocket.onclose = handleWebSocketClose
      websocket.onerror = handleWebSocketError

    } catch (error) {
      console.error('Failed to create WebSocket connection:', error)
      connectionStatus.value = 'error'
      fallbackToPolling()
    }
  }

  /**
   * Handle WebSocket connection open
   */
  const handleWebSocketOpen = () => {
    console.log('WebSocket connected')
    isConnected.value = true
    connectionStatus.value = 'connected'
    reconnectAttempts.value = 0
    reconnectDelay.value = 1000

    // Send authentication
    if (websocket && user.value) {
      websocket.send(JSON.stringify({
        type: 'authenticate',
        token: localStorage.getItem('access_token'),
        user_id: user.value.id
      }))
    }

    // Start heartbeat
    startHeartbeat()

    // Stop polling if it was running
    stopPolling()

    showToast('Real-time updates connected', 'success', { duration: 2000 })
  }

  /**
   * Handle WebSocket message
   */
  const handleWebSocketMessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      lastUpdate.value = new Date()

      switch (data.type) {
        case 'heartbeat':
          // Respond to heartbeat
          if (websocket?.readyState === WebSocket.OPEN) {
            websocket.send(JSON.stringify({ type: 'heartbeat_response' }))
          }
          break

        case 'reservation_update':
          handleReservationUpdate(data.payload)
          break

        case 'device_update':
          handleDeviceUpdate(data.payload)
          break

        case 'notification':
          handleNotificationUpdate(data.payload)
          break

        case 'system_message':
          handleSystemMessage(data.payload)
          break

        default:
          console.log('Unknown message type:', data.type)
      }

      // Notify subscribers
      notifySubscribers(data.type, data.payload)

    } catch (error) {
      console.error('Failed to parse WebSocket message:', error)
    }
  }

  /**
   * Handle WebSocket connection close
   */
  const handleWebSocketClose = (event) => {
    console.log('WebSocket disconnected:', event.code, event.reason)
    isConnected.value = false
    connectionStatus.value = 'disconnected'
    stopHeartbeat()

    // Attempt to reconnect if not a clean close
    if (event.code !== 1000 && shouldUseWebSocket.value) {
      scheduleReconnect()
    } else {
      fallbackToPolling()
    }
  }

  /**
   * Handle WebSocket error
   */
  const handleWebSocketError = (error) => {
    console.error('WebSocket error:', error)
    connectionStatus.value = 'error'
    
    if (reconnectAttempts.value === 0) {
      showToast('Real-time connection failed. Using polling for updates.', 'warning')
    }
  }

  /**
   * Schedule WebSocket reconnection
   */
  const scheduleReconnect = () => {
    if (reconnectAttempts.value >= maxReconnectAttempts) {
      console.log('Max reconnection attempts reached. Falling back to polling.')
      fallbackToPolling()
      return
    }

    reconnectAttempts.value++
    const delay = Math.min(reconnectDelay.value * Math.pow(2, reconnectAttempts.value - 1), 30000)

    console.log(`Reconnecting in ${delay}ms (attempt ${reconnectAttempts.value}/${maxReconnectAttempts})`)

    reconnectTimer = setTimeout(() => {
      if (shouldUseWebSocket.value) {
        connectWebSocket()
      }
    }, delay)
  }

  /**
   * Start heartbeat to keep connection alive
   */
  const startHeartbeat = () => {
    heartbeatTimer = setInterval(() => {
      if (websocket?.readyState === WebSocket.OPEN) {
        websocket.send(JSON.stringify({ type: 'heartbeat' }))
      }
    }, 30000) // Send heartbeat every 30 seconds
  }

  /**
   * Stop heartbeat
   */
  const stopHeartbeat = () => {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
      heartbeatTimer = null
    }
  }

  /**
   * Fallback to polling when WebSocket is not available
   */
  const fallbackToPolling = () => {
    console.log('Falling back to polling for real-time updates')
    startPolling()
  }

  /**
   * Start polling for updates
   */
  const startPolling = () => {
    if (pollingTimer || !isAuthenticated.value) return

    pollingTimer = setInterval(async () => {
      try {
        await pollForUpdates()
      } catch (error) {
        console.error('Polling failed:', error)
      }
    }, 15000) // Poll every 15 seconds
  }

  /**
   * Stop polling
   */
  const stopPolling = () => {
    if (pollingTimer) {
      clearInterval(pollingTimer)
      pollingTimer = null
    }
  }

  /**
   * Poll for updates using REST API
   */
  const pollForUpdates = async () => {
    if (!isOnline.value) return

    try {
      // Poll for notification updates
      const { notifications } = await import('@/api/services/notificationService')
      const notificationService = notifications()
      
      const unreadCount = await notificationService.getUnreadCount({
        showErrorToast: false
      })

      // Notify subscribers about notification updates
      notifySubscribers('notification_count_update', { count: unreadCount.count || unreadCount })

      lastUpdate.value = new Date()

    } catch (error) {
      console.error('Failed to poll for updates:', error)
    }
  }

  /**
   * Handle reservation updates
   */
  const handleReservationUpdate = (payload) => {
    const { reservation, action, user_id } = payload

    // Only show notifications for the current user
    if (user.value && user_id === user.value.id) {
      switch (action) {
        case 'approved':
          showToast(`Your reservation for ${reservation.device_name} has been approved`, 'success')
          break
        case 'rejected':
          showToast(`Your reservation for ${reservation.device_name} has been rejected`, 'error')
          break
        case 'cancelled':
          showToast(`Your reservation for ${reservation.device_name} has been cancelled`, 'info')
          break
        case 'reminder':
          showToast(`Reminder: Your reservation for ${reservation.device_name} starts in ${payload.time_until}`, 'info')
          break
      }
    }

    // Add to update queue for components to process
    updateQueue.value.push({
      type: 'reservation_update',
      payload,
      timestamp: Date.now()
    })
  }

  /**
   * Handle device updates
   */
  const handleDeviceUpdate = (payload) => {
    const { device, action } = payload

    switch (action) {
      case 'status_changed':
        // Only show notification if device becomes available
        if (device.status === 'available') {
          showToast(`${device.name} is now available for booking`, 'success')
        }
        break
      case 'maintenance_scheduled':
        showToast(`${device.name} will be under maintenance soon`, 'warning')
        break
    }

    updateQueue.value.push({
      type: 'device_update',
      payload,
      timestamp: Date.now()
    })
  }

  /**
   * Handle notification updates
   */
  const handleNotificationUpdate = (payload) => {
    const { notification, action } = payload

    if (action === 'new' && notification.show_toast) {
      showToast(notification.message, notification.priority === 'high' ? 'warning' : 'info')
    }

    updateQueue.value.push({
      type: 'notification_update',
      payload,
      timestamp: Date.now()
    })
  }

  /**
   * Handle system messages
   */
  const handleSystemMessage = (payload) => {
    const { message, level, persistent } = payload

    showToast(message, level || 'info', {
      duration: persistent ? 0 : 5000,
      showClose: persistent
    })
  }

  /**
   * Subscribe to real-time updates
   */
  const subscribe = (type, callback) => {
    if (!subscribers.value.has(type)) {
      subscribers.value.set(type, new Set())
    }
    
    subscribers.value.get(type).add(callback)

    // Return unsubscribe function
    return () => {
      const typeSubscribers = subscribers.value.get(type)
      if (typeSubscribers) {
        typeSubscribers.delete(callback)
        if (typeSubscribers.size === 0) {
          subscribers.value.delete(type)
        }
      }
    }
  }

  /**
   * Notify subscribers of updates
   */
  const notifySubscribers = (type, payload) => {
    const typeSubscribers = subscribers.value.get(type)
    if (typeSubscribers) {
      typeSubscribers.forEach(callback => {
        try {
          callback(payload)
        } catch (error) {
          console.error('Subscriber callback error:', error)
        }
      })
    }

    // Also notify 'all' subscribers
    const allSubscribers = subscribers.value.get('all')
    if (allSubscribers) {
      allSubscribers.forEach(callback => {
        try {
          callback({ type, payload })
        } catch (error) {
          console.error('All subscriber callback error:', error)
        }
      })
    }
  }

  /**
   * Get pending updates and clear queue
   */
  const getPendingUpdates = (type = null) => {
    if (type) {
      const filtered = updateQueue.value.filter(update => update.type === type)
      updateQueue.value = updateQueue.value.filter(update => update.type !== type)
      return filtered
    }

    const all = [...updateQueue.value]
    updateQueue.value = []
    return all
  }

  /**
   * Manually trigger connection
   */
  const connect = () => {
    if (shouldUseWebSocket.value) {
      connectWebSocket()
    } else {
      startPolling()
    }
  }

  /**
   * Disconnect from real-time updates
   */
  const disconnect = () => {
    if (websocket) {
      websocket.close(1000, 'Manual disconnect')
      websocket = null
    }
    
    stopHeartbeat()
    stopPolling()
    
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }

    isConnected.value = false
    connectionStatus.value = 'disconnected'
  }

  /**
   * Cleanup function
   */
  const cleanup = () => {
    disconnect()
    subscribers.value.clear()
    updateQueue.value = []
  }

  // Watch authentication state
  watch(isAuthenticated, (newValue) => {
    if (newValue) {
      initRealTimeUpdates()
    } else {
      disconnect()
    }
  })

  // Watch online state
  watch(isOnline, (newValue) => {
    if (newValue && isAuthenticated.value) {
      if (shouldUseWebSocket.value && !isConnected.value) {
        connectWebSocket()
      } else if (!shouldUseWebSocket.value) {
        startPolling()
      }
    } else {
      disconnect()
    }
  })

  // Initialize on mount
  onMounted(() => {
    if (isAuthenticated.value) {
      initRealTimeUpdates()
    }
  })

  // Cleanup on unmount
  onUnmounted(() => {
    cleanup()
  })

  return {
    // State
    isConnected: computed(() => isConnected.value),
    connectionStatus: computed(() => connectionStatus.value),
    lastUpdate: computed(() => lastUpdate.value),
    
    // Methods
    subscribe,
    getPendingUpdates,
    connect,
    disconnect,
    cleanup,
    
    // Utilities
    shouldUseWebSocket,
    canConnect
  }
}

/**
 * Global real-time updates instance
 */
let globalRealTimeUpdates = null

export function setupGlobalRealTimeUpdates() {
  if (!globalRealTimeUpdates) {
    globalRealTimeUpdates = useRealTimeUpdates()
  }
  return globalRealTimeUpdates
}

export function getGlobalRealTimeUpdates() {
  return globalRealTimeUpdates || setupGlobalRealTimeUpdates()
}