<template>
  <div class="venue-selection-list">
    <div class="venue-list-header">
      <h3>Select Venue</h3>
      <p>Choose from available lab venues</p>
    </div>

    <div v-loading="loading" class="venue-options">
      <!-- Fixed venue options -->
      <div
        v-for="venue in venues"
        :key="venue.id"
        class="venue-option"
        :class="{ 
          'selected': selectedVenueId === venue.id,
          'unavailable': !venue.isAvailable
        }"
        @click="handleVenueSelect(venue)"
      >
        <div class="venue-option-content">
          <div class="venue-info">
            <h4>{{ venue.name }}</h4>
            <p v-if="venue.description">{{ venue.description }}</p>
          </div>
          
          <div class="venue-status">
            <el-tag 
              :type="getStatusTagType(venue)"
              size="small"
            >
              {{ getStatusText(venue) }}
            </el-tag>
          </div>
        </div>

        <div class="venue-details">
          <div class="detail-row">
            <span class="detail-label">Capacity:</span>
            <span class="detail-value">{{ venue.capacity }} people</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Current Usage:</span>
            <span class="detail-value">{{ venue.currentUsage }}/{{ venue.capacity }}</span>
          </div>
        </div>

        <!-- Selection indicator -->
        <div v-if="selectedVenueId === venue.id" class="selection-indicator">
          <el-icon><Check /></el-icon>
        </div>
      </div>
    </div>

    <!-- No venues message -->
    <div v-if="venues.length === 0 && !loading" class="no-venues">
      <el-empty description="No venues available">
        <el-button type="primary" @click="refreshVenues">
          Refresh
        </el-button>
      </el-empty>
    </div>

    <!-- Selected venue summary -->
    <div v-if="selectedVenue" class="selected-venue-summary">
      <el-card class="summary-card">
        <template #header>
          <div class="summary-header">
            <h4>Selected Venue</h4>
            <el-button type="text" size="small" @click="clearSelection">
              Clear
            </el-button>
          </div>
        </template>
        
        <div class="summary-content">
          <h5>{{ selectedVenue.name }}</h5>
          <p>{{ selectedVenue.description }}</p>
          <div class="summary-stats">
            <span class="stat">Capacity: {{ selectedVenue.capacity }}</span>
            <span class="stat">Status: {{ getStatusText(selectedVenue) }}</span>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Check } from '@element-plus/icons-vue'
import { venueAPI } from '@/api/venues'

export default {
  name: 'VenueSelectionList',
  components: {
    Check
  },
  props: {
    selectedVenueId: {
      type: [String, Number],
      default: null
    },
    reservationTime: {
      type: Object,
      default: null
    },
    locationId: {
      type: [String, Number],
      default: null
    }
  },
  emits: ['venue-selected', 'selection-cleared'],
  setup(props, { emit }) {
    // Reactive state
    const loading = ref(false)
    const venues = ref([
      {
        id: 1,
        name: 'Venue 1',
        description: 'Main laboratory space with advanced equipment',
        capacity: 20,
        currentUsage: 0,
        isAvailable: true
      },
      {
        id: 2,
        name: 'Venue 2', 
        description: 'Secondary lab space for smaller groups',
        capacity: 12,
        currentUsage: 0,
        isAvailable: true
      },
      {
        id: 3,
        name: 'Venue 3',
        description: 'Specialized workspace for research projects',
        capacity: 8,
        currentUsage: 0,
        isAvailable: true
      }
    ])

    // Computed properties
    const selectedVenue = computed(() => {
      return venues.value.find(venue => venue.id === props.selectedVenueId) || null
    })

    // Methods
    const handleVenueSelect = (venue) => {
      if (!venue.isAvailable) {
        ElMessage.warning(`${venue.name} is currently unavailable`)
        return
      }

      emit('venue-selected', venue)
      ElMessage.success(`Selected ${venue.name}`)
    }

    const clearSelection = () => {
      emit('selection-cleared')
    }

    const getStatusTagType = (venue) => {
      if (!venue.isAvailable) return 'danger'
      
      const usagePercentage = (venue.currentUsage / venue.capacity) * 100
      if (usagePercentage >= 90) return 'danger'
      if (usagePercentage >= 70) return 'warning'
      return 'success'
    }

    const getStatusText = (venue) => {
      if (!venue.isAvailable) return 'Unavailable'
      
      const usagePercentage = (venue.currentUsage / venue.capacity) * 100
      if (usagePercentage >= 90) return 'Nearly Full'
      if (usagePercentage >= 70) return 'Limited Space'
      return 'Available'
    }

    const checkVenueAvailability = async () => {
      if (!props.reservationTime?.startTime || !props.reservationTime?.endTime) {
        return
      }

      try {
        loading.value = true
        
        const response = await venueAPI.checkAvailability({
          start_time: props.reservationTime.startTime,
          end_time: props.reservationTime.endTime,
          location_id: props.locationId
        })

        // Update venue availability based on API response
        if (response.data?.venue_availability) {
          venues.value.forEach(venue => {
            const apiVenue = response.data.venue_availability.find(v => v.id === venue.id)
            if (apiVenue) {
              venue.isAvailable = apiVenue.is_available
              venue.currentUsage = apiVenue.current_usage || 0
            }
          })
        }
      } catch (error) {
        console.error('Failed to check venue availability:', error)
        ElMessage.error('Failed to check venue availability')
      } finally {
        loading.value = false
      }
    }

    const refreshVenues = () => {
      checkVenueAvailability()
    }

    // Lifecycle
    onMounted(() => {
      if (props.reservationTime) {
        checkVenueAvailability()
      }
    })

    return {
      // State
      loading,
      venues,
      
      // Computed
      selectedVenue,
      
      // Methods
      handleVenueSelect,
      clearSelection,
      getStatusTagType,
      getStatusText,
      refreshVenues
    }
  }
}
</script>

<style scoped>
.venue-selection-list {
  padding: 20px 0;
}

.venue-list-header {
  margin-bottom: 24px;
  text-align: center;
}

.venue-list-header h3 {
  margin: 0 0 8px 0;
  color: var(--cardiff-gray-800, #1F2937);
  font-size: var(--text-2xl, 1.5rem);
  font-weight: 600;
}

.venue-list-header p {
  margin: 0;
  color: var(--cardiff-gray-600, #4B5563);
  font-size: var(--text-base, 1rem);
}

.venue-options {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.venue-option {
  border: 2px solid var(--cardiff-gray-200, #E5E7EB);
  border-radius: 12px;
  padding: 20px;
  background: white;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.venue-option:hover {
  border-color: var(--cardiff-red, #D82027);
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.1);
  transform: translateY(-2px);
}

.venue-option.selected {
  border-color: var(--color-success, #10B981);
  background: #f0fdf4;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.15);
}

.venue-option.unavailable {
  opacity: 0.6;
  cursor: not-allowed;
  background: var(--cardiff-gray-50, #F9FAFB);
}

.venue-option.unavailable:hover {
  transform: none;
  box-shadow: none;
  border-color: var(--cardiff-gray-200, #E5E7EB);
}

.venue-option-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.venue-info h4 {
  margin: 0 0 4px 0;
  color: var(--cardiff-gray-800, #1F2937);
  font-size: var(--text-lg, 1.125rem);
  font-weight: 600;
}

.venue-info p {
  margin: 0;
  color: var(--cardiff-gray-600, #4B5563);
  font-size: var(--text-sm, 0.875rem);
  line-height: 1.4;
}

.venue-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.detail-label {
  font-size: var(--text-sm, 0.875rem);
  color: var(--cardiff-gray-500, #6B7280);
  font-weight: 500;
}

.detail-value {
  font-size: var(--text-sm, 0.875rem);
  color: var(--cardiff-gray-700, #374151);
  font-weight: 600;
}

.selection-indicator {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 32px;
  height: 32px;
  background: var(--color-success, #10B981);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 16px;
}

.no-venues {
  text-align: center;
  padding: 60px 20px;
}

.selected-venue-summary {
  margin-top: 24px;
}

.summary-card {
  border-left: 4px solid var(--color-success, #10B981);
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-header h4 {
  margin: 0;
  color: var(--color-success, #10B981);
  font-size: var(--text-lg, 1.125rem);
  font-weight: 600;
}

.summary-content h5 {
  margin: 0 0 8px 0;
  color: var(--cardiff-gray-800, #1F2937);
  font-size: var(--text-base, 1rem);
  font-weight: 600;
}

.summary-content p {
  margin: 0 0 16px 0;
  color: var(--cardiff-gray-600, #4B5563);
  font-size: var(--text-sm, 0.875rem);
}

.summary-stats {
  display: flex;
  gap: 24px;
}

.stat {
  font-size: var(--text-sm, 0.875rem);
  color: var(--cardiff-gray-700, #374151);
  font-weight: 500;
}

/* Responsive Design */
@media (max-width: 768px) {
  .venue-option-content {
    flex-direction: column;
    gap: 12px;
  }
  
  .detail-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .summary-stats {
    flex-direction: column;
    gap: 8px;
  }
  
  .selection-indicator {
    top: 12px;
    right: 12px;
    width: 28px;
    height: 28px;
    font-size: 14px;
  }
}

/* Cardiff University Theme */
.el-button--primary {
  --el-button-bg-color: var(--cardiff-red, #D82027);
  --el-button-border-color: var(--cardiff-red, #D82027);
}

.el-button--primary:hover {
  --el-button-bg-color: var(--cardiff-red-dark, #C53030);
  --el-button-border-color: var(--cardiff-red-dark, #C53030);
}

/* Loading states */
.venue-options.el-loading-parent--relative {
  min-height: 200px;
}

/* Animations */
.venue-option {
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