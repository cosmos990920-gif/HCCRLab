<template>
  <div class="real-time-conflict-alert">
    <!-- Real-time status indicator -->
    <div v-if="isMonitoring" class="monitoring-indicator">
      <el-icon class="pulse-icon"><Radar /></el-icon>
      <span>Real-time monitoring active</span>
    </div>

    <!-- Conflict alert -->
    <el-alert
      v-if="hasActiveConflicts"
      :title="alertTitle"
      :description="alertDescription"
      type="warning"
      :closable="false"
      show-icon
      class="conflict-alert"
    >
      <template #default>
        <div class="alert-content">
          <div class="conflict-summary">
            <strong>{{ conflictCount }} active conflict{{ conflictCount > 1 ? 's' : '' }} detected</strong>
          </div>
          <div class="conflict-details">
            <div v-for="conflict in activeConflicts" :key="conflict.id" class="conflict-item">
              <div class="conflict-info">
                <span class="user-name">{{ conflict.user_name }}</span>
                <span class="time-range">
                  {{ formatTime(conflict.start_time) }} - {{ formatTime(conflict.end_time) }}
                </span>
                <el-tag :type="getConflictTypeTag(conflict.type)" size="small">
                  {{ conflict.type }}
                </el-tag>
              </div>
              <div class="conflict-actions">
                <el-button 
                  type="text" 
                  size="small" 
                  @click="viewConflictDetails(conflict)"
                >
                  View Details
                </el-button>
                <el-button 
                  type="text" 
                  size="small" 
                  @click="resolveConflict(conflict)"
                >
                  Resolve
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </template>
    </el-alert>

    <!-- Upcoming conflict warning -->
    <el-alert
      v-if="hasUpcomingConflicts"
      title="Upcoming Conflicts"
      type="info"
      :closable="false"
      show-icon
      class="upcoming-alert"
    >
      <template #default>
        <div class="upcoming-conflicts">
          <div v-for="conflict in upcomingConflicts" :key="conflict.id" class="upcoming-item">
            <div class="upcoming-info">
              <span class="time-until">In {{ conflict.minutes_until }} minutes:</span>
              <span class="conflict-description">{{ conflict.description }}</span>
            </div>
            <el-button 
              type="text" 
              size="small" 
              @click="prepareForConflict(conflict)"
            >
              Prepare
            </el-button>
          </div>
        </div>
      </template>
    </el-alert>

    <!-- Device/Venue status cards -->
    <div v-if="showStatusCards" class="status-cards">
      <!-- Device status -->
      <div v-if="deviceStatus" class="status-card device-status">
        <div class="status-header">
          <h4>Device Status</h4>
          <el-tag :type="deviceStatus.is_available ? 'success' : 'danger'">
            {{ deviceStatus.status }}
          </el-tag>
        </div>
        <div class="status-content">
          <p>{{ deviceStatus.message }}</p>
          <div v-if="deviceStatus.current_reservation" class="current-usage">
            <strong>Current User:</strong> {{ deviceStatus.current_reservation.user }}
            <br>
            <strong>Until:</strong> {{ formatDateTime(deviceStatus.current_reservation.end_time) }}
            <br>
            <strong>Remaining:</strong> {{ deviceStatus.current_reservation.minutes_remaining }} minutes
          </div>
          <div v-if="deviceStatus.next_reservation" class="next-usage">
            <strong>Next User:</strong> {{ deviceStatus.next_reservation.user }}
            <br>
            <strong>Starts:</strong> {{ formatDateTime(deviceStatus.next_reservation.start_time) }}
            <br>
            <strong>In:</strong> {{ deviceStatus.next_reservation.minutes_until_start }} minutes
          </div>
        </div>
      </div>

      <!-- Venue status -->
      <div v-if="venueStatus" class="status-card venue-status">
        <div class="status-header">
          <h4>Venue Status</h4>
          <el-tag :type="venueStatus.is_available ? 'success' : 'danger'">
            {{ venueStatus.status }}
          </el-tag>
        </div>
        <div class="status-content">
          <p>{{ venueStatus.message }}</p>
          <div v-if="venueStatus.current_usage !== undefined" class="capacity-info">
            <div class="capacity-bar">
              <div class="capacity-label">
                Capacity: {{ venueStatus.current_usage }}/{{ venueStatus.total_capacity }}
              </div>
              <el-progress 
                :percentage="(venueStatus.current_usage / venueStatus.total_capacity) * 100"
                :color="getCapacityColor(venueStatus.current_usage, venueStatus.total_capacity)"
                :show-text="false"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Conflict resolution suggestions */
    <div v-if="hasResolutionSuggestions" class="resolution-suggestions">
      <h4>Suggested Actions</h4>
      <div class="suggestions-list">
        <div 
          v-for="(suggestion, index) in resolutionSuggestions" 
          :key="index"
          class="suggestion-card"
          :class="suggestion.priority"
        >
          <div class="suggestion-header">
            <strong>{{ suggestion.title }}</strong>
            <el-tag :type="getPriorityTagType(suggestion.priority)" size="small">
              {{ suggestion.priority }}
            </el-tag>
          </div>
          <p class="suggestion-description">{{ suggestion.description }}</p>
          <div class="suggestion-actions">
            <el-button 
              :type="suggestion.priority === 'high' ? 'primary' : 'default'"
              size="small"
              @click="applySuggestion(suggestion)"
            >
              {{ suggestion.action_text || 'Apply' }}
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- Monitoring controls -->
    <div class="monitoring-controls">
      <el-button 
        v-if="!isMonitoring" 
        type="primary" 
        size="small" 
        @click="startMonitoring"
      >
        Start Real-time Monitoring
      </el-button>
      <el-button 
        v-else 
        type="default" 
        size="small" 
        @click="stopMonitoring"
      >
        Stop Monitoring
      </el-button>
      <el-button 
        type="default" 
        size="small" 
        @click="refreshStatus"
        :loading="isRefreshing"
      >
        Refresh
      </el-button>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Radar } from '@element-plus/icons-vue'
import timeConflictService from '@/services/timeConflictService'

export default {
  name: 'RealTimeConflictAlert',
  components: {
    Radar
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
    monitoringInterval: {
      type: Number,
      default: 30000 // 30 seconds
    },
    showStatusCards: {
      type: Boolean,
      default: true
    },
    autoStart: {
      type: Boolean,
      default: false
    }
  },
  emits: [
    'conflict-detected',
    'conflict-resolved',
    'status-updated',
    'suggestion-applied'
  ],
  setup(props, { emit }) {
    // Reactive state
    const isMonitoring = ref(false)
    const isRefreshing = ref(false)
    const monitoringTimer = ref(null)
    const realTimeStatus = ref(null)
    const activeConflicts = ref([])
    const upcomingConflicts = ref([])
    const resolutionSuggestions = ref([])
    const lastUpdateTime = ref(null)

    // Computed properties
    const hasActiveConflicts = computed(() => activeConflicts.value.length > 0)
    const hasUpcomingConflicts = computed(() => upcomingConflicts.value.length > 0)
    const hasResolutionSuggestions = computed(() => resolutionSuggestions.value.length > 0)
    const conflictCount = computed(() => activeConflicts.value.length)

    const deviceStatus = computed(() => realTimeStatus.value?.device_status)
    const venueStatus = computed(() => realTimeStatus.value?.venue_status)

    const alertTitle = computed(() => {
      if (conflictCount.value === 1) {
        return 'Time Conflict Detected'
      }
      return `${conflictCount.value} Time Conflicts Detected`
    })

    const alertDescription = computed(() => {
      if (conflictCount.value === 1) {
        return 'There is an active time conflict that requires attention.'
      }
      return `There are ${conflictCount.value} active time conflicts that require attention.`
    })

    // Methods
    const startMonitoring = () => {
      if (isMonitoring.value) return

      isMonitoring.value = true
      refreshStatus()
      
      monitoringTimer.value = setInterval(() => {
        refreshStatus()
      }, props.monitoringInterval)

      ElMessage.success('Real-time monitoring started')
    }

    const stopMonitoring = () => {
      if (!isMonitoring.value) return

      isMonitoring.value = false
      
      if (monitoringTimer.value) {
        clearInterval(monitoringTimer.value)
        monitoringTimer.value = null
      }

      ElMessage.info('Real-time monitoring stopped')
    }

    const refreshStatus = async () => {
      if (!props.deviceId) return

      isRefreshing.value = true

      try {
        const result = await timeConflictService.getRealTimeStatus(props.deviceId, props.venueId)
        
        if (result.success) {
          const oldStatus = realTimeStatus.value
          realTimeStatus.value = result.data
          lastUpdateTime.value = new Date()

          // Detect status changes
          if (oldStatus && JSON.stringify(oldStatus) !== JSON.stringify(result.data)) {
            emit('status-updated', {
              old: oldStatus,
              new: result.data,
              timestamp: lastUpdateTime.value
            })
          }

          // Update conflict info
          updateConflictInfo(result.data)
        } else {
          console.error('Failed to get real-time status:', result.error)
        }
      } catch (error) {
        console.error('Error refreshing status:', error)
      } finally {
        isRefreshing.value = false
      }
    }

    const updateConflictInfo = (statusData) => {
      // Update active conflicts
      const newActiveConflicts = []
      
      if (statusData.device_status && !statusData.device_status.is_available) {
        if (statusData.device_status.current_reservation) {
          newActiveConflicts.push({
            id: `device-${statusData.device_status.current_reservation.id}`,
            type: 'device',
            user_name: statusData.device_status.current_reservation.user,
            start_time: statusData.device_status.current_reservation.start_time,
            end_time: statusData.device_status.current_reservation.end_time,
            description: `Device in use by ${statusData.device_status.current_reservation.user}`
          })
        }
      }

      if (statusData.venue_status && !statusData.venue_status.is_available) {
        newActiveConflicts.push({
          id: `venue-${props.venueId}`,
          type: 'venue',
          user_name: 'Multiple Users',
          description: statusData.venue_status.message
        })
      }

      // Detect new conflicts
      const oldConflictIds = activeConflicts.value.map(c => c.id)
      const newConflictIds = newActiveConflicts.map(c => c.id)
      const addedConflicts = newActiveConflicts.filter(c => !oldConflictIds.includes(c.id))
      const resolvedConflicts = activeConflicts.value.filter(c => !newConflictIds.includes(c.id))

      activeConflicts.value = newActiveConflicts

      // Emit event
      if (addedConflicts.length > 0) {
        emit('conflict-detected', addedConflicts)
        addedConflicts.forEach(conflict => {
          ElMessage.warning(`New conflict detected: ${conflict.description}`)
        })
      }

      if (resolvedConflicts.length > 0) {
        emit('conflict-resolved', resolvedConflicts)
        resolvedConflicts.forEach(conflict => {
          ElMessage.success(`Conflict resolved: ${conflict.description}`)
        })
      }

      // Update upcoming conflicts
      updateUpcomingConflicts(statusData)
      
      // Update resolution suggestions
      updateResolutionSuggestions(statusData)
    }

    const updateUpcomingConflicts = (statusData) => {
      const upcoming = []

      if (statusData.device_status?.next_reservation) {
        const nextRes = statusData.device_status.next_reservation
        if (nextRes.minutes_until_start <= 30) { // within 30 minutes
          upcoming.push({
            id: `upcoming-device-${nextRes.id}`,
            minutes_until: nextRes.minutes_until_start,
            description: `Device will be used by ${nextRes.user}`,
            start_time: nextRes.start_time
          })
        }
      }

      upcomingConflicts.value = upcoming
    }

    const updateResolutionSuggestions = (statusData) => {
      const suggestions = []

      if (!statusData.overall_availability) {
        if (!statusData.device_status.is_available) {
          suggestions.push({
            title: 'Find Alternative Device',
            description: 'Look for similar devices that are currently available',
            priority: 'high',
            action_text: 'Find Alternatives',
            action: 'find_alternative_device'
          })

          if (statusData.device_status.current_reservation) {
            const remaining = statusData.device_status.current_reservation.minutes_remaining
            if (remaining <= 15) {
              suggestions.push({
                title: 'Wait for Current User',
                description: `Device will be available in ${remaining} minutes`,
                priority: 'medium',
                action_text: 'Set Reminder',
                action: 'set_reminder'
              })
            }
          }
        }

        if (statusData.venue_status && !statusData.venue_status.is_available) {
          suggestions.push({
            title: 'Find Alternative Venue',
            description: 'Look for other venues at the same location',
            priority: 'high',
            action_text: 'Find Venues',
            action: 'find_alternative_venue'
          })
        }

        suggestions.push({
          title: 'Reschedule Reservation',
          description: 'Choose a different time when resources are available',
          priority: 'low',
          action_text: 'Reschedule',
          action: 'reschedule'
        })
      }

      resolutionSuggestions.value = suggestions
    }

    const viewConflictDetails = async (conflict) => {
      // Show conflict detail dialog
      ElMessageBox.alert(
        `Conflict Type: ${conflict.type}\nUser: ${conflict.user_name}\nDescription: ${conflict.description}`,
        'Conflict Details',
        {
          confirmButtonText: 'OK'
        }
      )
    }

    const resolveConflict = async (conflict) => {
      // Show options to resolve conflict
      try {
        await ElMessageBox.confirm(
          'How would you like to resolve this conflict?',
          'Resolve Conflict',
          {
            confirmButtonText: 'Find Alternatives',
            cancelButtonText: 'Cancel',
            type: 'warning'
          }
        )

        // Find alternatives
        if (conflict.type === 'device') {
          await findAlternativeDevice()
        } else if (conflict.type === 'venue') {
          await findAlternativeVenue()
        }
      } catch {
        // User cancelled
      }
    }

    const prepareForConflict = (conflict) => {
      ElMessage.info(`Preparing for upcoming conflict: ${conflict.description}`)
      // You can add preparation logic, e.g., send notifications
    }

    const applySuggestion = async (suggestion) => {
      try {
        switch (suggestion.action) {
          case 'find_alternative_device':
            await findAlternativeDevice()
            break
          case 'find_alternative_venue':
            await findAlternativeVenue()
            break
          case 'set_reminder':
            setReminder()
            break
          case 'reschedule':
            reschedule()
            break
          default:
            ElMessage.info(`Applied suggestion: ${suggestion.title}`)
        }

        emit('suggestion-applied', suggestion)
      } catch (error) {
        console.error('Error applying suggestion:', error)
        ElMessage.error('Failed to apply suggestion')
      }
    }

    const findAlternativeDevice = async () => {
      // Implement logic to find alternative devices
      ElMessage.info('Searching for alternative devices...')
      // You can call related APIs or emit events here
    }

    const findAlternativeVenue = async () => {
      // Implement logic to find alternative venues
      ElMessage.info('Searching for alternative venues...')
      // 这里可以调用相关的API或触发事件
    }

    const setReminder = () => {
      ElMessage.success('Reminder set for when device becomes available')
    }

    const reschedule = () => {
      ElMessage.info('Opening reschedule dialog...')
      // Trigger reschedule event
    }

    const formatTime = (dateTime) => {
      return new Date(dateTime).toLocaleTimeString()
    }

    const formatDateTime = (dateTime) => {
      return new Date(dateTime).toLocaleString()
    }

    const getConflictTypeTag = (type) => {
      switch (type) {
        case 'device':
          return 'danger'
        case 'venue':
          return 'warning'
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

    const getCapacityColor = (current, total) => {
      const percentage = (current / total) * 100
      if (percentage >= 90) return '#f56c6c'
      if (percentage >= 70) return '#e6a23c'
      return '#67c23a'
    }

    // 生命周期
    onMounted(() => {
      if (props.autoStart) {
        startMonitoring()
      } else {
        refreshStatus()
      }
    })

    onUnmounted(() => {
      stopMonitoring()
    })

    return {
      // 响应式数据
      isMonitoring,
      isRefreshing,
      realTimeStatus,
      activeConflicts,
      upcomingConflicts,
      resolutionSuggestions,
      lastUpdateTime,

      // 计算属性
      hasActiveConflicts,
      hasUpcomingConflicts,
      hasResolutionSuggestions,
      conflictCount,
      deviceStatus,
      venueStatus,
      alertTitle,
      alertDescription,

      // 方法
      startMonitoring,
      stopMonitoring,
      refreshStatus,
      viewConflictDetails,
      resolveConflict,
      prepareForConflict,
      applySuggestion,
      formatTime,
      formatDateTime,
      getConflictTypeTag,
      getPriorityTagType,
      getCapacityColor
    }
  }
}
</script>

<style scoped>
.real-time-conflict-alert {
  margin: 16px 0;
}

.monitoring-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background-color: #f0f9ff;
  border: 1px solid #0ea5e9;
  border-radius: 6px;
  margin-bottom: 16px;
  font-size: 14px;
  color: #0369a1;
}

.pulse-icon {
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
}

.conflict-alert,
.upcoming-alert {
  margin-bottom: 16px;
}

.alert-content {
  margin-top: 8px;
}

.conflict-summary {
  margin-bottom: 12px;
}

.conflict-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.conflict-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  background-color: rgba(254, 226, 226, 0.5);
  border-radius: 6px;
}

.conflict-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-name {
  font-weight: 500;
}

.time-range {
  font-size: 14px;
  color: #6b7280;
}

.conflict-actions {
  display: flex;
  gap: 8px;
}

.upcoming-conflicts {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upcoming-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  background-color: rgba(219, 234, 254, 0.5);
  border-radius: 6px;
}

.upcoming-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.time-until {
  font-weight: 500;
  color: #2563eb;
}

.conflict-description {
  font-size: 14px;
  color: #6b7280;
}

.status-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
  margin: 16px 0;
}

.status-card {
  padding: 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background-color: #ffffff;
}

.status-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.status-header h4 {
  margin: 0;
  color: #374151;
}

.status-content p {
  margin: 0 0 12px 0;
  color: #6b7280;
}

.current-usage,
.next-usage {
  padding: 8px;
  background-color: #f9fafb;
  border-radius: 6px;
  font-size: 14px;
  margin-bottom: 8px;
}

.capacity-info {
  margin-top: 12px;
}

.capacity-bar {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.capacity-label {
  font-size: 14px;
  color: #374151;
}

.resolution-suggestions {
  margin: 16px 0;
}

.resolution-suggestions h4 {
  margin: 0 0 12px 0;
  color: #374151;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.suggestion-card {
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background-color: #ffffff;
}

.suggestion-card.high {
  border-left: 4px solid #ef4444;
}

.suggestion-card.medium {
  border-left: 4px solid #f59e0b;
}

.suggestion-card.low {
  border-left: 4px solid #6b7280;
}

.suggestion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.suggestion-description {
  margin: 0 0 12px 0;
  color: #6b7280;
  font-size: 14px;
}

.suggestion-actions {
  display: flex;
  gap: 8px;
}

.monitoring-controls {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 16px;
}

@media (max-width: 768px) {
  .conflict-item,
  .upcoming-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .conflict-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }

  .status-cards {
    grid-template-columns: 1fr;
  }

  .monitoring-controls {
    flex-direction: column;
  }
}
</style>