<template>
  <div class="venue-selection-step">
    <!-- Reservation Time Summary -->
    <div class="time-summary">
      <el-card class="summary-card">
        <template #header>
          <h3>Reservation Time</h3>
        </template>
        <div class="time-info">
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="time-item">
                <label>Start Time:</label>
                <div class="time-value">{{ formatDateTime(reservationTime.startTime) }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="time-item">
                <label>End Time:</label>
                <div class="time-value">{{ formatDateTime(reservationTime.endTime) }}</div>
              </div>
            </el-col>
          </el-row>
          <div class="duration-info">
            <el-tag type="info">Duration: {{ formatDuration(duration) }}</el-tag>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Location Info -->
    <div v-if="location" class="location-info">
      <el-card>
        <template #header>
          <h3>Lab Location</h3>
        </template>
        <div class="location-details">
          <h4>{{ location.name }}</h4>
          <p v-if="location.building">{{ location.building }}</p>
          <p v-if="location.room">Room: {{ location.room }}</p>
          <p v-if="location.description">{{ location.description }}</p>
        </div>
      </el-card>
    </div>

    <!-- Venue Selection -->
    <div class="venue-selection">
      <el-card>
        <template #header>
          <div class="venue-header">
            <h3>Select Venue</h3>
            <el-button 
              type="text" 
              :loading="loadingVenues"
              @click="loadAvailableVenues"
            >
              <el-icon><Refresh /></el-icon>
              Refresh
            </el-button>
          </div>
        </template>

        <div v-loading="loadingVenues" class="venues-content">
          <!-- Available Venues -->
          <div v-if="availableVenues.length > 0" class="venues-grid">
            <div
              v-for="venue in availableVenues"
              :key="venue.id"
              class="venue-card"
              :class="{ 'selected': selectedVenue?.id === venue.id }"
              @click="handleVenueSelect(venue)"
            >
              <div class="venue-header-info">
                <h4>{{ venue.name }}</h4>
                <el-tag 
                  :type="getAvailabilityTagType(venue)"
                  size="small"
                >
                  {{ getAvailabilityText(venue) }}
                </el-tag>
              </div>
              
              <div class="venue-details">
                <p v-if="venue.description">{{ venue.description }}</p>
                
                <div class="venue-stats">
                  <div class="stat-item">
                    <el-icon><Users /></el-icon>
                    <span>Capacity: {{ venue.capacity }}</span>
                  </div>
                  <div class="stat-item">
                    <el-icon><Clock /></el-icon>
                    <span>Usage: {{ Math.round(venue.usage_percentage) }}%</span>
                  </div>
                </div>

                <div class="venue-status">
                  <div class="status-bar">
                    <div 
                      class="status-fill"
                      :style="{ width: venue.usage_percentage + '%' }"
                    ></div>
                  </div>
                  <span class="status-text">
                    {{ venue.current_usage }}/{{ venue.capacity }} in use
                  </span>
                </div>
              </div>

              <div v-if="selectedVenue?.id === venue.id" class="selected-indicator">
                <el-icon><Check /></el-icon>
              </div>
            </div>
          </div>

          <!-- No Available Venues -->
          <div v-else-if="!loadingVenues" class="no-venues">
            <el-empty description="No venues available for the selected time">
              <el-button type="primary" @click="loadAvailableVenues">
                Check Again
              </el-button>
            </el-empty>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Location Image Preview -->
    <div v-if="location && location.image_url" class="location-image-preview">
      <el-card>
        <template #header>
          <div class="location-image-header">
            <h3>Location Image</h3>
            <el-button type="text" @click="showLocationImageModal = true">
              <el-icon><ZoomIn /></el-icon>
              View Full Size
            </el-button>
          </div>
        </template>
        
        <div class="location-image-content">
          <img 
            :src="location.image_url" 
            :alt="`Location image for ${location.name}`"
            class="location-image"
            @click="showLocationImageModal = true"
          />
        </div>
      </el-card>
    </div>

    <!-- Selected Venue Image -->
    <div v-if="selectedVenue && selectedVenue.image_url" class="selected-venue-summary">
      <el-card class="summary-card selected">
        <template #header>
          <div class="summary-header">
            <h3>Selected Venue</h3>
            <el-button type="text" @click="clearSelection">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
        </template>
        <div class="venue-image-content">
          <img 
            :src="selectedVenue.image_url" 
            :alt="`Venue image for ${selectedVenue.name}`"
            class="venue-image"
          />
        </div>
      </el-card>
    </div>

    <!-- Action Buttons -->
    <div class="actions-section">
      <el-button @click="handlePrevious">
        <el-icon><ArrowLeft /></el-icon>
        Previous
      </el-button>
      
      <el-button 
        type="primary" 
        :disabled="!selectedVenue"
        @click="handleNext"
      >
        Continue to Confirmation
        <el-icon><ArrowRight /></el-icon>
      </el-button>
    </div>

    <!-- Location Image Modal -->
    <el-dialog
      v-model="showLocationImageModal"
      title="Location Image"
      width="80%"
      center
    >
      <div class="location-image-modal">
        <img 
          v-if="location?.image_url"
          :src="location.image_url" 
          :alt="`Location image for ${location?.name}`"
          class="modal-location-image"
        />
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Refresh, Users, Clock, Check, ZoomIn, Close, 
  ArrowLeft, ArrowRight 
} from '@element-plus/icons-vue'

// Import API services
import { venueAPI } from '@/api/venues'
import { locationAPI } from '@/api/locations'

export default {
  name: 'VenueSelectionStep',
  components: {
    Refresh,
    Users,
    Clock,
    Check,
    ZoomIn,
    Close,
    ArrowLeft,
    ArrowRight
  },
  props: {
    selectedVenue: {
      type: Object,
      default: null
    },
    reservationTime: {
      type: Object,
      required: true
    },
    location: {
      type: Object,
      default: null
    }
  },
  emits: ['update:selectedVenue', 'venue-selected', 'next', 'previous'],
  setup(props, { emit }) {
    // Reactive state
    const loadingVenues = ref(false)
    const availableVenues = ref([])
    const showLocationImageModal = ref(false)
    const locationDetails = ref(props.location || null)

    // Computed properties
    const duration = computed(() => {
      if (!props.reservationTime.startTime || !props.reservationTime.endTime) {
        return 0
      }
      
      const start = new Date(props.reservationTime.startTime)
      const end = new Date(props.reservationTime.endTime)
      return end - start
    })

    // Methods
    const formatDateTime = (dateTimeString) => {
      if (!dateTimeString) return 'Not set'
      
      const date = new Date(dateTimeString)
      return date.toLocaleString('en-GB', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const formatDuration = (milliseconds) => {
      const hours = Math.floor(milliseconds / (1000 * 60 * 60))
      const minutes = Math.floor((milliseconds % (1000 * 60 * 60)) / (1000 * 60))
      
      if (hours > 0 && minutes > 0) {
        return `${hours}h ${minutes}m`
      } else if (hours > 0) {
        return `${hours}h`
      } else {
        return `${minutes}m`
      }
    }

    const loadAvailableVenues = async () => {
      try {
        loadingVenues.value = true
        
        const response = await venueAPI.checkAvailability({
          start_time: props.reservationTime.startTime,
          end_time: props.reservationTime.endTime,
          location_id: locationDetails.value?.id
        })
        
        availableVenues.value = response.data.available_venues || []
        
        if (availableVenues.value.length === 0) {
          ElMessage.warning('No venues available for the selected time')
        }
        
      } catch (error) {
        console.error('Failed to load available venues:', error)
        ElMessage.error('Failed to load available venues')
        availableVenues.value = []
      } finally {
        loadingVenues.value = false
      }
    }

    const loadLocationDetails = async () => {
      if (!locationDetails.value?.id) return
      
      try {
        const response = await locationAPI.getDetails(locationDetails.value.id)
        locationDetails.value = {
          ...locationDetails.value,
          ...response.data.location,
          image_url: response.data.image_url
        }
      } catch (error) {
        console.warn('Failed to load location details:', error)
      }
    }

    const handleVenueSelect = (venue) => {
      emit('update:selectedVenue', venue)
      emit('venue-selected', venue)
      
      ElMessage.success(`Selected ${venue.name}`)
      // Simplify: auto-advance to submission by signaling parent (parent now submits on venue-selected)
    }

    const clearSelection = () => {
      emit('update:selectedVenue', null)
    }

    const getAvailabilityTagType = (venue) => {
      if (!venue.is_available) return 'danger'
      if (venue.usage_percentage > 80) return 'warning'
      return 'success'
    }

    const getAvailabilityText = (venue) => {
      if (!venue.is_available) return 'Full'
      if (venue.usage_percentage > 80) return 'Limited'
      return 'Available'
    }

    const handleNext = () => {
      if (props.selectedVenue) {
        emit('next')
      }
    }

    const handlePrevious = () => {
      emit('previous')
    }

    // Watchers
    watch(
      () => props.reservationTime,
      (newTime) => {
        if (newTime.startTime && newTime.endTime) {
          loadAvailableVenues()
        }
      },
      { deep: true, immediate: true }
    )

    watch(
      () => props.location,
      (newLocation) => {
        locationDetails.value = newLocation
        if (newLocation) {
          loadLocationDetails()
        }
      },
      { immediate: true }
    )

    // Lifecycle
    onMounted(() => {
      if (props.reservationTime.startTime && props.reservationTime.endTime) {
        loadAvailableVenues()
      }
      
      if (locationDetails.value) {
        loadLocationDetails()
      }
    })

    return {
      // State
      loadingVenues,
      availableVenues,
      showLocationImageModal,
      locationDetails,
      
      // Computed
      duration,
      
      // Methods
      formatDateTime,
      formatDuration,
      loadAvailableVenues,
      handleVenueSelect,
      clearSelection,
      getAvailabilityTagType,
      getAvailabilityText,
      handleNext,
      handlePrevious
    }
  }
}
</script>

<style scoped>
.venue-selection-step {
  padding: 20px 0;
}

.time-summary,
.location-info,
.venue-selection,
.floor-plan-preview,
.selected-venue-summary {
  margin-bottom: 30px;
}

.summary-card {
  border-left: 4px solid #D82027;
}

.summary-card.selected {
  border-left-color: #10B981;
  background: #f0fdf4;
}

.time-info {
  padding: 10px 0;
}

.time-item {
  margin-bottom: 10px;
}

.time-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.time-value {
  font-size: 1.1em;
  color: #374151;
  font-weight: 500;
}

.duration-info {
  margin-top: 15px;
  text-align: center;
}

.location-details h4 {
  margin: 0 0 8px 0;
  color: #D82027;
}

.location-details p {
  margin: 4px 0;
  color: #6b7280;
}

.venue-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.venue-header h3 {
  margin: 0;
}

.venues-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.venue-card {
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  background: white;
}

.venue-card:hover {
  border-color: #D82027;
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.1);
  transform: translateY(-2px);
}

.venue-card.selected {
  border-color: #10B981;
  background: #f0fdf4;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
}

.venue-header-info {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.venue-header-info h4 {
  margin: 0;
  color: #374151;
  font-size: 1.2em;
}

.venue-details p {
  margin: 0 0 15px 0;
  color: #6b7280;
  line-height: 1.4;
}

.venue-stats {
  margin-bottom: 15px;
}

.stat-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  color: #6b7280;
  font-size: 0.9em;
}

.stat-item .el-icon {
  margin-right: 6px;
  color: #9ca3af;
}

.venue-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-bar {
  flex: 1;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
}

.status-fill {
  height: 100%;
  background: linear-gradient(90deg, #10B981, #F59E0B, #EF4444);
  transition: width 0.3s ease;
}

.status-text {
  font-size: 0.85em;
  color: #6b7280;
  white-space: nowrap;
}

.selected-indicator {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 30px;
  height: 30px;
  background: #10B981;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.no-venues {
  text-align: center;
  padding: 60px 20px;
}

.floor-plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.floor-plan-content {
  text-align: center;
}

.floor-plan-image {
  max-width: 100%;
  height: auto;
  border-radius: 8px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.floor-plan-image:hover {
  transform: scale(1.02);
}

.floor-plan-description {
  margin-top: 15px;
  color: #6b7280;
  font-style: italic;
}

.venue-summary-content h4 {
  margin: 0 0 8px 0;
  color: #10B981;
}

.venue-summary-content p {
  margin: 0 0 20px 0;
  color: #6b7280;
}

.summary-stats {
  background: white;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.stat {
  text-align: center;
}

.stat-value {
  font-size: 1.5em;
  font-weight: bold;
  color: #10B981;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.9em;
  color: #6b7280;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-header h3 {
  margin: 0;
  color: #10B981;
}

.actions-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.floor-plan-modal {
  text-align: center;
}

.modal-floor-plan-image {
  max-width: 100%;
  height: auto;
  border-radius: 8px;
}

.modal-description {
  margin-top: 20px;
  color: #6b7280;
  font-style: italic;
}

/* Responsive Design */
@media (max-width: 768px) {
  .venues-grid {
    grid-template-columns: 1fr;
  }
  
  .actions-section {
    flex-direction: column;
    gap: 15px;
  }
  
  .actions-section .el-button {
    width: 100%;
  }
  
  .venue-header-info {
    flex-direction: column;
    gap: 10px;
  }
  
  .venue-status {
    flex-direction: column;
    gap: 8px;
  }
  
  .summary-stats .el-col {
    margin-bottom: 15px;
  }
}

/* Cardiff University Theme */
.el-button--primary {
  --el-button-bg-color: #D82027;
  --el-button-border-color: #D82027;
}

.el-button--primary:hover {
  --el-button-bg-color: #C53030;
  --el-button-border-color: #C53030;
}

/* Loading states */
.venues-content.el-loading-parent--relative {
  min-height: 200px;
}

/* Animations */
.venue-card {
  animation: fadeInUp 0.3s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>