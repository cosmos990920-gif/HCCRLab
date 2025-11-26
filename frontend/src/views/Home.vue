<template>
  <div class="student-home">
    <!-- Hero Section -->
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">Cardiff University HCC & Robotics Lab</h1>
        <p class="hero-subtitle">
          Access cutting-edge equipment for your research and projects. Browse available devices and make reservations easily.
        </p>

      </div>

    </div>

    <!-- My Reservations Summary -->
    <div class="my-reservations-section">
      <div class="section-header">
        <h2 class="section-title">My Current Reservations</h2>
        <BaseButton 
          variant="ghost" 
          size="sm"
          @click="$router.push('/my-reservations')"
        >
          View All
        </BaseButton>
      </div>
      
      <!-- Loading State -->
      <div v-if="loading" class="reservations-loading">
        <div class="loading-skeleton">
          <div v-for="n in 2" :key="n" class="skeleton-card">
            <div class="skeleton-icon"></div>
            <div class="skeleton-content">
              <div class="skeleton-line skeleton-title"></div>
              <div class="skeleton-line skeleton-status"></div>
              <div class="skeleton-line skeleton-time"></div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Has Reservations -->
      <div v-else-if="myReservations.length > 0" class="reservations-grid">
        <BaseCard 
          v-for="reservation in myReservations.slice(0, 3)" 
          :key="reservation.id"
          class="reservation-card"
          hoverable
        >
          <div class="reservation-content">
            <div class="reservation-device">
              <div class="device-icon">
                <BaseIcon name="settings" :size="20" />
              </div>
              <div class="device-info">
                <h3 class="device-name">{{ reservation.device_name }}</h3>
                <span class="reservation-status" :class="`status-${reservation.status}`">
                  {{ getStatusText(reservation.status) }}
                </span>
              </div>
            </div>
            <div class="reservation-time">
              <span class="time-label">Start:</span>
              <span class="time-value">{{ formatDateTime(reservation.start_time) }}</span>
            </div>
          </div>
        </BaseCard>
      </div>
      
      <!-- Empty State -->
      <div v-else class="empty-state">
        <div class="empty-icon">
          <BaseIcon name="calendar" :size="48" />
        </div>
        <h3 class="empty-title">No Current Reservations</h3>
        <p class="empty-description">
          You don't have any active equipment reservations. Browse available equipment to make your first reservation.
        </p>
        <BaseButton
          variant="primary"
          @click="$router.push('/devices')"
          class="empty-action"
        >
          <BaseIcon name="search" :size="16" />
          Browse Equipment
        </BaseButton>
      </div>
    </div>

    <!-- Quick Actions -->
    <section class="quick-actions-section" aria-labelledby="quick-actions-title">
      <h2 id="quick-actions-title" class="section-title">Quick Actions</h2>
      <div class="actions-grid" role="grid" :aria-label="`${quickActions.length} quick action options`">
        <button 
          v-for="(action, index) in quickActions" 
          :key="action.id"
          class="action-card"
          role="gridcell"
          :aria-label="`${action.title}: ${action.description}`"
          :aria-describedby="`action-desc-${action.id}`"
          @click="handleQuickAction(action)"
          @keydown="handleActionKeydown($event, index)"
        >
          <div class="action-icon" aria-hidden="true">
            <BaseIcon :name="action.iconName" :size="48" />
          </div>
          <h3 class="action-title">{{ action.title }}</h3>
          <p :id="`action-desc-${action.id}`" class="action-description">{{ action.description }}</p>
        </button>
      </div>
    </section>

    <!-- Recent Notifications -->
    <div class="notifications-section">
      <div class="section-header">
        <h2 class="section-title">Recent Updates</h2>
      </div>
      
      <!-- Loading State -->
      <div v-if="loading" class="notifications-loading">
        <div class="loading-skeleton">
          <div v-for="n in 3" :key="n" class="skeleton-notification">
            <div class="skeleton-notification-icon"></div>
            <div class="skeleton-notification-content">
              <div class="skeleton-line skeleton-notification-text"></div>
              <div class="skeleton-line skeleton-notification-time"></div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Has Notifications -->
      <div v-else-if="notifications.length > 0" class="notifications-list">
        <div 
          v-for="notification in notifications.slice(0, 3)" 
          :key="notification.id"
          class="notification-item"
          :class="{ 'notification-unread': !notification.read }"
        >
          <div class="notification-icon">
            <BaseIcon name="bell" :size="16" />
          </div>
          <div class="notification-content">
            <p class="notification-text">{{ notification.message }}</p>
            <span class="notification-time">{{ formatTime(notification.timestamp) }}</span>
          </div>
        </div>
      </div>
      
      <!-- Empty State -->
      <div v-else class="empty-state">
        <div class="empty-icon">
          <BaseIcon name="bell" :size="48" />
        </div>
        <h3 class="empty-title">No Recent Updates</h3>
        <p class="empty-description">
          You'll see notifications about your reservations, system updates, and important announcements here.
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import { api } from '@/api'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'

export default {
  name: 'Home',
  components: {
    BaseButton,
    BaseCard,
    BaseIcon
  },
  data() {
    return {
      loading: false,
      user: {
        username: 'Dev User',
        is_staff: false
      },
      myReservations: [],
      notifications: [],
      quickActions: [
        { 
          id: 1, 
          iconName: 'search', 
          title: 'Browse Equipment', 
          description: 'Explore available lab equipment',
          route: '/devices' 
        },
        { 
          id: 2, 
          iconName: 'calendar', 
          title: 'Make Reservation', 
          description: 'Book equipment for your project',
          route: '/devices' 
        },
        { 
          id: 3, 
          iconName: 'list', 
          title: 'My Reservations', 
          description: 'View and manage your bookings',
          route: '/my-reservations' 
        },
        { 
          id: 4, 
          iconName: 'message', 
          title: 'Report Issue', 
          description: 'Get help or report problems',
          route: '/feedback' 
        }
      ]
    }
  },
  computed: {
    filteredQuickActions() {
      return this.quickActions
    }
  },
  async created() {
    await this.loadStudentData()
  },
  methods: {
    async loadStudentData() {
      this.loading = true
      try {
        // Load user's reservations
        await this.loadMyReservations()
        
        // Load notifications
        await this.loadNotifications()
      } catch (error) {
        console.error('Failed to load student data:', error)
      } finally {
        this.loading = false
      }
    },
    
    async loadMyReservations() {
      try {
        // Use enhanced reservation API
        const { enhancedReservationAPI } = await import('@/api')
        const response = await enhancedReservationAPI.getUserReservations()
        
        console.log('Home - Loaded reservations:', response.data) // Debug log
        
        // Process the API response
        const reservations = response.data.results || response.data || []
        this.myReservations = reservations.filter(reservation => 
          reservation.status === 'approved' || reservation.status === 'pending'
        ).slice(0, 3) // Show only first 3 active reservations
        
      } catch (error) {
        console.error('Failed to load reservations:', error)
        // Fallback to empty array if API fails
        this.myReservations = []
      }
    },
    
    async loadNotifications() {
      try {
        // Call real API to get user's notifications
        const response = await api.notifications.getAll()
        
        // Process the API response
        const notifications = response.results || response || []
        this.notifications = notifications.slice(0, 3).map(notification => ({
          id: notification.id,
          message: notification.message,
          timestamp: new Date(notification.created_at),
          read: notification.is_read
        }))
        
      } catch (error) {
        console.error('Failed to load notifications:', error)
        // Fallback to empty array if API fails
        this.notifications = []
      }
    },
    
    handleQuickAction(action) {
      this.$router.push(action.route)
    },
    
    getStatusText(status) {
      const statusMap = {
        'pending': 'Pending Approval',
        'approved': 'Approved',
        'rejected': 'Rejected',
        'cancelled': 'Cancelled'
      }
      return statusMap[status] || status
    },
    
    formatDateTime(timestamp) {
      return new Date(timestamp).toLocaleDateString('en-GB', {
        weekday: 'short',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    },
    
    formatTime(timestamp) {
      const now = new Date()
      const diff = now - timestamp
      const minutes = Math.floor(diff / (1000 * 60))
      const hours = Math.floor(diff / (1000 * 60 * 60))
      const days = Math.floor(diff / (1000 * 60 * 60 * 24))
      
      if (minutes < 60) {
        return `${minutes}m ago`
      } else if (hours < 24) {
        return `${hours}h ago`
      } else {
        return `${days}d ago`
      }
    },
    
    handleActionKeydown(event, index) {
      const actions = this.quickActions
      let newIndex = index
      
      switch (event.key) {
        case 'ArrowRight':
        case 'ArrowDown':
          newIndex = (index + 1) % actions.length
          break
        case 'ArrowLeft':
        case 'ArrowUp':
          newIndex = (index - 1 + actions.length) % actions.length
          break
        case 'Home':
          newIndex = 0
          break
        case 'End':
          newIndex = actions.length - 1
          break
        default:
          return
      }
      
      if (newIndex !== index) {
        event.preventDefault()
        const nextButton = document.querySelector(`.action-card:nth-child(${newIndex + 1})`)
        if (nextButton) {
          nextButton.focus()
        }
      }
    }
  }
}
</script>

<style scoped>
.student-home {
  width: 100%;
}

/* Hero Section */
.hero-section {
  background: linear-gradient(135deg, var(--cardiff-red) 0%, var(--cardiff-red-dark) 100%);
  color: var(--text-inverse);
  padding: 4rem 2rem;
  margin-bottom: var(--space-8);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-8);
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
}

.hero-content {
  flex: 1;
  min-width: 300px;
  z-index: 2;
}

.hero-title {
  font-size: 2.5rem;
  font-weight: 400;
  margin: 0 0 1rem 0;
  font-family: var(--font-family-heading);
  line-height: 1.3;
}

.hero-subtitle {
  font-size: 1.125rem;
  font-weight: 400;
  opacity: 0.95;
  margin: 0 0 2rem 0;
  line-height: 1.6;
  max-width: 500px;
  font-family: var(--font-family-base);
}





/* Section Headers */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-6);
}

.section-title {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-family-heading);
}

/* My Reservations Section */
.my-reservations-section {
  margin-bottom: var(--space-8);
}

.reservations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--space-4);
}

.reservation-card {
  transition: transform 0.2s ease;
}

.reservation-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.reservation-device {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.device-icon {
  width: 48px;
  height: 48px;
  background: var(--cardiff-red-50);
  color: var(--cardiff-red);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  flex-shrink: 0;
}

.device-info {
  flex: 1;
}

.device-name {
  font-size: var(--text-lg);
  font-weight: 600;
  margin: 0 0 0.25rem 0;
  color: var(--text-primary);
}

.reservation-status {
  font-size: var(--text-sm);
  font-weight: 500;
  padding: 0.25rem 0.5rem;
  border-radius: var(--radius-sm);
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.status-pending {
  background: var(--color-warning);
  color: white;
}

.status-approved {
  background: var(--color-success);
  color: white;
}

.status-rejected {
  background: var(--color-error);
  color: white;
}

.reservation-time {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
}

.time-label {
  color: var(--text-secondary);
  font-weight: 500;
}

.time-value {
  color: var(--text-primary);
  font-weight: 600;
}

/* Quick Actions Section */
.quick-actions-section {
  margin-bottom: var(--space-8);
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--space-4);
}

.action-card {
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  padding: var(--space-6);
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
  box-shadow: var(--shadow-sm);
}

.action-card:hover {
  border-color: var(--cardiff-red);
  background: var(--cardiff-red-50);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.action-icon {
  font-size: 3rem;
  margin-bottom: var(--space-3);
  display: block;
}

.action-title {
  font-size: var(--text-lg);
  font-weight: 600;
  margin: 0 0 var(--space-2) 0;
  color: var(--text-primary);
  font-family: var(--font-family-heading);
}

.action-description {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.5;
}

/* Notifications Section */
.notifications-section {
  margin-bottom: var(--space-8);
}

.notifications-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  transition: all 0.2s ease;
}

.notification-item:hover {
  box-shadow: var(--shadow-sm);
}

.notification-unread {
  background: var(--cardiff-red-50);
  border-left: 4px solid var(--cardiff-red);
}

.notification-icon {
  width: 32px;
  height: 32px;
  background: var(--cardiff-gray-100);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  flex-shrink: 0;
}

.notification-unread .notification-icon {
  background: var(--cardiff-red-100);
}

.notification-content {
  flex: 1;
}

.notification-text {
  font-size: var(--text-sm);
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
  line-height: 1.4;
  font-weight: 500;
}

.notification-time {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

/* Empty States */
.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
}

.empty-icon {
  color: var(--cardiff-gray-400);
  margin-bottom: var(--space-4);
  display: flex;
  justify-content: center;
}

.empty-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
  font-family: var(--font-family-heading);
}

.empty-description {
  font-size: var(--text-sm);
  margin: 0 0 var(--space-5) 0;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.5;
  color: var(--text-secondary);
}

.empty-action {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
}

/* Loading Skeleton */
.reservations-loading,
.notifications-loading {
  padding: var(--space-4);
}

.loading-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.skeleton-card {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
}

.skeleton-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  background: var(--cardiff-gray-200);
  animation: pulse 1.5s ease-in-out infinite;
  flex-shrink: 0;
}

.skeleton-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.skeleton-line {
  height: 12px;
  background: var(--cardiff-gray-200);
  border-radius: var(--radius-sm);
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-title {
  width: 70%;
}

.skeleton-status {
  width: 40%;
}

.skeleton-time {
  width: 60%;
}

.skeleton-notification {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-3);
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
}

.skeleton-notification-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--cardiff-gray-200);
  animation: pulse 1.5s ease-in-out infinite;
  flex-shrink: 0;
}

.skeleton-notification-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.skeleton-notification-text {
  width: 85%;
}

.skeleton-notification-time {
  width: 30%;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .student-home {
    padding: var(--space-4);
  }

  .hero-section {
    padding: var(--space-8) var(--space-6);
    text-align: center;
    flex-direction: column;
  }
  
  .hero-title {
    font-size: 2rem;
  }
  
  .reservations-grid {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }

  .empty-state {
    padding: var(--space-6) var(--space-3);
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: 1.75rem;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }


}
</style>
