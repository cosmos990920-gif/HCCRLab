<template>
  <div class="time-conflict-detector">
    <!-- Conflict status indicator -->
    <div v-if="isChecking" class="conflict-status checking">
      <el-icon class="is-loading"><Loading /></el-icon>
      <span>Checking for conflicts...</span>
    </div>

    <!-- No-conflict status -->
    <div v-else-if="!hasConflicts && hasChecked" class="conflict-status no-conflict">
      <el-icon class="success-icon"><CircleCheck /></el-icon>
      <span>No conflicts detected - reservation can proceed</span>
    </div>

    <!-- Conflict warning -->
    <div v-else-if="hasConflicts" class="conflict-status has-conflict">
      <el-icon class="warning-icon"><Warning /></el-icon>
      <span>{{ conflictSummary }}</span>
    </div>

    <!-- Detailed conflict info -->
    <div v-if="hasConflicts && showDetails" class="conflict-details">
      <el-collapse v-model="activeCollapse">
        <!-- Device conflicts -->
        <el-collapse-item 
          v-if="conflictData.device_conflicts?.has_conflict" 
          title="Device Conflicts" 
          name="device"
        >
          <div class="conflict-section">
            <p class="conflict-message">{{ conflictData.device_conflicts.message }}</p>
            <div class="conflict-list">
              <div 
                v-for="conflict in conflictData.device_conflicts.conflicts" 
                :key="conflict.reservation_id"
                class="conflict-item"
              >
                <div class="conflict-header">
                  <strong>{{ conflict.user_name }}</strong>
                  <el-tag :type="getStatusTagType(conflict.status)" size="small">
                    {{ conflict.status }}
                  </el-tag>
                </div>
                <div class="conflict-time">
                  {{ formatDateTime(conflict.start_time) }} - {{ formatDateTime(conflict.end_time) }}
                </div>
                <div class="conflict-purpose">{{ conflict.purpose }}</div>
                <div class="overlap-info">
                  <el-icon><Clock /></el-icon>
                  Overlap: {{ conflict.overlap_duration_minutes }} minutes
                </div>
              </div>
            </div>
          </div>
        </el-collapse-item>

        <!-- Venue conflicts -->
        <el-collapse-item 
          v-if="conflictData.venue_conflicts?.has_conflict" 
          title="Venue Conflicts" 
          name="venue"
        >
          <div class="conflict-section">
            <p class="conflict-message">{{ conflictData.venue_conflicts.message }}</p>
            <div class="conflict-list">
              <div 
                v-for="conflict in conflictData.venue_conflicts.conflicts" 
                :key="conflict.reservation_id"
                class="conflict-item"
              >
                <div class="conflict-header">
                  <strong>{{ conflict.user_name }}</strong>
                  <span class="device-name">({{ conflict.device_name }})</span>
                  <el-tag :type="getStatusTagType(conflict.status)" size="small">
                    {{ conflict.status }}
                  </el-tag>
                </div>
                <div class="conflict-time">
                  {{ formatDateTime(conflict.start_time) }} - {{ formatDateTime(conflict.end_time) }}
                </div>
                <div class="overlap-info">
                  <el-icon><Clock /></el-icon>
                  Overlap: {{ conflict.overlap_duration_minutes }} minutes
                </div>
              </div>
            </div>
          </div>
        </el-collapse-item>

        <!-- Resolution suggestions -->
        <el-collapse-item 
          v-if="hasSuggestions" 
          title="Suggested Solutions" 
          name="suggestions"
        >
          <div class="suggestions-section">
            <div 
              v-for="(suggestion, index) in formattedSuggestions" 
              :key="index"
              class="suggestion-item"
              :class="suggestion.priority_class"
            >
              <div class="suggestion-header">
                <h4>{{ suggestion.title }}</h4>
                <el-tag :type="getPriorityTagType(suggestion.priority)" size="small">
                  {{ suggestion.priority }}
                </el-tag>
              </div>
              <p class="suggestion-description">{{ suggestion.description }}</p>
              
              <!-- Time adjustment suggestion -->
              <div v-if="suggestion.type === 'time_adjustment'" class="suggestion-action">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="applySuggestion(suggestion)"
                >
                  Use This Time Slot
                </el-button>
                <span class="suggested-time">
                  {{ suggestion.formatted_time }} ({{ suggestion.duration_minutes }} min)
                </span>
              </div>

              <!-- Alternative device suggestion -->
              <div v-else-if="suggestion.type === 'alternative_device'" class="suggestion-action">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="applySuggestion(suggestion)"
                >
                  Use Alternative Device
                </el-button>
                <span class="alternative-info">
                  {{ suggestion.alternative_device_name }} at {{ suggestion.alternative_device_location }}
                </span>
              </div>

              <!-- Alternative venue suggestion -->
              <div v-else-if="suggestion.type === 'alternative_venue'" class="suggestion-action">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="applySuggestion(suggestion)"
                >
                  Use Alternative Venue
                </el-button>
                <span class="alternative-info">
                  {{ suggestion.alternative_venue_name }} (Capacity: {{ suggestion.alternative_venue_capacity }})
                </span>
              </div>

              <!-- Shorten duration suggestion -->
              <div v-else-if="suggestion.type === 'shorten_duration'" class="suggestion-action">
                <el-button 
                  type="warning" 
                  size="small" 
                  @click="applySuggestion(suggestion)"
                >
                  Shorten Reservation
                </el-button>
                <span class="suggested-time">
                  {{ suggestion.formatted_time }} ({{ suggestion.duration_minutes }} min)
                </span>
              </div>
            </div>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>

    <!-- Real-time status info -->
    <div v-if="realTimeStatus && showRealTimeStatus" class="real-time-status">
      <h4>Current Status</h4>
      <div class="status-grid">
        <div class="status-item">
          <strong>Device:</strong>
          <el-tag :type="realTimeStatus.device_status.is_available ? 'success' : 'danger'">
            {{ realTimeStatus.device_status.status }}
          </el-tag>
          <span class="status-message">{{ realTimeStatus.device_status.message }}</span>
        </div>
        <div v-if="realTimeStatus.venue_status" class="status-item">
          <strong>Venue:</strong>
          <el-tag :type="realTimeStatus.venue_status.is_available ? 'success' : 'danger'">
            {{ realTimeStatus.venue_status.status }}
          </el-tag>
          <span class="status-message">{{ realTimeStatus.venue_status.message }}</span>
        </div>
      </div>
    </div>

    <!-- Action buttons -->
    <div v-if="hasConflicts" class="conflict-actions">
      <el-button 
        v-if="!showDetails" 
        type="info" 
        size="small" 
        @click="showDetails = true"
      >
        Show Details
      </el-button>
      <el-button 
        v-else 
        type="info" 
        size="small" 
        @click="showDetails = false"
      >
        Hide Details
      </el-button>
      <el-button 
        type="primary" 
        size="small" 
        @click="findAlternatives"
        :loading="findingAlternatives"
      >
        Find Alternatives
      </el-button>
      <el-button 
        type="default" 
        size="small" 
        @click="recheckConflicts"
        :loading="isChecking"
      >
        Recheck
      </el-button>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Loading, CircleCheck, Warning, Clock } from '@element-plus/icons-vue'
import timeConflictService from '@/services/timeConflictService'

export default {
  name: 'TimeConflictDetector',
  components: {
    Loading,
    CircleCheck,
    Warning,
    Clock
  },
  props: {
    deviceId: {
      type: String,
      required: true
    },
    venueId: {
      type: String,
      default: null
    },
    startTime: {
      type: [String, Date],
      required: true
    },
    endTime: {
      type: [String, Date],
      required: true
    },
    excludeReservationId: {
      type: String,
      default: null
    },
    autoCheck: {
      type: Boolean,
      default: true
    },
    showRealTimeStatus: {
      type: Boolean,
      default: false
    }
  },
  emits: [
    'conflict-detected',
    'no-conflict',
    'suggestion-applied',
    'alternatives-found',
    'error'
  ],
  setup(props, { emit }) {
    // Reactive state
    const isChecking = ref(false)
    const hasChecked = ref(false)
    const conflictData = ref(null)
    const realTimeStatus = ref(null)
    const showDetails = ref(false)
    const activeCollapse = ref(['device', 'venue', 'suggestions'])
    const findingAlternatives = ref(false)

    // Computed properties
    const hasConflicts = computed(() => {
      return conflictData.value?.has_conflict || false
    })

    const conflictSummary = computed(() => {
      if (!conflictData.value) return ''
      
      const deviceConflicts = conflictData.value.device_conflicts?.conflicts?.length || 0
      const venueConflicts = conflictData.value.venue_conflicts?.conflicts?.length || 0
      const total = deviceConflicts + venueConflicts
      
      if (total === 0) return 'No conflicts detected'
      
      const parts = []
      if (deviceConflicts > 0) parts.push(`${deviceConflicts} device conflict${deviceConflicts > 1 ? 's' : ''}`)
      if (venueConflicts > 0) parts.push(`${venueConflicts} venue conflict${venueConflicts > 1 ? 's' : ''}`)
      
      return `Found ${parts.join(' and ')}`
    })

    const hasSuggestions = computed(() => {
      const deviceSuggestions = conflictData.value?.device_conflicts?.suggestions || []
      const venueSuggestions = conflictData.value?.venue_conflicts?.suggestions || []
      const combinedSuggestions = conflictData.value?.combined_suggestions || []
      
      return deviceSuggestions.length > 0 || venueSuggestions.length > 0 || combinedSuggestions.length > 0
    })

    const formattedSuggestions = computed(() => {
      if (!conflictData.value) return []
      
      const allSuggestions = [
        ...(conflictData.value.device_conflicts?.suggestions || []),
        ...(conflictData.value.venue_conflicts?.suggestions || []),
        ...(conflictData.value.combined_suggestions || [])
      ]
      
      return timeConflictService.formatSuggestions(allSuggestions)
    })

    // Methods
    const checkConflicts = async () => {
      if (!props.deviceId || !props.startTime || !props.endTime) {
        return
      }

      isChecking.value = true
      hasChecked.value = false

      try {
        const result = await timeConflictService.checkComprehensiveConflicts({
          device_id: props.deviceId,
          venue_id: props.venueId,
          start_time: typeof props.startTime === 'string' ? props.startTime : props.startTime.toISOString(),
          end_time: typeof props.endTime === 'string' ? props.endTime : props.endTime.toISOString(),
          exclude_reservation_id: props.excludeReservationId
        })

        if (result.success) {
          conflictData.value = result.data
          hasChecked.value = true

          if (result.data.has_conflict) {
            emit('conflict-detected', result.data)
          } else {
            emit('no-conflict', result.data)
          }
        } else {
          ElMessage.error(result.error)
          emit('error', result.error)
        }
      } catch (error) {
        console.error('Error checking conflicts:', error)
        ElMessage.error('Failed to check conflicts')
        emit('error', error)
      } finally {
        isChecking.value = false
      }
    }

    const getRealTimeStatus = async () => {
      if (!props.deviceId) return

      try {
        const result = await timeConflictService.getRealTimeStatus(props.deviceId, props.venueId)
        if (result.success) {
          realTimeStatus.value = result.data
        }
      } catch (error) {
        console.error('Error getting real-time status:', error)
      }
    }

    const recheckConflicts = async () => {
      await checkConflicts()
      if (props.showRealTimeStatus) {
        await getRealTimeStatus()
      }
    }

    const findAlternatives = async () => {
      findingAlternatives.value = true

      try {
        const result = await timeConflictService.findAlternatives({
          device_id: props.deviceId,
          start_time: typeof props.startTime === 'string' ? props.startTime : props.startTime.toISOString(),
          end_time: typeof props.endTime === 'string' ? props.endTime : props.endTime.toISOString()
        })

        if (result.success) {
          emit('alternatives-found', result.data)
          ElMessage.success(`Found ${result.data.total_alternatives_found} alternative solutions`)
        } else {
          ElMessage.error(result.error)
        }
      } catch (error) {
        console.error('Error finding alternatives:', error)
        ElMessage.error('Failed to find alternatives')
      } finally {
        findingAlternatives.value = false
      }
    }

    const applySuggestion = (suggestion) => {
      emit('suggestion-applied', suggestion)
      ElMessage.success('Suggestion applied')
    }

    const formatDateTime = (dateTime) => {
      return new Date(dateTime).toLocaleString()
    }

    const getStatusTagType = (status) => {
      switch (status) {
        case 'approved':
          return 'success'
        case 'pending':
          return 'warning'
        case 'rejected':
        case 'cancelled':
          return 'danger'
        default:
          return 'info'
      }
    }

    const getPriorityTagType = (priority) => {
      switch (priority) {
        case 'high':
          return 'danger'
        case 'medium':
          return 'warning'
        case 'low':
          return 'info'
        default:
          return 'primary'
      }
    }

    // Watch for changes
    watch(
      [() => props.deviceId, () => props.venueId, () => props.startTime, () => props.endTime],
      () => {
        if (props.autoCheck) {
          checkConflicts()
        }
      },
      { immediate: props.autoCheck }
    )

    // Get real-time status on init
    if (props.showRealTimeStatus) {
      getRealTimeStatus()
    }

    return {
      // Reactive state
      isChecking,
      hasChecked,
      conflictData,
      realTimeStatus,
      showDetails,
      activeCollapse,
      findingAlternatives,

      // Computed
      hasConflicts,
      conflictSummary,
      hasSuggestions,
      formattedSuggestions,

      // Methods
      checkConflicts,
      recheckConflicts,
      findAlternatives,
      applySuggestion,
      formatDateTime,
      getStatusTagType,
      getPriorityTagType
    }
  }
}
</script>

<style scoped>
.time-conflict-detector {
  margin: 16px 0;
}

.conflict-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
  font-weight: 500;
}

.conflict-status.checking {
  background-color: #f0f9ff;
  border: 1px solid #0ea5e9;
  color: #0369a1;
}

.conflict-status.no-conflict {
  background-color: #f0fdf4;
  border: 1px solid #22c55e;
  color: #15803d;
}

.conflict-status.has-conflict {
  background-color: #fef2f2;
  border: 1px solid #ef4444;
  color: #dc2626;
}

.success-icon {
  color: #22c55e;
}

.warning-icon {
  color: #ef4444;
}

.conflict-details {
  margin-bottom: 16px;
}

.conflict-section {
  padding: 16px 0;
}

.conflict-message {
  margin-bottom: 16px;
  font-weight: 500;
  color: #374151;
}

.conflict-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.conflict-item {
  padding: 12px;
  background-color: #f9fafb;
  border-radius: 8px;
  border-left: 4px solid #ef4444;
}

.conflict-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.device-name {
  color: #6b7280;
  font-size: 14px;
}

.conflict-time {
  font-size: 14px;
  color: #374151;
  margin-bottom: 4px;
}

.conflict-purpose {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 8px;
}

.overlap-info {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #ef4444;
  font-weight: 500;
}

.suggestions-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-item {
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.suggestion-item.priority-high {
  border-left: 4px solid #ef4444;
  background-color: #fef2f2;
}

.suggestion-item.priority-medium {
  border-left: 4px solid #f59e0b;
  background-color: #fffbeb;
}

.suggestion-item.priority-low {
  border-left: 4px solid #6b7280;
  background-color: #f9fafb;
}

.suggestion-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.suggestion-header h4 {
  margin: 0;
  font-size: 16px;
  color: #374151;
}

.suggestion-description {
  margin-bottom: 12px;
  color: #6b7280;
  font-size: 14px;
}

.suggestion-action {
  display: flex;
  align-items: center;
  gap: 12px;
}

.suggested-time,
.alternative-info {
  font-size: 14px;
  color: #374151;
}

.real-time-status {
  margin: 16px 0;
  padding: 16px;
  background-color: #f8fafc;
  border-radius: 8px;
}

.real-time-status h4 {
  margin: 0 0 12px 0;
  color: #374151;
}

.status-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-message {
  font-size: 14px;
  color: #6b7280;
}

.conflict-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .conflict-actions {
    flex-direction: column;
  }
  
  .suggestion-action {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .status-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
}
</style>