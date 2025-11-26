<template>
  <div class="my-reservations">
    <!-- Page Header -->
    <div class="page-header">
      <h1 class="page-title">My Bookings</h1>
      <p class="page-subtitle">View and manage your equipment reservations and computer rentals.</p>
    </div>

    <!-- Filters Section -->
    <div class="filter-section">
      <BaseCard class="filter-card">
        <div class="filter-content">
          <!-- Status Filter -->
          <div class="filter-group" role="group" aria-labelledby="status-filter-title">
            <h3 id="status-filter-title" class="filter-group-title">Status</h3>
            <div class="filter-buttons" role="radiogroup" aria-labelledby="status-filter-title">
              <button 
                v-for="(status, index) in statusFilters" 
                :key="status.value"
                :class="['filter-btn', { 'active': selectedStatus === status.value }]"
                :aria-pressed="selectedStatus === status.value"
                :aria-label="`Filter by ${status.label}${getStatusCount(status.value) > 0 ? `, ${getStatusCount(status.value)} items` : ''}`"
                role="radio"
                :tabindex="selectedStatus === status.value ? 0 : -1"
                @click="selectedStatus = status.value"
                @keydown="handleStatusFilterKeydown($event, index)"
              >
                {{ status.label }}
                <span 
                  v-if="getStatusCount(status.value) > 0" 
                  class="filter-count"
                  aria-hidden="true"
                >
                  {{ getStatusCount(status.value) }}
                </span>
              </button>
            </div>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- Loading State with Skeleton -->
    <div v-if="loading" class="reservations-list">
      <ReservationCardSkeleton 
        v-for="n in 4" 
        :key="`skeleton-${n}`"
      />
    </div>

    <!-- Floor Plan Modal -->
    <div 
      v-if="showFloorPlan" 
      class="floor-plan-modal-overlay" 
      role="dialog"
      aria-modal="true"
      aria-labelledby="floor-plan-modal-title"
      aria-describedby="floor-plan-modal-description"
      @click="closeFloorPlan"
      @keydown.escape="closeFloorPlan"
    >
      <div class="floor-plan-modal" @click.stop>
        <div class="modal-header">
          <h3 id="floor-plan-modal-title">{{ selectedVenue ? selectedVenue.name : '' }} Floor Plan</h3>
          <p id="floor-plan-modal-description" class="sr-only">
            Interactive floor plan showing the location of {{ selectedVenue?.name }}
          </p>
          <BaseButton 
            variant="ghost" 
            size="sm" 
            @click="closeFloorPlan"
            aria-label="Close floor plan modal"
            ref="closeFloorPlanButton"
          >
            <BaseIcon name="close" :size="20" aria-hidden="true" />
          </BaseButton>
        </div>
        <div class="modal-content">
          <FloorPlanViewer 
            v-if="selectedVenue"
            :venue="selectedVenue"
            :floor-plan="selectedVenue.image"
            readonly
            :aria-label="`Floor plan for ${selectedVenue ? selectedVenue.name : ''}`"
          />
        </div>
      </div>
    </div>

    <!-- Reservations List -->
    <div v-else class="reservations-list">
      <BaseCard 
        v-for="item in filteredReservations" 
        :key="`${item.type}-${item.id}`"
        class="reservation-card"
        :class="{ 'rental-card': item.type === 'rental' }"
        hoverable
      >
        <div class="reservation-content">
          <div class="reservation-header">
            <div class="device-info">
              <div class="device-icon" :class="{ 'rental-icon': item.type === 'rental' }">
                <BaseIcon 
                  :name="item.type === 'rental' ? 'computer' : 'settings'" 
                  :size="20" 
                />
              </div>
              <div class="device-details">
                <h3 class="device-name">{{ item.device_name }}</h3>
                <p class="device-type">
                  {{ item.device_type || 'Lab Equipment' }}
                  <span v-if="item.type === 'rental'" class="type-badge">Rental</span>
                </p>
                
                <!-- Workflow Status for Enhanced Reservations -->
                <div v-if="item.type === 'reservation' && item.workflow_status" class="workflow-status">
                  <BaseIcon name="workflow" :size="14" />
                  <span>{{ getWorkflowStatusText(item.workflow_status) }}</span>
                </div>
              </div>
            </div>
            <div class="reservation-status" :class="`status-${item.status}`">
              {{ getStatusText(item.status) }}
            </div>
          </div>

          <!-- Venue Information for Enhanced Reservations -->
          <div v-if="item.type === 'reservation' && item.venue" class="venue-section">
            <div class="venue-header">
              <BaseIcon name="location" :size="16" />
              <h4>Venue Information</h4>
            </div>
            <div class="venue-details">
              <div class="venue-info">
                <button 
                  class="venue-name-button"
                  @click="openVenueModal(item.venue)"
                  :aria-label="`View ${item.venue_name} details and image`"
                >
                  <span class="venue-name">{{ item.venue_name }}</span>
                  <BaseIcon name="image" :size="16" class="venue-image-icon" />
                  <span class="venue-click-hint">Click to view image</span>
                </button>
              </div>
            </div>
          </div>

          <!-- Accessories associated with the reserved device -->
          <div v-if="item.type === 'reservation' && item.accessories && item.accessories.length" class="accessories-section">
            <div class="accessories-header">
              <BaseIcon name="package" :size="16" />
              <h4>Accessories</h4>
            </div>
            <ul class="accessories-list">
              <li v-for="acc in item.accessories" :key="acc.id" class="accessory-item">
                <span class="accessory-name">{{ acc.name }}</span>
                <button
                  v-if="acc.location_image"
                  class="accessory-location-button"
                  @click="openLocationImageModal(acc)"
                  :aria-label="`View location image for ${acc.location_name}`"
                >
                  <BaseIcon name="location" :size="14" />
                  {{ acc.location_name }}<template v-if="acc.location_building"> - {{ acc.location_building }}</template>
                  <BaseIcon name="image" :size="14" class="location-image-icon" />
                  <span class="location-click-hint">Click to view</span>
                </button>
                <span v-else class="accessory-location">
                  <BaseIcon name="location" :size="14" />
                  {{ acc.location_name }}<template v-if="acc.location_building"> - {{ acc.location_building }}</template>
                </span>
              </li>
            </ul>
          </div>

          <!-- Computer Rental Accessories -->
          <div v-if="item.type === 'rental' && item.accessories && item.accessories.length" class="rental-accessories">
            <div class="accessories-header">
              <BaseIcon name="package" :size="16" />
              <h4>Included Accessories</h4>
            </div>
            <ul class="accessories-list">
              <li v-for="acc in item.accessories" :key="acc.id" class="accessory-item">
                <span class="accessory-name">{{ acc.name }}</span>
                <button
                  v-if="acc.location_image"
                  class="accessory-location-button"
                  @click="openLocationImageModal(acc)"
                  :aria-label="`View location image for ${acc.location_name}`"
                >
                  <BaseIcon name="location" :size="14" />
                  {{ acc.location_name }}<template v-if="acc.location_building"> - {{ acc.location_building }}</template>
                  <BaseIcon name="image" :size="14" class="location-image-icon" />
                  <span class="location-click-hint">Click to view</span>
                </button>
                <span v-else class="accessory-location">
                  <BaseIcon name="location" :size="14" />
                  {{ acc.location_name }}<template v-if="acc.location_building"> - {{ acc.location_building }}</template>
                </span>
              </li>
            </ul>
          </div>
          
          <div class="reservation-details">
            <div class="detail-item">
              <span class="detail-label">Start Time:</span>
              <span class="detail-value">{{ formatDateTime(item.start_time) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">End Time:</span>
              <span class="detail-value">{{ formatDateTime(item.end_time) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">Duration:</span>
              <span class="detail-value">{{ getDuration(item.start_time, item.end_time) }}</span>
            </div>
            
            <!-- Computer Rental specific details -->
            <div v-if="item.type === 'rental' && item.delivery_required" class="detail-item">
              <span class="detail-label">Delivery:</span>
              <span class="detail-value">{{ item.delivery_address || 'Required' }}</span>
            </div>
            <div v-if="item.type === 'rental' && item.estimated_cost" class="detail-item">
              <span class="detail-label">Estimated Cost:</span>
              <span class="detail-value cost">£{{ item.estimated_cost }}</span>
            </div>
            
            <div v-if="item.notes" class="detail-item">
              <span class="detail-label">Notes:</span>
              <span class="detail-value">{{ item.notes }}</span>
            </div>
            <!-- Rejection reason -->
            <div v-if="item.status === 'rejected' && item.rejection_reason" class="detail-item">
              <span class="detail-label">Rejection Reason:</span>
              <span class="detail-value">{{ item.rejection_reason }}</span>
            </div>
          </div>
          
          <div class="reservation-actions">
            <BaseButton 
              v-if="canCancelReservation(item)"
              variant="danger" 
              size="sm"
              @click="cancelReservation(item)"
            >
              Cancel
            </BaseButton>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- Empty State -->
    <BaseEmptyState
      v-if="!loading && filteredReservations.length === 0"
      :title="selectedStatus === 'all' ? 'No reservations found' : `No ${selectedStatus} reservations`"
      :description="selectedStatus === 'all' 
        ? 'You haven\'t made any equipment reservations yet.' 
        : `You don\'t have any ${selectedStatus} reservations.`"
      icon="calendar"
      :primary-action="{
        text: 'Browse Equipment',
        handler: () => $router.push('/devices')
      }"
    />

    <!-- Venue Image Modal -->
    <VenueImageModal
      :visible="showVenueModal"
      :venue="selectedVenueForModal"
      @close="closeVenueModal"
    />

    <!-- Location Image Modal for Accessories -->
    <BaseModal
      :visible="showLocationImageModal"
      :title="selectedLocationForModal?.location_name || 'Location Image'"
      size="large"
      @close="closeLocationImageModal"
    >
      <div v-if="selectedLocationForModal" class="location-image-modal-content">
        <div class="location-info">
          <h3>{{ selectedLocationForModal.location_name }}</h3>
          <p v-if="selectedLocationForModal.location_building" class="location-building">
            {{ selectedLocationForModal.location_building }}
          </p>
          <p class="accessory-name-in-modal">
            <BaseIcon name="package" :size="16" />
            {{ selectedLocationForModal.name }}
          </p>
        </div>
        <div class="location-image-container">
          <img 
            :src="selectedLocationForModal.location_image" 
            :alt="`Location image for ${selectedLocationForModal.location_name}`"
            class="location-image"
          />
        </div>
      </div>
      <template #footer>
        <BaseButton variant="outline" @click="closeLocationImageModal">
          Close
        </BaseButton>
      </template>
    </BaseModal>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { enhancedReservationAPI } from '@/api'
import { useToast } from '@/composables/useToast'
import { useAuth } from '@/composables/useAuth'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import ReservationCardSkeleton from '@/components/ui/ReservationCardSkeleton.vue'
import BaseEmptyState from '@/components/ui/BaseEmptyState.vue'
import FloorPlanViewer from '@/components/common/FloorPlanViewer.vue'
import { VenueImageModal } from '@/components/venues'

export default {
  name: 'MyReservations',
  components: {
    BaseButton,
    BaseCard,
    BaseIcon,
    BaseModal,
    ReservationCardSkeleton,
    BaseEmptyState,
    FloorPlanViewer,
    VenueImageModal
  },
  setup() {
    // Services
    const router = useRouter()
    const { showToast } = useToast()
    const { isAuthenticated } = useAuth()

    // Admin flag and auto-approve state (use hasPermission from useAuth)
    const { hasPermission } = useAuth()
    const isAdmin = computed(() => hasPermission('staff') || hasPermission('admin'))
    const autoApproveEnabled = ref(false)
    const toggleAutoApprove = () => {}

    // Reactive state
    const reservations = ref([])
    const loading = ref(false)
    const selectedStatus = ref('all')
    const showFloorPlan = ref(false)
    const selectedVenue = ref(null)
    const showVenueModal = ref(false)
    const selectedVenueForModal = ref(null)
    const showLocationImageModal = ref(false)
    const selectedLocationForModal = ref(null)
    const cancelDialogOpen = ref(false)

    // Filter options
    const statusFilters = ref([
      { value: 'all', label: 'All' },
      { value: 'pending', label: 'Pending' },
      { value: 'approved', label: 'Approved' },
      { value: 'rejected', label: 'Rejected' },
      { value: 'cancelled', label: 'Cancelled' }
    ])

    // Computed properties
    const filteredReservations = computed(() => {
      // Use only reservations (computer rentals have been removed)
      const allItems = reservations.value.map(r => ({ ...r, type: 'reservation' }))

      // Filter by status
      let filtered = allItems
      if (selectedStatus.value !== 'all') {
        filtered = allItems.filter(item => item.status === selectedStatus.value)
      }

      // Sort by creation date (newest first)
      return filtered.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    })

    const getStatusCount = (status) => {
      if (status === 'all') {
        return filteredReservations.value.length
      }
      return filteredReservations.value.filter(item => item.status === status).length
    }

    // Methods
    const fetchReservations = async () => {
      loading.value = true
      try {
        // Fetch enhanced reservations for current user (with venue info)
        const response = await enhancedReservationAPI.getUserReservations({})
        
        // Process the API response
        const reservationData = response.data.results || response.data || []
        console.log('Fetched reservations:', reservationData) // Debug log
        
        // Check accessories data
        if (reservationData.length > 0 && reservationData[0].accessories) {
          console.log('First reservation accessories:', reservationData[0].accessories)
        }
        
        reservations.value = reservationData.map(reservation => ({
          id: reservation.id,
          device_name: reservation.device_name || 'Unknown Device',
          device_type: reservation.device_type || 'Lab Equipment',
          device_id: reservation.device_id,
          status: reservation.status,
          workflow_status: reservation.workflow_status,
          start_time: reservation.start_time,
          end_time: reservation.end_time,
          notes: reservation.purpose || reservation.notes || '',
          venue: reservation.venue,
          venue_name: reservation.venue_name,
          image: reservation.venue?.image,
          rejection_reason: reservation.rejection_reason || '',
          created_at: reservation.created_at,
          updated_at: reservation.updated_at,
          accessories: reservation.accessories || [],
          type: 'reservation'
        }))
        
      } catch (error) {
        console.error('Failed to load reservations:', error)
        reservations.value = []
        handleError(error, 'Failed to load reservations')
      } finally {
        loading.value = false
      }
    }

    const loadAllBookings = async () => {
      loading.value = true
      try {
        await fetchReservations()
      } finally {
        loading.value = false
      }
    }

    const getStatusText = (status) => {
      const statusMap = {
        'pending': 'Pending Approval',
        'approved': 'Approved',
        'rejected': 'Rejected',
        'cancelled': 'Cancelled',
        'active': 'Active',
        'returned': 'Returned',
        'overdue': 'Overdue'
      }
      return statusMap[status] || status
    }
    
    const formatDateTime = (timestamp) => {
      return new Date(timestamp).toLocaleDateString('en-GB', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    const getDuration = (startTime, endTime) => {
      const start = new Date(startTime)
      const end = new Date(endTime)
      const diffMs = end - start
      const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
      const diffMinutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60))
      
      if (diffHours > 0) {
        return `${diffHours}h ${diffMinutes}m`
      }
      return `${diffMinutes}m`
    }
    
    const isUpcoming = (startTime) => {
      return new Date(startTime) > new Date()
    }
    
    const viewDetails = (item) => {
      // All reservations now use the unified system
      router.push(`/devices/${item.device_id || item.id}`)
    }
    
    const modifyReservation = (reservation) => {
      showToast('Modification feature coming soon', 'info')
      // Implement modification logic
    }
    
    const cancelReservation = async (item) => {
      if (cancelDialogOpen.value) {
        return
      }
      
      cancelDialogOpen.value = true
      try {
        const confirmed = confirm('Are you sure you want to cancel this reservation?')
        
        if (!confirmed) {
          return
        }

        loading.value = true
        
        try {
          await enhancedReservationAPI.cancel(item.id)
          showToast('Reservation cancelled successfully', 'success')
          
          // Reload all bookings to get fresh data
          await loadAllBookings()
        } catch (error) {
          console.error('Cancel error:', error)
          // Provide more specific error messages
          if (error.response?.status === 400) {
            const errorMsg = error.response?.data?.error || error.response?.data?.message || 'This reservation cannot be cancelled'
            showToast(errorMsg, 'error')
          } else if (error.response?.status === 403) {
            showToast('You do not have permission to cancel this reservation', 'error')
          } else if (error.response?.status === 401) {
            showToast('Please log in again to cancel this reservation', 'error')
          } else {
            handleError(error, 'Failed to cancel reservation')
          }
        } finally {
          loading.value = false
        }
      } finally {
        cancelDialogOpen.value = false
      }
    }

    const viewFloorPlan = (venue) => {
      if (venue && venue.image) {
        selectedVenue.value = venue
        showFloorPlan.value = true
      } else {
        showToast('Floor plan not available for this venue', 'info')
      }
    }

    const closeFloorPlan = () => {
      showFloorPlan.value = false
      selectedVenue.value = null
    }

    const openVenueModal = (venue) => {
      selectedVenueForModal.value = venue
      showVenueModal.value = true
    }

    const closeVenueModal = () => {
      showVenueModal.value = false
      selectedVenueForModal.value = null
    }

    const openLocationImageModal = (accessory) => {
      console.log('Opening location image modal for:', accessory)
      console.log('Has location_image:', !!accessory.location_image)
      selectedLocationForModal.value = accessory
      showLocationImageModal.value = true
    }

    const closeLocationImageModal = () => {
      showLocationImageModal.value = false
      selectedLocationForModal.value = null
    }

    const getWorkflowStatusText = (status) => {
      const statusMap = {
        'device_selected': 'Device Selected',
        'info_filled': 'Information Filled',
        'venue_selected': 'Venue Selected',
        'location_confirmed': 'Location Confirmed',
        'pending_approval': 'Pending Approval',
        'approved': 'Approved',
        'rejected': 'Rejected',
        'completed': 'Completed'
      }
      return statusMap[status] || status
    }

    const canCancelReservation = (item) => {
      // Users can only cancel while the reservation is still pending approval
      if (item.status !== 'pending') {
        return false
      }
      
      // Prevent cancellation if reservation has already started
      const now = new Date()
      const startTime = new Date(item.start_time)
      return startTime > now
    }



    const returnRental = (rental) => {
      showToast('Return rental feature coming soon', 'info')
      // Implement return rental logic
    }

    const extendRental = (rental) => {
      showToast('Extend rental feature coming soon', 'info')
      // Implement extend rental logic
    }
    
    const handleError = (error, defaultMessage) => {
      console.error('API Error:', error)
      
      if (error.apiError) {
        showToast(error.apiError.message, 'error')
        
        if (error.apiError.type === 'network') {
          showToast('Please check if the backend server is running on port 8000', 'warning')
        }
      } else {
        showToast(defaultMessage, 'error')
      }
    }

    // Keyboard navigation for filters
    const handleStatusFilterKeydown = (event, index) => {
      const filters = statusFilters.value
      let newIndex = index
      
      switch (event.key) {
        case 'ArrowRight':
        case 'ArrowDown':
          newIndex = (index + 1) % filters.length
          break
        case 'ArrowLeft':
        case 'ArrowUp':
          newIndex = (index - 1 + filters.length) % filters.length
          break
        case 'Home':
          newIndex = 0
          break
        case 'End':
          newIndex = filters.length - 1
          break
        case 'Enter':
        case ' ':
          event.preventDefault()
          selectedStatus.value = filters[index].value
          return
        default:
          return
      }
      
      if (newIndex !== index) {
        event.preventDefault()
        selectedStatus.value = filters[newIndex].value
        
        // Focus the new button
        const nextButton = event.target.parentElement.children[newIndex]
        if (nextButton) {
          nextButton.focus()
        }
      }
    }

    // Lifecycle
    onMounted(() => {
      loadAllBookings()
    })

    return {
      // Admin controls
      isAdmin,
      autoApproveEnabled,
      toggleAutoApprove,

      // State
      reservations,
      loading,
      selectedStatus,
      statusFilters,
      showFloorPlan,
      selectedVenue,
      showVenueModal,
      selectedVenueForModal,
      showLocationImageModal,
      selectedLocationForModal,
      
      // Computed
      filteredReservations,
      getStatusCount,
      
      // Methods
      fetchReservations,
      loadAllBookings,
      getStatusText,
      formatDateTime,
      getDuration,
      isUpcoming,
      viewDetails,
      modifyReservation,
      cancelReservation,
      viewFloorPlan,
      closeFloorPlan,
      openVenueModal,
      closeVenueModal,
      openLocationImageModal,
      closeLocationImageModal,
      getWorkflowStatusText,
      canCancelReservation,
      returnRental,
      extendRental,
      handleError,
      handleStatusFilterKeydown
    }
  }
}
</script>
<style scoped>
.my-reservations {
  width: 100%;
}

/* Page Header */
.page-header {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  margin-bottom: 1.5rem;
}

.page-title {
  font-size: var(--text-3xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
  font-family: var(--font-family-heading);
}

.page-subtitle {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin: 0;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
}

/* Filter Section */
.filter-section {
  margin-bottom: var(--space-8);
}

.filter-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  align-items: center;
}

.filter-group-title {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.filter-buttons {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.filter-btn {
  padding: var(--space-2) var(--space-4);
  border: 1px solid var(--cardiff-gray-300);
  background: var(--bg-primary);
  color: var(--text-secondary);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.filter-btn:hover {
  border-color: var(--cardiff-red);
  color: var(--cardiff-red);
}

.filter-btn.active {
  background: var(--cardiff-red);
  border-color: var(--cardiff-red);
  color: var(--text-inverse);
}

.filter-count {
  background: rgba(255, 255, 255, 0.2);
  color: inherit;
  padding: 0.125rem 0.375rem;
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  min-width: 1.25rem;
  text-align: center;
}

.filter-btn:not(.active) .filter-count {
  background: var(--cardiff-gray-100);
  color: var(--text-secondary);
}

/* Loading state handled by skeleton components */

/* Reservations List */
.reservations-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  margin-bottom: var(--space-8);
}

.reservation-card {
  transition: transform 0.2s ease;
}

.reservation-card:hover {
  transform: translateY(-1px);
}

.reservation-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.reservation-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--space-4);
}

.device-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex: 1;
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

.device-details {
  flex: 1;
}

.device-name {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
  font-family: var(--font-family-heading);
}

.device-type {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  margin: 0;
}

.reservation-status {
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  flex-shrink: 0;
}

.status-pending {
  background: var(--color-warning);
  color: var(--text-inverse);
}

.status-approved {
  background: var(--color-success);
  color: var(--text-inverse);
}

.status-rejected {
  background: var(--color-error);
  color: var(--text-inverse);
}

.status-cancelled {
  background: var(--cardiff-gray-500);
  color: var(--text-inverse);
}

.reservation-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.detail-label {
  font-size: var(--text-xs);
  color: var(--text-secondary);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.detail-value {
  font-size: var(--text-sm);
  color: var(--text-primary);
  font-weight: 500;
}

.reservation-actions {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

/* Enhanced Reservation Features */
.rental-card {
  border-left: 4px solid var(--color-info);
}

.rental-icon {
  background: var(--color-info-50);
  color: var(--color-info);
}

.type-badge {
  display: inline-block;
  background: var(--color-info);
  color: var(--text-inverse);
  padding: 0.125rem 0.375rem;
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  margin-left: var(--space-2);
}

.workflow-status {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  margin-top: var(--space-1);
}

/* Venue Section */
.venue-section {
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
  padding: var(--space-4);
  border-left: 3px solid var(--cardiff-red);
}

.venue-header {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-3);
}

.venue-header h4 {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.venue-details {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.venue-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

.venue-name {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
}

.venue-name-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  background: var(--bg-primary);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: left;
  width: 100%;
}

.venue-name-button:hover {
  background: var(--cardiff-gray-50);
  border-color: var(--cardiff-red);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(216, 32, 39, 0.1);
}

.venue-name-button:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

.venue-name-button:active {
  transform: translateY(0);
  box-shadow: 0 1px 4px rgba(216, 32, 39, 0.1);
}

.venue-image-icon {
  color: var(--cardiff-red);
  flex-shrink: 0;
}

.venue-click-hint {
  font-size: var(--text-xs);
  color: var(--text-secondary);
  margin-left: auto;
  flex-shrink: 0;
}

.floor-plan-btn {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
}

/* Rental Accessories */
.rental-accessories {
  background: var(--color-info-50);
  border-radius: var(--radius-md);
  padding: var(--space-4);
  border-left: 3px solid var(--color-info);
}

/* Cost styling */
.detail-value.cost {
  font-weight: 600;
  color: var(--color-success);
  font-size: var(--text-base);
}

/* Floor Plan Modal */
.floor-plan-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--space-4);
}

.floor-plan-modal {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  max-width: 800px;
  width: 100%;
  max-height: 80vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-6);
  border-bottom: 1px solid var(--cardiff-gray-200);
  background: var(--bg-secondary);
}

.modal-header h3 {
  margin: 0;
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  font-family: var(--font-family-heading);
}

.modal-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4);
}

/* Additional status styles */
.status-active {
  background: var(--color-success);
  color: var(--text-inverse);
}

.status-returned {
  background: var(--cardiff-gray-400);
  color: var(--text-inverse);
}

.status-overdue {
  background: var(--color-error);
  color: var(--text-inverse);
  animation: pulse 2s infinite;
}

/* Empty state handled by BaseEmptyState component */

/* Responsive Design */
@media (max-width: 768px) {
  .page-title {
    font-size: var(--text-2xl);
  }
  
  .page-subtitle {
    font-size: var(--text-base);
  }
  
  .filter-content {
    gap: var(--space-4);
  }
  
  .filter-group {
    align-items: stretch;
  }
  
  .filter-buttons {
    justify-content: center;
    gap: var(--space-1);
  }
  
  .filter-btn {
    padding: var(--space-2) var(--space-3);
    font-size: var(--text-xs);
    min-height: 44px; /* Touch target size */
  }
  
  .reservation-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-3);
  }
  
  .reservation-details {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }
  
  .reservation-actions {
    flex-direction: column;
    gap: var(--space-3);
  }
  
  .reservation-actions .base-button {
    width: 100%;
    justify-content: center;
    min-height: 44px;
  }
  
  /* Enhanced features responsive */
  .venue-section,
  .rental-accessories {
    padding: var(--space-3);
    margin: var(--space-3) 0;
  }
  
  .venue-info {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
  
  .specs-grid {
    grid-template-columns: 1fr;
    gap: var(--space-3);
  }
  
  .floor-plan-modal {
    width: 100%;
    height: 100vh;
    max-height: 100vh;
    border-radius: 0;
  }
  
  .modal-header {
    padding: var(--space-4);
  }
  
  .modal-content {
    padding: var(--space-3);
  }
}

@media (max-width: 480px) {
  .page-header {
    margin-bottom: var(--space-6);
    text-align: left;
    padding: 0 var(--space-2);
  }
  
  .page-title {
    font-size: var(--text-xl);
  }
  
  .page-subtitle {
    font-size: var(--text-sm);
  }
  
  .filter-section {
    margin-bottom: var(--space-6);
  }
  
  .filter-content {
    gap: var(--space-3);
  }
  
  .filter-group-title {
    font-size: var(--text-xs);
  }
  
  .filter-btn {
    padding: var(--space-3) var(--space-4);
    font-size: var(--text-sm);
  }
  
  .device-info {
    gap: var(--space-2);
  }
  
  .device-icon {
    width: 40px;
    height: 40px;
    font-size: 1rem;
  }
  
  .device-name {
    font-size: var(--text-base);
    line-height: 1.4;
  }
  
  .device-type {
    font-size: var(--text-sm);
  }
  
  .reservation-details {
    padding: var(--space-3);
  }
  
  .detail-label {
    font-size: var(--text-xs);
  }
  
  .detail-value {
    font-size: var(--text-sm);
  }
  
  .venue-section,
  .rental-accessories {
    padding: var(--space-2);
    margin: var(--space-2) 0;
  }
  
  .venue-header,
  .specs-header {
    margin-bottom: var(--space-2);
  }
  
  .venue-header h4,
  .specs-header h4 {
    font-size: var(--text-sm);
  }
  
  .venue-name {
    font-size: var(--text-sm);
  }
  
  .floor-plan-btn {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
  }
  
  .spec-item {
    gap: 0;
  }
  
  .spec-label {
    font-size: var(--text-xs);
  }
  
  .spec-value {
    font-size: var(--text-sm);
  }
  
  .workflow-status {
    font-size: var(--text-xs);
  }
  
  .type-badge {
    font-size: var(--text-xs);
    padding: 0.125rem 0.25rem;
  }
}

/* Landscape orientation on mobile */
@media (max-width: 768px) and (orientation: landscape) {
  .filter-content {
    flex-direction: row;
    justify-content: space-around;
    align-items: flex-start;
  }
  
  .filter-group {
    flex: 1;
    max-width: 300px;
  }
  
  .reservation-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .reservation-actions .base-button {
    flex: 1;
    min-width: 120px;
    width: auto;
  }
  
  .floor-plan-modal {
    height: 90vh;
    border-radius: var(--radius-lg);
  }
}

/* Touch device improvements */
@media (hover: none) and (pointer: coarse) {
  .reservation-card {
    padding: var(--space-2);
  }
  
  .reservation-card:hover {
    transform: none; /* Disable hover effects on touch devices */
  }
  
  .filter-btn,
  .reservation-actions .base-button {
    min-height: 44px;
  }
  
  .floor-plan-btn {
    min-height: 36px;
    padding: var(--space-2) var(--space-3);
  }
  
  .floor-plan-modal-overlay {
    padding: var(--space-2);
  }
}

/* High DPI displays */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) {
  .device-icon {
    image-rendering: -webkit-optimize-contrast;
    image-rendering: crisp-edges;
  }
}

/* Reduced motion preferences */
@media (prefers-reduced-motion: reduce) {
  .reservation-card {
    transition: none;
  }
  
  .reservation-card:hover {
    transform: none;
  }
  
  .status-overdue {
    animation: none;
  }
  
  .floor-plan-modal {
    animation: none;
  }
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .reservation-status {
    border: 2px solid currentColor;
  }
  
  .type-badge {
    border: 1px solid currentColor;
  }
  
  .venue-section {
    border-left-width: 4px;
  }
  
  .rental-accessories {
    border-left-width: 4px;
  }
  
  .rental-card {
    border-left-width: 6px;
  }
}

/* Accessory Location Button */
.accessory-location-button {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-2);
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: var(--text-sm);
  color: var(--text-secondary);
  text-align: left;
}

.accessory-location-button:hover {
  background: var(--cardiff-gray-50);
  border-color: var(--cardiff-red);
  color: var(--cardiff-red);
}

.accessory-location-button:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

.location-image-icon {
  color: var(--cardiff-red);
  flex-shrink: 0;
}

.location-click-hint {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  margin-left: var(--space-1);
}

.accessory-location-button:hover .location-click-hint {
  color: var(--cardiff-red);
}

/* Location Image Modal */
.location-image-modal-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.location-info {
  padding: var(--space-4);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--cardiff-red);
}

.location-info h3 {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
}

.location-building {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  margin: 0 0 var(--space-2) 0;
}

.accessory-name-in-modal {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-base);
  font-weight: 500;
  color: var(--text-primary);
  margin: 0;
}

.location-image-container {
  width: 100%;
  max-height: 60vh;
  overflow: hidden;
  border-radius: var(--radius-md);
  background: var(--cardiff-gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
}

.location-image {
  width: 100%;
  height: auto;
  max-height: 60vh;
  object-fit: contain;
}

/* Print styles */
@media print {
  .filter-section,
  .reservation-actions,
  .floor-plan-modal-overlay {
    display: none;
  }
  
  .reservation-card {
    break-inside: avoid;
    margin-bottom: var(--space-4);
  }
  
  .page-header {
    margin-bottom: var(--space-4);
  }
}
</style>