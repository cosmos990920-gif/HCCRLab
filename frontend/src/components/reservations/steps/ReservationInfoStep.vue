<template>
  <div class="reservation-info-step">
    <!-- Selected Device Summary -->
    <div v-if="selectedDevice" class="device-summary">
      <el-card class="summary-card">
        <template #header>
          <h3>Selected Device</h3>
        </template>
        <div class="device-info">
          <el-row :gutter="20">
            <el-col :span="4">
              <div class="device-image">
                <img 
                  v-if="selectedDevice.image" 
                  :src="selectedDevice.image" 
                  :alt="selectedDevice.name"
                />
                <div v-else class="no-image">
                  <el-icon size="30"><Monitor /></el-icon>
                </div>
              </div>
            </el-col>
            <el-col :span="20">
              <h4>{{ selectedDevice.name }}</h4>
              <p>{{ selectedDevice.description }}</p>
              <div class="device-meta">
                <el-tag type="info">{{ selectedDevice.category_name }}</el-tag>
                <el-tag type="info">{{ selectedDevice.location_name }}</el-tag>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-card>
    </div>

    <!-- Reservation Form -->
    <div class="form-section">
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="140px"
        label-position="left"
        @submit.prevent="handleSubmit"
      >
        <!-- Time Selection with Enhanced Validation -->
        <div class="time-section">
          <h3>Reservation Time</h3>
          
          <el-form-item label="Date & Time" prop="dateTimeRange" required>
            <TimeValidationInput
              v-model="formData.dateTimeRange"
              :show-time-window-info="false"
              :show-suggestions="false"
              @validation-change="handleValidationChange"
            />
          </el-form-item>
        </div>

        <!-- Purpose and Details -->
        <div class="details-section">
          <h3>Reservation Details</h3>
          
          <el-form-item label="Purpose" prop="purpose" required>
            <el-input
              v-model="formData.purpose"
              type="textarea"
              :rows="3"
              placeholder="Please describe the purpose of your reservation (minimum 10 characters)"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="Additional Notes" prop="notes">
            <el-input
              v-model="formData.notes"
              type="textarea"
              :rows="2"
              placeholder="Any additional notes or special requirements (optional)"
              maxlength="300"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="Priority" prop="priority">
            <el-select v-model="formData.priority" style="width: 200px">
              <el-option label="Low" value="low" />
              <el-option label="Normal" value="normal" />
              <el-option label="High" value="high" />
              <el-option label="Urgent" value="urgent" />
            </el-select>
            <div class="priority-help">
              <el-text size="small" type="info">
                Higher priority reservations may receive faster approval
              </el-text>
            </div>
          </el-form-item>
        </div>

        <!-- Accessories List for the Selected Device -->
        <div v-if="selectedDevice?.accessories?.length" class="accessories-section">
          <h3>Available Accessories</h3>
          <el-alert
            type="info"
            :closable="false"
            show-icon
            title="Accessories associated with this device"
            description="Accessories and their locations are shown for your reference."
            class="mb-3"
          />
          <el-row :gutter="12">
            <el-col
              v-for="acc in selectedDevice.accessories"
              :key="acc.id"
              :xs="24" :sm="12" :md="8" :lg="6"
            >
              <el-card shadow="never" class="accessory-card">
                <div class="accessory-name">{{ acc.name }}</div>
                <div class="accessory-desc" v-if="acc.description">{{ acc.description }}</div>
                <div class="accessory-location">
                  <el-icon><Location /></el-icon>
                  <span>
                    {{ acc.location_name }}
                    <template v-if="acc.location_building"> - {{ acc.location_building }}</template>
                  </span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>

        <!-- Business Hours Notice -->
        <div class="business-hours-notice">
          <el-alert
            title="Business Hours"
            description="Reservations are only allowed during business hours (9 AM - 6 PM, Monday to Friday). Weekend reservations are not permitted."
            type="info"
            :closable="false"
            show-icon
          />
        </div>

        <!-- Time Conflict Detection -->
        <TimeConflictDetector
          v-if="selectedDevice && formData.dateTimeRange && formData.dateTimeRange.length === 2"
          :device-id="selectedDevice.id"
          :start-time="formData.dateTimeRange[0]"
          :end-time="formData.dateTimeRange[1]"
          :auto-check="true"
          @conflict-detected="handleConflictDetected"
          @no-conflict="handleNoConflict"
          @suggestion-applied="handleSuggestionApplied"
          @alternatives-found="handleAlternativesFound"
          class="conflict-detector"
        />

        <!-- Real-time Conflict Alert -->
        <RealTimeConflictAlert
          v-if="showRealTimeAlert && selectedDevice"
          :device-id="selectedDevice.id"
          :auto-start="false"
          :show-status-cards="false"
          @conflict-detected="handleRealTimeConflict"
          @suggestion-applied="handleSuggestionApplied"
          class="real-time-alert"
        />

        <!-- Legacy Conflict Check Results (for backward compatibility) -->
        <div v-if="conflictCheckResults" class="conflict-results">
          <el-alert
            v-if="conflictCheckResults.hasConflicts"
            title="Time Conflict Detected"
            :description="conflictCheckResults.message"
            type="error"
            :closable="false"
            show-icon
          />
          <el-alert
            v-else
            title="No Conflicts Found"
            description="The selected time slot is available for reservation."
            type="success"
            :closable="false"
            show-icon
          />
        </div>
      </el-form>
    </div>

    <!-- Action Buttons -->
    <div class="actions-section">
      <el-button @click="handlePrevious">
        <el-icon><ArrowLeft /></el-icon>
        Previous
      </el-button>
      
      <el-button 
        type="primary" 
        :disabled="!isFormValid"
        :loading="isValidating"
        @click="handleNext"
      >
        Continue to Venue Selection
        <el-icon><ArrowRight /></el-icon>
      </el-button>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Monitor, ArrowLeft, ArrowRight } from '@element-plus/icons-vue'
import { Location } from '@element-plus/icons-vue'

// Import components
import TimeValidationInput from '@/components/common/TimeValidationInput.vue'
import TimeConflictDetector from '@/components/common/TimeConflictDetector.vue'
import RealTimeConflictAlert from '@/components/common/RealTimeConflictAlert.vue'

// Import API services
import { deviceAPI } from '@/api/devices'
import timeConflictService from '@/services/timeConflictService'

export default {
  name: 'ReservationInfoStep',
  components: {
    Monitor,
    ArrowLeft,
    ArrowRight,
    Location,
    TimeValidationInput,
    TimeConflictDetector,
    RealTimeConflictAlert
  },
  props: {
    selectedDevice: {
      type: Object,
      required: true
    },
    reservationInfo: {
      type: Object,
      default: () => ({})
    }
  },
  emits: ['update:reservationInfo', 'info-filled', 'next', 'previous'],
  setup(props, { emit }) {
    // Reactive state
    const formRef = ref(null)
    const isValidating = ref(false)
    const conflictCheckResults = ref(null)
    const timeValidationResult = ref(null)
    const showRealTimeAlert = ref(false)
    const hasConflicts = ref(false)
    const conflictData = ref(null)

    // Form data
    const formData = reactive({
      dateTimeRange: props.reservationInfo.dateTimeRange || null,
      purpose: props.reservationInfo.purpose || '',
      notes: props.reservationInfo.notes || '',
      priority: props.reservationInfo.priority || 'normal'
    })

    // Form validation rules
    const formRules = {
      dateTimeRange: [
        { required: true, message: 'Please select reservation time', trigger: 'change' }
      ],
      purpose: [
        { required: true, message: 'Please provide a purpose', trigger: 'blur' },
        { min: 10, message: 'Purpose must be at least 10 characters', trigger: 'blur' }
      ]
    }

    // Computed properties
    const duration = computed(() => {
      if (!formData.dateTimeRange || formData.dateTimeRange.length !== 2) {
        return null
      }
      
      const start = new Date(formData.dateTimeRange[0])
      const end = new Date(formData.dateTimeRange[1])
      return end - start
    })

    const isWithin24Hours = computed(() => true)

    const isFormValid = computed(() => {
      return !!(
        formData.dateTimeRange &&
        formData.dateTimeRange.length === 2 &&
        formData.purpose &&
        formData.purpose.trim().length >= 10 &&
        timeValidationResult.value?.valid &&
        !conflictCheckResults.value?.hasConflicts
      )
    })

    // Methods

    const checkTimeConflicts = async (startTime, endTime) => {
      try {
        isValidating.value = true
        
        const response = await deviceAPI.checkAvailability(
          props.selectedDevice.id,
          startTime,
          endTime
        )
        
        conflictCheckResults.value = {
          hasConflicts: !response.data.is_available,
          message: response.data.message || 'Time slot availability checked',
          conflicts: response.data.conflicts || []
        }
        
      } catch (error) {
        console.error('Failed to check time conflicts:', error)
        conflictCheckResults.value = {
          hasConflicts: true,
          message: 'Unable to verify time slot availability. Please try a different time.',
          conflicts: []
        }
      } finally {
        isValidating.value = false
      }
    }

    const handleValidationChange = (validationData) => {
      timeValidationResult.value = validationData
      
      // If time is valid, check for device conflicts
      if (validationData.valid && formData.dateTimeRange && formData.dateTimeRange.length === 2) {
        checkTimeConflicts(formData.dateTimeRange[0], formData.dateTimeRange[1])
      } else {
        conflictCheckResults.value = null
      }
    }

    const updateReservationInfo = () => {
      const info = {
        ...formData,
        startTime: formData.dateTimeRange?.[0] || null,
        endTime: formData.dateTimeRange?.[1] || null,
        duration: duration.value,
        isWithin24Hours: timeValidationResult.value?.within24h || false,
        timeValidation: timeValidationResult.value
      }
      
      emit('update:reservationInfo', info)
    }

    const handleNext = async () => {
      try {
        // Validate form
        const valid = await formRef.value.validate()
        if (!valid) {
          return
        }

        // Check time validation
        if (!timeValidationResult.value?.valid) {
          ElMessage.error('Please fix time validation errors before proceeding')
          return
        }

        // Check if within 24 hours
        // within24h/window constraint removed per requirement

        // Check for conflicts
        if (conflictCheckResults.value?.hasConflicts) {
          ElMessage.error('Please resolve time conflicts before proceeding')
          return
        }

        // Emit info filled event
        emit('info-filled', {
          ...formData,
          startTime: formData.dateTimeRange[0],
          endTime: formData.dateTimeRange[1],
          timeValidation: timeValidationResult.value
        })

        // Proceed to next step
        emit('next')

      } catch (error) {
        console.error('Form validation failed:', error)
        ElMessage.error('Please check your input and try again')
      }
    }

    const handlePrevious = () => {
      updateReservationInfo()
      emit('previous')
    }

    // Time Conflict Detection Event Handlers
    const handleConflictDetected = (conflictData) => {
      hasConflicts.value = true
      conflictData.value = conflictData
      showRealTimeAlert.value = true
      
      // Update legacy conflict results for backward compatibility
      conflictCheckResults.value = {
        hasConflicts: true,
        message: timeConflictService.formatConflictMessages(conflictData).join('; '),
        conflicts: [
          ...(conflictData.device_conflicts?.conflicts || []),
          ...(conflictData.venue_conflicts?.conflicts || [])
        ]
      }
      
      ElMessage.warning('Time conflicts detected. Please review the suggestions below.')
    }

    const handleNoConflict = (data) => {
      hasConflicts.value = false
      conflictData.value = null
      showRealTimeAlert.value = false
      
      // Update legacy conflict results for backward compatibility
      conflictCheckResults.value = {
        hasConflicts: false,
        message: 'No conflicts detected - reservation can proceed',
        conflicts: []
      }
      
      ElMessage.success('No time conflicts detected')
    }

    const handleSuggestionApplied = (suggestion) => {
      // Apply the suggestion to form data
      if (suggestion.type === 'time_adjustment') {
        if (suggestion.suggested_start_time && suggestion.suggested_end_time) {
          formData.dateTimeRange = [
            new Date(suggestion.suggested_start_time),
            new Date(suggestion.suggested_end_time)
          ]
          ElMessage.success('Time adjusted based on suggestion')
        }
      } else if (suggestion.type === 'alternative_device') {
        // Emit event to parent to handle device change
        emit('device-change-suggested', {
          deviceId: suggestion.alternative_device_id,
          deviceName: suggestion.alternative_device_name,
          location: suggestion.alternative_device_location
        })
        ElMessage.info('Alternative device suggested - please confirm the change')
      } else if (suggestion.type === 'shorten_duration') {
        if (suggestion.suggested_start_time && suggestion.suggested_end_time) {
          formData.dateTimeRange = [
            new Date(suggestion.suggested_start_time),
            new Date(suggestion.suggested_end_time)
          ]
          ElMessage.success('Reservation duration adjusted')
        }
      }
      
      // Re-validate after applying suggestion
      nextTick(() => {
        if (formData.dateTimeRange && formData.dateTimeRange.length === 2) {
          checkTimeConflicts(formData.dateTimeRange[0], formData.dateTimeRange[1])
        }
      })
    }

    const handleAlternativesFound = (alternatives) => {
      ElMessage.success(`Found ${alternatives.total_alternatives_found} alternative solutions`)
      
      // You could emit this to parent component to show alternatives in a modal
      emit('alternatives-found', alternatives)
    }

    const handleRealTimeConflict = (conflicts) => {
      ElMessage.warning(`Real-time conflict detected: ${conflicts.length} new conflict(s)`)
      
      // Update conflict state
      hasConflicts.value = true
      
      // Trigger re-check of conflicts
      if (formData.dateTimeRange && formData.dateTimeRange.length === 2) {
        checkTimeConflicts(formData.dateTimeRange[0], formData.dateTimeRange[1])
      }
    }

    // Watchers
    watch(formData, updateReservationInfo, { deep: true })

    // Initialize form with existing data
    if (props.reservationInfo.startTime && props.reservationInfo.endTime) {
      formData.dateTimeRange = [
        props.reservationInfo.startTime,
        props.reservationInfo.endTime
      ]
    }

    return {
      // State
      formRef,
      formData,
      formRules,
      isValidating,
      conflictCheckResults,
      timeValidationResult,
      showRealTimeAlert,
      hasConflicts,
      conflictData,
      
      // Computed
      duration,
      isWithin24Hours,
      isFormValid,
      
      // Methods
      handleValidationChange,
      handleNext,
      handlePrevious,
      handleConflictDetected,
      handleNoConflict,
      handleSuggestionApplied,
      handleAlternativesFound,
      handleRealTimeConflict,
      checkTimeConflicts
    }
  }
}
</script>

<style scoped>
.reservation-info-step {
  padding: 20px 0;
}

.device-summary {
  margin-bottom: 30px;
}

.summary-card {
  border-left: 4px solid #D82027;
}

.device-info h4 {
  margin: 0 0 8px 0;
  color: #333;
}

.device-info p {
  margin: 0 0 12px 0;
  color: #666;
}

.device-image {
  text-align: center;
}

.device-image img {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 6px;
}

.no-image {
  width: 60px;
  height: 60px;
  background: #f0f0f0;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  margin: 0 auto;
}

.device-meta .el-tag {
  margin-right: 8px;
}

.form-section {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.time-section,
.details-section {
  margin-bottom: 30px;
}

.time-section h3,
.details-section h3 {
  margin: 0 0 20px 0;
  color: #D82027;
  font-size: 1.2em;
  border-bottom: 2px solid #D82027;
  padding-bottom: 8px;
}

.time-alert {
  margin-bottom: 20px;
}

.duration-info {
  margin-top: 10px;
}

.duration-info .el-tag {
  margin-right: 10px;
}

.priority-help {
  margin-top: 5px;
}

.business-hours-notice {
  margin-bottom: 20px;
}

.conflict-results {
  margin-top: 20px;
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

/* Responsive Design */
@media (max-width: 768px) {
  .form-section {
    padding: 20px;
  }
  
  .actions-section {
    flex-direction: column;
    gap: 15px;
  }
  
  .actions-section .el-button {
    width: 100%;
  }
  
  .device-info .el-col:first-child {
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

.el-form-item__label {
  font-weight: 500;
  color: #374151;
}

.el-date-editor {
  width: 100%;
}

/* Form validation styles */
.el-form-item.is-error .el-input__wrapper {
  box-shadow: 0 0 0 1px #f56565 inset;
}

.el-form-item.is-success .el-input__wrapper {
  box-shadow: 0 0 0 1px #48bb78 inset;
}

/* Loading states */
.is-validating {
  opacity: 0.7;
}
</style>