<template>
  <div class="dashboard">
    <!-- Page Header -->
    <header class="dashboard-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="dashboard-title">
            Welcome back, {{ user?.first_name || 'User' }}!
          </h1>
          <p class="dashboard-subtitle">
            Here's what's happening with your equipment reservations
          </p>
        </div>
        <div class="header-actions">
          <BaseButton
            variant="primary"
            @click="$router.push('/devices')"
            class="browse-button"
          >
            <BaseIcon name="search" :size="16" />
            Browse Equipment
          </BaseButton>
        </div>
      </div>
    </header>

    <!-- Connection Status -->
    <ErrorBoundary
      :error="connectionError"
      :on-retry="retryConnection"
      @retry="connectionError = null"
    >
      <!-- Quick Stats -->
      <section class="quick-stats" aria-label="Quick statistics">
        <div class="stats-grid">
          <StatCard
            title="Active Reservations"
            :value="stats.activeReservations"
            :loading="statsLoading"
            icon="calendar-check"
            color="success"
            :trend="stats.activeReservationsTrend"
            @click="$router.push('/reservations?status=approved')"
          />
          <StatCard
            title="Pending Approvals"
            :value="stats.pendingReservations"
            :loading="statsLoading"
            icon="clock"
            color="warning"
            :trend="stats.pendingReservationsTrend"
            @click="$router.push('/reservations?status=pending')"
          />
          <StatCard
            title="Available Devices"
            :value="stats.availableDevices"
            :loading="statsLoading"
            icon="package"
            color="info"
            :trend="stats.availableDevicesTrend"
            @click="$router.push('/devices?status=available')"
          />
          <StatCard
            title="Total Usage Hours"
            :value="stats.totalUsageHours"
            :loading="statsLoading"
            icon="activity"
            color="primary"
            :trend="stats.usageHoursTrend"
            suffix="hrs"
          />
        </div>
      </section>

      <!-- Main Content Grid -->
      <div class="dashboard-grid">
        <!-- Upcoming Reservations -->
        <section class="dashboard-section upcoming-reservations">
          <div class="section-header">
            <h2 class="section-title">
              <BaseIcon name="calendar" :size="20" />
              Upcoming Reservations
            </h2>
            <BaseButton
              variant="ghost"
              size="sm"
              @click="$router.push('/reservations')"
              class="view-all-button"
            >
              View All
            </BaseButton>
          </div>

          <div class="section-content">
            <!-- Loading State -->
            <div v-if="upcomingLoading" class="reservation-skeleton">
              <div v-for="n in 3" :key="n" class="skeleton-item">
                <div class="skeleton-avatar"></div>
                <div class="skeleton-content">
                  <div class="skeleton-line skeleton-title"></div>
                  <div class="skeleton-line skeleton-text"></div>
                  <div class="skeleton-line skeleton-time"></div>
                </div>
              </div>
            </div>

            <!-- Reservations List -->
            <div v-else-if="upcomingReservations.length > 0" class="reservations-list">
              <ReservationCard
                v-for="reservation in upcomingReservations"
                :key="reservation.id"
                :reservation="reservation"
                :show-actions="true"
                @cancel="handleCancelReservation"
                @extend="handleExtendReservation"
                @view="$router.push(`/reservations/${reservation.id}`)"
                class="reservation-item"
              />
            </div>

            <!-- Empty State -->
            <div v-else class="empty-state">
              <BaseIcon name="calendar-x" :size="48" class="empty-icon" />
              <h3 class="empty-title">No upcoming reservations</h3>
              <p class="empty-description">
                You don't have any upcoming equipment reservations. Browse available equipment to make a reservation.
              </p>
              <BaseButton
                variant="primary"
                @click="$router.push('/devices')"
                class="empty-action"
              >
                Browse Equipment
              </BaseButton>
            </div>
          </div>
        </section>

        <!-- Recent Activity -->
        <section class="dashboard-section recent-activity">
          <div class="section-header">
            <h2 class="section-title">
              <BaseIcon name="activity" :size="20" />
              Recent Activity
            </h2>
            <BaseButton
              variant="ghost"
              size="sm"
              @click="$router.push('/activity')"
              class="view-all-button"
            >
              View All
            </BaseButton>
          </div>

          <div class="section-content">
            <!-- Loading State -->
            <div v-if="activityLoading" class="activity-skeleton">
              <div v-for="n in 5" :key="n" class="skeleton-activity">
                <div class="skeleton-dot"></div>
                <div class="skeleton-activity-content">
                  <div class="skeleton-line skeleton-activity-title"></div>
                  <div class="skeleton-line skeleton-activity-time"></div>
                </div>
              </div>
            </div>

            <!-- Activity List -->
            <div v-else-if="recentActivity.length > 0" class="activity-list">
              <ActivityItem
                v-for="activity in recentActivity"
                :key="activity.id"
                :activity="activity"
                @click="handleActivityClick(activity)"
                class="activity-item"
              />
            </div>

            <!-- Empty State -->
            <div v-else class="empty-state">
              <BaseIcon name="activity" :size="48" class="empty-icon" />
              <h3 class="empty-title">No recent activity</h3>
              <p class="empty-description">
                Your recent activity will appear here once you start using the system.
              </p>
            </div>
          </div>
        </section>

        <!-- Quick Actions -->
        <section class="dashboard-section quick-actions">
          <div class="section-header">
            <h2 class="section-title">
              <BaseIcon name="zap" :size="20" />
              Quick Actions
            </h2>
          </div>

          <div class="section-content">
            <div class="actions-grid">
              <ActionCard
                title="Reserve Equipment"
                description="Browse and reserve available lab equipment"
                icon="calendar-plus"
                color="primary"
                @click="$router.push('/devices')"
              />
              <ActionCard
                title="My Reservations"
                description="View and manage your current reservations"
                icon="calendar"
                color="success"
                @click="$router.push('/reservations')"
              />
              <ActionCard
                title="Submit Feedback"
                description="Report issues or suggest improvements"
                icon="message-circle"
                color="info"
                @click="$router.push('/feedback')"
              />
              <ActionCard
                title="User Guide"
                description="Learn how to use the system effectively"
                icon="help-circle"
                color="secondary"
                @click="$router.push('/help')"
              />
            </div>
          </div>
        </section>

        <!-- System Announcements -->
        <section v-if="announcements.length > 0" class="dashboard-section announcements">
          <div class="section-header">
            <h2 class="section-title">
              <BaseIcon name="megaphone" :size="20" />
              Announcements
            </h2>
          </div>

          <div class="section-content">
            <AnnouncementCard
              v-for="announcement in announcements"
              :key="announcement.id"
              :announcement="announcement"
              @dismiss="handleDismissAnnouncement"
              class="announcement-item"
            />
          </div>
        </section>
      </div>
    </ErrorBoundary>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import { useApi } from '@/composables/useApi'
import { useToast } from '@/composables/useToast'
import { useRealTimeUpdates } from '@/composables/useRealTimeUpdates'
import { useReservationService } from '@/api/services/reservationService'
import { useDeviceService } from '@/api/services/deviceService'
import { useNotificationService } from '@/api/services/notificationService'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue'
import StatCard from '@/components/dashboard/StatCard.vue'
import ReservationCard from '@/components/dashboard/ReservationCard.vue'
import ActivityItem from '@/components/dashboard/ActivityItem.vue'
import ActionCard from '@/components/dashboard/ActionCard.vue'
import AnnouncementCard from '@/components/dashboard/AnnouncementCard.vue'

export default {
  name: 'Dashboard',
  components: {
    BaseButton,
    BaseIcon,
    ErrorBoundary,
    StatCard,
    ReservationCard,
    ActivityItem,
    ActionCard,
    AnnouncementCard
  },
  setup() {
    const router = useRouter()
    const { user, isAuthenticated } = useAuth()
    const { isOnline } = useApi()
    const { showToast } = useToast()
    const { subscribe: subscribeToUpdates } = useRealTimeUpdates()
    
    // Services
    const reservationService = useReservationService()
    const deviceService = useDeviceService()
    const notificationService = useNotificationService()

    // State
    const stats = ref({
      activeReservations: 0,
      pendingReservations: 0,
      availableDevices: 0,
      totalUsageHours: 0,
      activeReservationsTrend: null,
      pendingReservationsTrend: null,
      availableDevicesTrend: null,
      usageHoursTrend: null
    })
    const upcomingReservations = ref([])
    const recentActivity = ref([])
    const announcements = ref([])
    const connectionError = ref(null)

    // Loading states
    const statsLoading = ref(false)
    const upcomingLoading = ref(false)
    const activityLoading = ref(false)
    const announcementsLoading = ref(false)

    // Real-time subscriptions
    let unsubscribeReservationUpdates = null
    let unsubscribeDeviceUpdates = null
    let unsubscribeNotificationUpdates = null

    // Computed
    const hasData = computed(() => {
      return upcomingReservations.value.length > 0 || 
             recentActivity.value.length > 0 ||
             stats.value.activeReservations > 0
    })

    // Methods
    const loadDashboardData = async () => {
      try {
        connectionError.value = null
        
        await Promise.allSettled([
          loadStats(),
          loadUpcomingReservations(),
          loadRecentActivity(),
          loadAnnouncements()
        ])
      } catch (error) {
        console.error('Failed to load dashboard data:', error)
        connectionError.value = error
      }
    }

    const loadStats = async () => {
      try {
        statsLoading.value = true
        
        const [
          activeReservationsResponse,
          pendingReservationsResponse,
          availableDevicesResponse
        ] = await Promise.allSettled([
          reservationService.getMyActiveReservations({ showErrorToast: false }),
          reservationService.getMyPendingReservations({ showErrorToast: false }),
          deviceService.getDevices({ status: 'available' }, { showErrorToast: false })
        ])

        // Process active reservations
        if (activeReservationsResponse.status === 'fulfilled') {
          const activeData = activeReservationsResponse.value
          stats.value.activeReservations = activeData.results?.length || activeData.length || 0
          
          // Calculate total usage hours
          const reservations = activeData.results || activeData
          stats.value.totalUsageHours = reservations.reduce((total, reservation) => {
            const start = new Date(reservation.start_time)
            const end = new Date(reservation.end_time)
            const hours = Math.ceil((end - start) / (1000 * 60 * 60))
            return total + hours
          }, 0)
        }

        // Process pending reservations
        if (pendingReservationsResponse.status === 'fulfilled') {
          const pendingData = pendingReservationsResponse.value
          stats.value.pendingReservations = pendingData.results?.length || pendingData.length || 0
        }

        // Process available devices
        if (availableDevicesResponse.status === 'fulfilled') {
          const devicesData = availableDevicesResponse.value
          stats.value.availableDevices = devicesData.results?.length || devicesData.length || 0
        }

      } catch (error) {
        console.error('Failed to load stats:', error)
      } finally {
        statsLoading.value = false
      }
    }

    const loadUpcomingReservations = async () => {
      try {
        upcomingLoading.value = true
        
        const response = await reservationService.getUpcomingReservations(7, {
          showErrorToast: false
        })
        
        upcomingReservations.value = (response.results || response).slice(0, 5) // Show max 5
      } catch (error) {
        console.error('Failed to load upcoming reservations:', error)
      } finally {
        upcomingLoading.value = false
      }
    }

    const loadRecentActivity = async () => {
      try {
        activityLoading.value = true
        
        // Get recent reservations and format as activity
        const response = await reservationService.getMyReservationHistory({
          showErrorToast: false
        })
        
        const reservations = response.results || response
        recentActivity.value = reservations.slice(0, 10).map(reservation => ({
          id: `reservation-${reservation.id}`,
          type: 'reservation',
          title: `${getReservationActionText(reservation.status)} ${reservation.device_name}`,
          description: `${reservation.purpose || 'No purpose specified'}`,
          timestamp: reservation.updated_at || reservation.created_at,
          icon: getReservationIcon(reservation.status),
          color: getReservationColor(reservation.status),
          data: reservation
        }))
      } catch (error) {
        console.error('Failed to load recent activity:', error)
      } finally {
        activityLoading.value = false
      }
    }

    const loadAnnouncements = async () => {
      try {
        announcementsLoading.value = true
        
        const response = await notificationService.getNotificationsByType('system', {
          showErrorToast: false
        })
        
        const systemNotifications = response.results || response
        announcements.value = systemNotifications
          .filter(notification => notification.priority === 'high' && !notification.is_read)
          .slice(0, 3)
          .map(notification => ({
            id: notification.id,
            title: 'System Announcement',
            message: notification.message,
            type: notification.priority,
            timestamp: notification.created_at,
            dismissible: true
          }))
      } catch (error) {
        console.error('Failed to load announcements:', error)
      } finally {
        announcementsLoading.value = false
      }
    }

    const handleCancelReservation = async (reservation) => {
      try {
        await reservationService.cancelReservation(reservation.id, 'Cancelled from dashboard')
        
        // Remove from local state
        const index = upcomingReservations.value.findIndex(r => r.id === reservation.id)
        if (index > -1) {
          upcomingReservations.value.splice(index, 1)
        }
        
        // Update stats
        stats.value.activeReservations = Math.max(0, stats.value.activeReservations - 1)
        
        showToast('Reservation cancelled successfully', 'success')
      } catch (error) {
        console.error('Failed to cancel reservation:', error)
        showToast('Failed to cancel reservation', 'error')
      }
    }

    const handleExtendReservation = async (reservation) => {
      try {
        // Navigate to reservation detail page for extension
        router.push(`/reservations/${reservation.id}?action=extend`)
      } catch (error) {
        console.error('Failed to extend reservation:', error)
      }
    }

    const handleActivityClick = (activity) => {
      if (activity.type === 'reservation' && activity.data) {
        router.push(`/reservations/${activity.data.id}`)
      }
    }

    const handleDismissAnnouncement = async (announcement) => {
      try {
        await notificationService.markAsRead(announcement.id)
        
        // Remove from local state
        const index = announcements.value.findIndex(a => a.id === announcement.id)
        if (index > -1) {
          announcements.value.splice(index, 1)
        }
      } catch (error) {
        console.error('Failed to dismiss announcement:', error)
      }
    }

    const retryConnection = async () => {
      await loadDashboardData()
    }

    const getReservationActionText = (status) => {
      const actionMap = {
        'pending': 'Requested',
        'approved': 'Reserved',
        'rejected': 'Request denied for',
        'cancelled': 'Cancelled',
        'completed': 'Completed using'
      }
      return actionMap[status] || 'Updated'
    }

    const getReservationIcon = (status) => {
      const iconMap = {
        'pending': 'clock',
        'approved': 'check-circle',
        'rejected': 'x-circle',
        'cancelled': 'x-circle',
        'completed': 'check-circle'
      }
      return iconMap[status] || 'calendar'
    }

    const getReservationColor = (status) => {
      const colorMap = {
        'pending': 'warning',
        'approved': 'success',
        'rejected': 'error',
        'cancelled': 'secondary',
        'completed': 'success'
      }
      return colorMap[status] || 'primary'
    }

    // Real-time updates
    const setupRealTimeUpdates = () => {
      unsubscribeReservationUpdates = subscribeToUpdates('reservation_update', (payload) => {
        const { reservation, action } = payload
        
        // Update stats based on reservation changes
        if (reservation.user_id === user.value?.id) {
          if (action === 'approved') {
            stats.value.activeReservations++
            stats.value.pendingReservations = Math.max(0, stats.value.pendingReservations - 1)
          } else if (action === 'cancelled' || action === 'completed') {
            stats.value.activeReservations = Math.max(0, stats.value.activeReservations - 1)
          }
          
          // Refresh upcoming reservations
          loadUpcomingReservations()
          
          // Add to recent activity
          recentActivity.value.unshift({
            id: `reservation-update-${Date.now()}`,
            type: 'reservation',
            title: `${getReservationActionText(action)} ${reservation.device_name}`,
            description: reservation.purpose || 'No purpose specified',
            timestamp: new Date().toISOString(),
            icon: getReservationIcon(action),
            color: getReservationColor(action),
            data: reservation
          })
          
          // Keep only recent 10 activities
          if (recentActivity.value.length > 10) {
            recentActivity.value = recentActivity.value.slice(0, 10)
          }
        }
      })

      unsubscribeDeviceUpdates = subscribeToUpdates('device_update', (payload) => {
        const { device, action } = payload
        
        // Update available devices count
        if (action === 'status_changed') {
          if (device.status === 'available') {
            stats.value.availableDevices++
          } else if (device.previous_status === 'available') {
            stats.value.availableDevices = Math.max(0, stats.value.availableDevices - 1)
          }
        }
      })

      unsubscribeNotificationUpdates = subscribeToUpdates('notification_update', (payload) => {
        const { notification, action } = payload
        
        // Add system announcements
        if (action === 'new' && notification.type === 'system' && notification.priority === 'high') {
          announcements.value.unshift({
            id: notification.id,
            title: 'System Announcement',
            message: notification.message,
            type: notification.priority,
            timestamp: notification.created_at,
            dismissible: true
          })
          
          // Keep only recent 3 announcements
          if (announcements.value.length > 3) {
            announcements.value = announcements.value.slice(0, 3)
          }
        }
      })
    }

    // Auto-refresh data periodically
    let refreshInterval = null
    const startAutoRefresh = () => {
      refreshInterval = setInterval(() => {
        if (isOnline.value && isAuthenticated.value) {
          loadStats()
        }
      }, 60000) // Refresh every minute
    }

    const stopAutoRefresh = () => {
      if (refreshInterval) {
        clearInterval(refreshInterval)
        refreshInterval = null
      }
    }

    // Lifecycle
    onMounted(async () => {
      if (isAuthenticated.value) {
        await loadDashboardData()
        setupRealTimeUpdates()
        startAutoRefresh()
      }
    })

    onUnmounted(() => {
      // Clean up subscriptions
      if (unsubscribeReservationUpdates) unsubscribeReservationUpdates()
      if (unsubscribeDeviceUpdates) unsubscribeDeviceUpdates()
      if (unsubscribeNotificationUpdates) unsubscribeNotificationUpdates()
      
      stopAutoRefresh()
    })

    // Watch authentication state
    watch(isAuthenticated, (newValue) => {
      if (newValue) {
        loadDashboardData()
        setupRealTimeUpdates()
        startAutoRefresh()
      } else {
        // Clear data when logged out
        stats.value = {
          activeReservations: 0,
          pendingReservations: 0,
          availableDevices: 0,
          totalUsageHours: 0
        }
        upcomingReservations.value = []
        recentActivity.value = []
        announcements.value = []
        stopAutoRefresh()
      }
    })

    return {
      // State
      user,
      stats,
      upcomingReservations,
      recentActivity,
      announcements,
      connectionError,
      
      // Loading states
      statsLoading,
      upcomingLoading,
      activityLoading,
      announcementsLoading,
      
      // Computed
      hasData,
      
      // Methods
      loadDashboardData,
      handleCancelReservation,
      handleExtendReservation,
      handleActivityClick,
      handleDismissAnnouncement,
      retryConnection
    }
  }
}
</script>

<style scoped>
.dashboard {
  width: 100%;
  max-width: 1400px;
  margin: 0 auto;
  padding: var(--space-6) var(--space-4);
}

/* Header */
.dashboard-header {
  margin-bottom: var(--space-8);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
}

.header-text {
  flex: 1;
}

.dashboard-title {
  font-size: var(--text-3xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.dashboard-subtitle {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.5;
}

.header-actions {
  display: flex;
  gap: var(--space-3);
}

.browse-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

/* Quick Stats */
.quick-stats {
  margin-bottom: var(--space-8);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--space-4);
}

/* Dashboard Grid */
.dashboard-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: var(--space-6);
  align-items: start;
}

.dashboard-section {
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.section-header {
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--cardiff-gray-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--cardiff-gray-50);
}

.section-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-family: var(--font-family-heading);
}

.view-all-button {
  font-size: var(--text-sm);
}

.section-content {
  padding: var(--space-5);
}

/* Upcoming Reservations */
.upcoming-reservations {
  grid-row: span 2;
}

.reservations-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.reservation-item {
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  transition: all 0.2s ease;
}

.reservation-item:hover {
  border-color: var(--cardiff-red);
  box-shadow: 0 2px 8px rgba(216, 32, 39, 0.1);
}

/* Recent Activity */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.activity-item {
  padding: var(--space-3);
  border-radius: var(--radius-md);
  transition: background-color 0.2s ease;
  cursor: pointer;
}

.activity-item:hover {
  background: var(--cardiff-gray-50);
}

/* Quick Actions */
.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
}

/* Announcements */
.announcements {
  grid-column: 1 / -1;
}

.announcement-item {
  margin-bottom: var(--space-4);
}

.announcement-item:last-child {
  margin-bottom: 0;
}

/* Empty States */
.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  color: var(--text-secondary);
}

.empty-icon {
  color: var(--cardiff-gray-400);
  margin-bottom: var(--space-4);
}

.empty-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.empty-description {
  font-size: var(--text-sm);
  margin: 0 0 var(--space-4) 0;
  max-width: 300px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.5;
}

.empty-action {
  margin-top: var(--space-4);
}

/* Skeleton Loading */
.reservation-skeleton,
.activity-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.skeleton-item {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-4);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
}

.skeleton-avatar {
  width: 48px;
  height: 48px;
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

.skeleton-activity {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-3);
}

.skeleton-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--cardiff-gray-200);
  margin-top: 4px;
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-activity-content {
  flex: 1;
}

.skeleton-activity-title {
  width: 80%;
}

.skeleton-activity-time {
  width: 50%;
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
@media (max-width: 1024px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
  
  .upcoming-reservations {
    grid-row: auto;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: var(--space-4) var(--space-2);
  }
  
  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-3);
  }
  
  .dashboard-title {
    font-size: var(--text-2xl);
  }
  
  .dashboard-subtitle {
    font-size: var(--text-base);
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
    gap: var(--space-3);
  }
  
  .section-header {
    padding: var(--space-3) var(--space-4);
  }
  
  .section-content {
    padding: var(--space-4);
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .dashboard {
    padding: var(--space-3) var(--space-2);
  }
  
  .dashboard-title {
    font-size: var(--text-xl);
  }
  
  .dashboard-subtitle {
    font-size: var(--text-sm);
  }
  
  .section-header {
    padding: var(--space-3);
  }
  
  .section-content {
    padding: var(--space-3);
  }
  
  .empty-state {
    padding: var(--space-6) var(--space-2);
  }
  
  .empty-title {
    font-size: var(--text-base);
  }
  
  .empty-description {
    font-size: var(--text-xs);
  }
}
</style>