<template>
  <div class="floor-plan-confirmation-step">
    <!-- Step Header -->
    <div class="step-header">
      <h3>Confirm Your Venue Location</h3>
      <p>Review the floor plan and confirm your selected venue location</p>
    </div>

    <!-- Selected Venue Summary -->
    <div v-if="selectedVenue" class="venue-summary">
      <el-card class="summary-card">
        <template #header>
          <div class="summary-header">
            <h4>Selected Venue</h4>
            <el-tag type="success" size="large">
              <el-icon><Check /></el-icon>
              Confirmed
            </el-tag>
          </div>
        </template>
        
        <div class="venue-info">
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="info-item">
                <label>Venue Name:</label>
                <div class="info-value">{{ selectedVenue.name }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="info-item">
                <label>Capacity:</label>
                <div class="info-value">{{ selectedVenue.capacity }} people</div>
              </div>
            </el-col>
          </el-row>
          
          <div v-if="selectedVenue.description" class="venue-description">
            <label>Description:</label>
            <p>{{ selectedVenue.description }}</p>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Floor Plan Viewer -->
    <div class="floor-plan-section">
      <el-card>
        <template #header>
          <div class="floor-plan-header">
            <h4>Lab Floor Plan</h4>
            <div class="header-actions">
              <el-button type="text" @click="toggleFullscreen">
                <el-icon><FullScreen /></el-icon>
                {{ isFullscreen ? 'Exit Fullscreen' : 'Fullscreen' }}
              </el-button>
              <el-button type="text" @click="refreshFloorPlan">
                <el-icon><Refresh /></el-icon>
                Refresh
              </el-button>
            </div>
          </div>
        </template>

        <!-- Floor Plan Viewer Component -->
        <FloorPlanViewer
          :location="location"
          :floor-plan-image="floorPlanImage"
          :floor-plan-description="floorPlanDescription"
          :venues="[selectedVenue]"
          :selected-venue="selectedVenue"
          :loading="loadingFloorPlan"
          @venue-selected="handleVenueReselect"
          @venue-clicked="handleVenueClick"
        />

        <!-- Floor Plan Instructions -->
        <div class="floor-plan-instructions">
          <el-alert
            title="Floor Plan Guide"
            type="info"
            :closable="false"
            show-icon
          >
            <template #default>
              <ul>
                <li>Your selected venue is highlighted in <strong style="color: #D82027;">red</strong> on the floor plan</li>
                <li>Use the zoom controls to get a better view of the venue location</li>
                <li>Click on the venue marker to see additional details</li>
                <li>If you need to change your venue selection, go back to the previous step</li>
              </ul>
            </template>
          </el-alert>
        </div>
      </el-card>
    </div>

    <!-- Reservation Summary -->
    <div class="reservation-summary">
      <el-card>
        <template #header>
          <h4>Reservation Summary</h4>
        </template>
        
        <div class="summary-content">
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="summary-item">
                <label>Device:</label>
                <div class="summary-value">{{ reservationData.device?.name || 'Not selected' }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="summary-item">
                <label>Venue:</label>
                <div class="summary-value">{{ selectedVenue?.name || 'Not selected' }}</div>
              </div>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="summary-item">
                <label>Start Time:</label>
                <div class="summary-value">{{ formatDateTime(reservationData.startTime) }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="summary-item">
                <label>End Time:</label>
                <div class="summary-value">{{ formatDateTime(reservationData.endTime) }}</div>
              </div>
            </el-col>
          </el-row>
          
          <div class="summary-item">
            <label>Purpose:</label>
            <div class="summary-value">{{ reservationData.purpose || 'Not specified' }}</div>
          </div>
          
          <div v-if="reservationData.notes" class="summary-item">
            <label>Notes:</label>
            <div class="summary-value">{{ reservationData.notes }}</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Confirmation Actions -->
    <div class="confirmation-actions">
      <el-card>
        <div class="actions-content">
          <div class="confirmation-message">
            <el-icon class="confirmation-icon"><InfoFilled /></el-icon>
            <div class="message-text">
              <h4>Ready to Proceed?</h4>
              <p>Please confirm that the venue location shown on the floor plan is correct for your reservation.</p>
            </div>
          </div>
          
          <div class="action-buttons">
            <el-button @click="handlePrevious">
              <el-icon><ArrowLeft /></el-icon>
              Back to Venue Selection
            </el-button>
            
            <el-button 
              type="primary" 
              size="large"
              @click="handleConfirm"
              :disabled="!selectedVenue"
            >
              Confirm Location & Continue
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Check, FullScreen, Refresh, InfoFilled, 
  ArrowLeft, ArrowRight 
} from '@element-plus/icons-vue'

// Import FloorPlanViewer component
import FloorPlanViewer from '@/components/floorplan/FloorPlanViewer.vue'

// Import API services
import { locationAPI } from '@/api/locations'

export default {
  name: 'FloorPlanConfirmationStep',
  components: {
    FloorPlanViewer,
    Check,
    FullScreen,
    Refresh,
    InfoFilled,
    ArrowLeft,
    ArrowRight
  },
  props: {
    selectedVenue: {
      type: Object,
      required: true
    },
    location: {
      type: Object,
      default: null
    },
    reservationData: {
      type: Object,
      required: true
    }
  },
  emits: ['next', 'previous', 'venue-reselected', 'confirmed'],
  setup(props, { emit }) {
    // Reactive state
    const loadingFloorPlan = ref(false)
    const floorPlanImage = ref(null)
    const floorPlanDescription = ref(null)
    const isFullscreen = ref(false)

    // Computed properties
    const canConfirm = computed(() => {
      return !!(props.selectedVenue && floorPlanImage.value)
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

    const loadFloorPlan = async () => {
      if (!props.location?.id) {
        console.warn('No location provided for floor plan')
        return
      }

      try {
        loadingFloorPlan.value = true
        
        const response = await locationAPI.getDetails(props.location.id)
        
        floorPlanImage.value = response.data.image_url
        
        if (!floorPlanImage.value) {
          ElMessage.warning('No floor plan available for this location')
        }
        
      } catch (error) {
        console.error('Failed to load floor plan:', error)
        ElMessage.error('Failed to load floor plan')
      } finally {
        loadingFloorPlan.value = false
      }
    }

    const refreshFloorPlan = () => {
      loadFloorPlan()
    }

    const toggleFullscreen = () => {
      isFullscreen.value = !isFullscreen.value
      // This would be handled by the FloorPlanViewer component
    }

    const handleVenueReselect = (venue) => {
      emit('venue-reselected', venue)
    }

    const handleVenueClick = (venue) => {
      // Show venue details or allow reselection
      ElMessage.info(`Clicked on ${venue.name}`)
    }

    const handlePrevious = () => {
      emit('previous')
    }

    const handleConfirm = () => {
      if (!canConfirm.value) {
        ElMessage.warning('Please ensure a venue is selected and floor plan is loaded')
        return
      }

      // Emit confirmation event
      emit('confirmed', {
        venue: props.selectedVenue,
        floorPlanConfirmed: true,
        timestamp: new Date().toISOString()
      })

      // Proceed to next step
      emit('next')
      
      ElMessage.success('Venue location confirmed!')
    }

    // Watchers
    watch(
      () => props.location,
      (newLocation) => {
        if (newLocation) {
          loadFloorPlan()
        }
      },
      { immediate: true }
    )

    // Lifecycle
    onMounted(() => {
      if (props.location) {
        loadFloorPlan()
      }
    })

    return {
      // State
      loadingFloorPlan,
      floorPlanImage,
      floorPlanDescription,
      isFullscreen,
      
      // Computed
      canConfirm,
      
      // Methods
      formatDateTime,
      loadFloorPlan,
      refreshFloorPlan,
      toggleFullscreen,
      handleVenueReselect,
      handleVenueClick,
      handlePrevious,
      handleConfirm
    }
  }
}
</script>

<style scoped>
.floor-plan-confirmation-step {
  padding: 20px 0;
}

.step-header {
  text-align: center;
  margin-bottom: 30px;
}

.step-header h3 {
  margin: 0 0 8px 0;
  color: #D82027;
  font-size: 1.5em;
}

.step-header p {
  margin: 0;
  color: #6b7280;
  font-size: 1.1em;
}

.venue-summary,
.floor-plan-section,
.reservation-summary,
.confirmation-actions {
  margin-bottom: 30px;
}

.summary-card {
  border-left: 4px solid #10B981;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-header h4 {
  margin: 0;
  color: #10B981;
}

.venue-info {
  padding: 10px 0;
}

.info-item {
  margin-bottom: 15px;
}

.info-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.info-value {
  font-size: 1.1em;
  color: #374151;
  font-weight: 500;
}

.venue-description {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #e5e7eb;
}

.venue-description label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 8px;
}

.venue-description p {
  margin: 0;
  color: #374151;
  line-height: 1.5;
}

.floor-plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.floor-plan-header h4 {
  margin: 0;
  color: #D82027;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.floor-plan-instructions {
  margin-top: 20px;
}

.floor-plan-instructions ul {
  margin: 0;
  padding-left: 20px;
}

.floor-plan-instructions li {
  margin-bottom: 8px;
  color: #6b7280;
}

.summary-content {
  padding: 10px 0;
}

.summary-item {
  margin-bottom: 15px;
}

.summary-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.summary-value {
  color: #374151;
  font-weight: 500;
}

.actions-content {
  display: flex;
  align-items: center;
  gap: 30px;
}

.confirmation-message {
  display: flex;
  align-items: flex-start;
  gap: 15px;
  flex: 1;
}

.confirmation-icon {
  font-size: 2em;
  color: #3B82F6;
  margin-top: 5px;
}

.message-text h4 {
  margin: 0 0 8px 0;
  color: #374151;
}

.message-text p {
  margin: 0;
  color: #6b7280;
  line-height: 1.5;
}

.action-buttons {
  display: flex;
  gap: 15px;
  align-items: center;
}

/* Responsive Design */
@media (max-width: 768px) {
  .actions-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .action-buttons {
    flex-direction: column;
    width: 100%;
  }
  
  .action-buttons .el-button {
    width: 100%;
  }
  
  .confirmation-message {
    text-align: center;
  }
  
  .header-actions {
    flex-direction: column;
    gap: 5px;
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

/* Animations */
.floor-plan-confirmation-step {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Loading states */
.floor-plan-section.el-loading-parent--relative {
  min-height: 400px;
}
</style>