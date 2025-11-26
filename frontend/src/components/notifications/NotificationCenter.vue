<template>
  <div class="notification-center">
    <!-- Notification Bell Icon -->
    <div class="notification-trigger">
      <BaseButton
        variant="ghost"
        size="sm"
        :aria-label="`Notifications${unreadCount > 0 ? ` (${unreadCount} unread)` : ''}`"
        @click="toggleNotifications"
        class="notification-button"
      >
        <BaseIcon name="bell" :size="20" />
        <span v-if="unreadCount > 0" class="notification-badge" :aria-label="`${unreadCount} unread notifications`">
          {{ unreadCount > 99 ? '99+' : unreadCount }}
        </span>
      </BaseButton>
    </div>

    <!-- Notification Dropdown -->
    <Transition name="notification-dropdown">
      <div
        v-if="showNotifications"
        class="notification-dropdown"
        role="dialog"
        aria-labelledby="notifications-title"
        @click.stop
      >
        <!-- Header -->
        <div class="notification-header">
          <h3 id="notifications-title" class="notification-title">
            Notifications
            <span v-if="unreadCount > 0" class="unread-count">({{ unreadCount }} unread)</span>
          </h3>
          <div class="notification-actions">
            <BaseButton
              v-if="unreadCount > 0"
              variant="ghost"
              size="xs"
              @click="markAllAsRead"
              :loading="markingAllAsRead"
              :disabled="markingAllAsRead"
            >
              Mark all read
            </BaseButton>
            <BaseButton
              variant="ghost"
              size="xs"
              @click="closeNotifications"
              aria-label="Close notifications"
            >
              <BaseIcon name="x" :size="16" />
            </BaseButton>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="notification-loading">
          <div v-for="n in 3" :key="n" class="notification-skeleton">
            <div class="skeleton-avatar"></div>
            <div class="skeleton-content">
              <div class="skeleton-line skeleton-title"></div>
              <div class="skeleton-line skeleton-text"></div>
              <div class="skeleton-line skeleton-time"></div>
            </div>
          </div>
        </div>

        <!-- Notifications List -->
        <div v-else-if="notifications.length > 0" class="notification-list">
          <div
            v-for="notification in notifications"
            :key="notification.id"
            :class="[
              'notification-item',
              { 'unread': !notification.is_read },
              { 'high-priority': notification.priority === 'high' }
            ]"
            @click="handleNotificationClick(notification)"
            role="button"
            :tabindex="0"
            @keydown="handleNotificationKeydown($event, notification)"
          >
            <!-- Notification Icon -->
            <div class="notification-icon">
              <BaseIcon
                :name="getNotificationIcon(notification.type)"
                :size="20"
                :class="getNotificationIconClass(notification.type)"
              />
            </div>

            <!-- Notification Content -->
            <div class="notification-content">
              <div class="notification-message">
                {{ notification.message }}
              </div>
              <div class="notification-meta">
                <span class="notification-time">
                  {{ formatTime(notification.created_at) }}
                </span>
                <span v-if="notification.type" class="notification-type">
                  {{ formatNotificationType(notification.type) }}
                </span>
              </div>
            </div>

            <!-- Unread Indicator -->
            <div v-if="!notification.is_read" class="unread-indicator" aria-hidden="true"></div>

            <!-- Actions -->
            <div class="notification-item-actions">
              <BaseButton
                variant="ghost"
                size="xs"
                @click.stop="markAsRead(notification.id)"
                :loading="markingAsRead.has(notification.id)"
                :disabled="notification.is_read || markingAsRead.has(notification.id)"
                :aria-label="`Mark ${notification.is_read ? 'read' : 'as read'}`"
              >
                <BaseIcon name="check" :size="14" />
              </BaseButton>
              <BaseButton
                variant="ghost"
                size="xs"
                @click.stop="deleteNotification(notification.id)"
                :loading="deleting.has(notification.id)"
                :disabled="deleting.has(notification.id)"
                :aria-label="'Delete notification'"
              >
                <BaseIcon name="trash" :size="14" />
              </BaseButton>
            </div>
          </div>
        </div>

        <!-- Empty State -->
        <div v-else class="notification-empty">
          <BaseIcon name="bell-off" :size="48" class="empty-icon" />
          <p class="empty-message">No notifications yet</p>
          <p class="empty-description">You'll see updates about your reservations and system announcements here.</p>
        </div>

        <!-- Footer -->
        <div v-if="notifications.length > 0" class="notification-footer">
          <BaseButton
            variant="ghost"
            size="sm"
            @click="viewAllNotifications"
            class="view-all-button"
          >
            View all notifications
          </BaseButton>
        </div>
      </div>
    </Transition>

    <!-- Backdrop -->
    <div
      v-if="showNotifications"
      class="notification-backdrop"
      @click="closeNotifications"
      aria-hidden="true"
    ></div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useNotificationService } from '@/api/services/notificationService'
import { useToast } from '@/composables/useToast'
import { useAuth } from '@/composables/useAuth'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'

export default {
  name: 'NotificationCenter',
  components: {
    BaseButton,
    BaseIcon
  },
  setup() {
    const router = useRouter()
    const notificationService = useNotificationService()
    const { showToast } = useToast()
    const { isAuthenticated } = useAuth()

    // State
    const showNotifications = ref(false)
    const notifications = ref([])
    const loading = ref(false)
    const markingAllAsRead = ref(false)
    const markingAsRead = ref(new Set())
    const deleting = ref(new Set())
    const pollInterval = ref(null)

    // Computed
    const unreadCount = computed(() => 
      notifications.value.filter(n => !n.is_read).length
    )

    // Methods
    const toggleNotifications = async () => {
      if (!isAuthenticated.value) {
        showToast('Please sign in to view notifications', 'info')
        return
      }

      showNotifications.value = !showNotifications.value
      
      if (showNotifications.value && notifications.value.length === 0) {
        await loadNotifications()
      }
    }

    const closeNotifications = () => {
      showNotifications.value = false
    }

    const loadNotifications = async () => {
      if (!isAuthenticated.value) return

      try {
        loading.value = true
        const response = await notificationService.getNotifications({
          pageSize: 20,
          ordering: '-created_at'
        }, {
          showErrorToast: false
        })
        
        notifications.value = response.results || response
      } catch (error) {
        console.error('Failed to load notifications:', error)
        if (error.apiError?.type !== 'authentication') {
          showToast('Failed to load notifications', 'error')
        }
      } finally {
        loading.value = false
      }
    }

    const markAsRead = async (notificationId) => {
      markingAsRead.value.add(notificationId)
      
      try {
        await notificationService.markAsRead(notificationId, {
          showSuccessToast: false
        })
        
        // Update local state
        const notification = notifications.value.find(n => n.id === notificationId)
        if (notification) {
          notification.is_read = true
        }
      } catch (error) {
        console.error('Failed to mark notification as read:', error)
        showToast('Failed to mark notification as read', 'error')
      } finally {
        markingAsRead.value.delete(notificationId)
      }
    }

    const markAllAsRead = async () => {
      markingAllAsRead.value = true
      
      try {
        await notificationService.markAllAsRead({
          showSuccessToast: true
        })
        
        // Update local state
        notifications.value.forEach(notification => {
          notification.is_read = true
        })
      } catch (error) {
        console.error('Failed to mark all notifications as read:', error)
        showToast('Failed to mark all notifications as read', 'error')
      } finally {
        markingAllAsRead.value = false
      }
    }

    const deleteNotification = async (notificationId) => {
      deleting.value.add(notificationId)
      
      try {
        await notificationService.deleteNotification(notificationId, {
          showSuccessToast: false
        })
        
        // Remove from local state
        const index = notifications.value.findIndex(n => n.id === notificationId)
        if (index > -1) {
          notifications.value.splice(index, 1)
        }
        
        showToast('Notification deleted', 'success')
      } catch (error) {
        console.error('Failed to delete notification:', error)
        showToast('Failed to delete notification', 'error')
      } finally {
        deleting.value.delete(notificationId)
      }
    }

    const handleNotificationClick = async (notification) => {
      // Mark as read if unread
      if (!notification.is_read) {
        await markAsRead(notification.id)
      }

      // Navigate based on notification type
      if (notification.action_url) {
        router.push(notification.action_url)
      } else if (notification.type === 'reservation') {
        router.push('/reservations')
      } else if (notification.type === 'device') {
        router.push('/devices')
      }

      closeNotifications()
    }

    const handleNotificationKeydown = (event, notification) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault()
        handleNotificationClick(notification)
      }
    }

    const viewAllNotifications = () => {
      router.push('/notifications')
      closeNotifications()
    }

    const getNotificationIcon = (type) => {
      const iconMap = {
        'reservation': 'calendar',
        'device': 'package',
        'system': 'info',
        'warning': 'alert-triangle',
        'error': 'alert-circle',
        'success': 'check-circle'
      }
      return iconMap[type] || 'bell'
    }

    const getNotificationIconClass = (type) => {
      const classMap = {
        'reservation': 'text-blue-500',
        'device': 'text-green-500',
        'system': 'text-gray-500',
        'warning': 'text-yellow-500',
        'error': 'text-red-500',
        'success': 'text-green-500'
      }
      return classMap[type] || 'text-gray-500'
    }

    const formatNotificationType = (type) => {
      const typeMap = {
        'reservation': 'Reservation',
        'device': 'Device',
        'system': 'System',
        'warning': 'Warning',
        'error': 'Error',
        'success': 'Success'
      }
      return typeMap[type] || type
    }

    const formatTime = (timestamp) => {
      const date = new Date(timestamp)
      const now = new Date()
      const diffInMinutes = Math.floor((now - date) / (1000 * 60))

      if (diffInMinutes < 1) return 'Just now'
      if (diffInMinutes < 60) return `${diffInMinutes}m ago`
      
      const diffInHours = Math.floor(diffInMinutes / 60)
      if (diffInHours < 24) return `${diffInHours}h ago`
      
      const diffInDays = Math.floor(diffInHours / 24)
      if (diffInDays < 7) return `${diffInDays}d ago`
      
      return date.toLocaleDateString()
    }

    const startPolling = () => {
      if (!isAuthenticated.value) return

      pollInterval.value = setInterval(async () => {
        try {
          await loadNotifications()
        } catch (error) {
          console.error('Polling failed:', error)
        }
      }, 30000) // Poll every 30 seconds
    }

    const stopPolling = () => {
      if (pollInterval.value) {
        clearInterval(pollInterval.value)
        pollInterval.value = null
      }
    }

    // Handle clicks outside to close dropdown
    const handleClickOutside = (event) => {
      if (!event.target.closest('.notification-center')) {
        closeNotifications()
      }
    }

    // Lifecycle
    onMounted(() => {
      document.addEventListener('click', handleClickOutside)
      
      if (isAuthenticated.value) {
        loadNotifications()
        startPolling()
      }
    })

    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside)
      stopPolling()
    })

    // Watch authentication state
    watch(isAuthenticated, (newValue) => {
      if (newValue) {
        loadNotifications()
        startPolling()
      } else {
        notifications.value = []
        stopPolling()
        closeNotifications()
      }
    })

    return {
      // State
      showNotifications,
      notifications,
      loading,
      markingAllAsRead,
      markingAsRead,
      deleting,
      
      // Computed
      unreadCount,
      
      // Methods
      toggleNotifications,
      closeNotifications,
      loadNotifications,
      markAsRead,
      markAllAsRead,
      deleteNotification,
      handleNotificationClick,
      handleNotificationKeydown,
      viewAllNotifications,
      getNotificationIcon,
      getNotificationIconClass,
      formatNotificationType,
      formatTime
    }
  }
}
</script>

<style scoped>
.notification-center {
  position: relative;
}

.notification-button {
  position: relative;
}

.notification-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  background: var(--color-error);
  color: white;
  border-radius: 50%;
  min-width: 18px;
  height: 18px;
  font-size: 10px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
  border: 2px solid var(--bg-primary);
}

.notification-dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  width: 380px;
  max-width: 90vw;
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-lg);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  max-height: 500px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.notification-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 999;
}

.notification-header {
  padding: var(--space-4);
  border-bottom: 1px solid var(--cardiff-gray-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-primary);
}

.notification-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.unread-count {
  font-size: var(--text-sm);
  font-weight: 400;
  color: var(--text-secondary);
}

.notification-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.notification-loading {
  padding: var(--space-4);
}

.notification-skeleton {
  display: flex;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.skeleton-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--cardiff-gray-200);
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-content {
  flex: 1;
}

.skeleton-line {
  height: 12px;
  background: var(--cardiff-gray-200);
  border-radius: var(--radius-sm);
  margin-bottom: var(--space-2);
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-title {
  width: 70%;
}

.skeleton-text {
  width: 90%;
}

.skeleton-time {
  width: 40%;
}

.notification-list {
  flex: 1;
  overflow-y: auto;
  max-height: 400px;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: var(--space-4);
  border-bottom: 1px solid var(--cardiff-gray-100);
  cursor: pointer;
  transition: background-color 0.2s ease;
  position: relative;
}

.notification-item:hover {
  background: var(--cardiff-gray-50);
}

.notification-item.unread {
  background: rgba(216, 32, 39, 0.02);
}

.notification-item.high-priority {
  border-left: 3px solid var(--color-error);
}

.notification-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--cardiff-gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-message {
  font-size: var(--text-sm);
  color: var(--text-primary);
  line-height: 1.4;
  margin-bottom: var(--space-1);
}

.notification-meta {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-xs);
  color: var(--text-secondary);
}

.notification-type {
  padding: 2px 6px;
  background: var(--cardiff-gray-100);
  border-radius: var(--radius-sm);
  font-weight: 500;
}

.unread-indicator {
  position: absolute;
  top: var(--space-4);
  right: var(--space-4);
  width: 8px;
  height: 8px;
  background: var(--cardiff-red);
  border-radius: 50%;
}

.notification-item-actions {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  opacity: 0;
  transition: opacity 0.2s ease;
}

.notification-item:hover .notification-item-actions {
  opacity: 1;
}

.notification-empty {
  padding: var(--space-8) var(--space-4);
  text-align: center;
  color: var(--text-secondary);
}

.empty-icon {
  color: var(--cardiff-gray-400);
  margin-bottom: var(--space-4);
}

.empty-message {
  font-size: var(--text-lg);
  font-weight: 500;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
}

.empty-description {
  font-size: var(--text-sm);
  margin: 0;
  max-width: 280px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.4;
}

.notification-footer {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--cardiff-gray-200);
  background: var(--cardiff-gray-50);
}

.view-all-button {
  width: 100%;
  justify-content: center;
}

/* Animations */
.notification-dropdown-enter-active,
.notification-dropdown-leave-active {
  transition: all 0.2s ease;
}

.notification-dropdown-enter-from,
.notification-dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.95);
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* Responsive */
@media (max-width: 480px) {
  .notification-dropdown {
    width: 100vw;
    right: -20px;
    border-radius: 0;
    border-left: none;
    border-right: none;
  }
  
  .notification-item {
    padding: var(--space-3);
  }
  
  .notification-icon {
    width: 32px;
    height: 32px;
  }
}
</style>