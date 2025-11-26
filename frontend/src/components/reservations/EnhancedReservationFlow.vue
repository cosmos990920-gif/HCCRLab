<template>
  <div class="enhanced-reservation-flow">
    <!-- Progress Indicator -->
    <div class="progress-container">
      <el-steps :active="currentStep" align-center finish-status="success">
        <el-step 
          v-for="(step, index) in steps" 
          :key="index"
          :title="step.title"
          :description="step.description"
          :icon="step.icon"
        />
      </el-steps>
    </div>

    <!-- Main Content Area -->
    <div class="flow-content">
      <el-card class="step-card" shadow="hover">
        <!-- Step Header -->
        <template #header>
          <div class="step-header">
            <h2>{{ currentStepData.title }}</h2>
            <p class="step-description">{{ currentStepData.description }}</p>
          </div>
        </template>

        <!-- Dynamic Step Content -->
        <div class="step-content">
          <!-- Device Selection Step -->
          <DeviceSelectionStep
            v-if="currentStep === 0"
            v-model:selectedDevice="reservationData.device"
            @next="handleNext"
            @device-selected="onDeviceSelected"
          />

          <!-- Reservation Info Step -->
          <ReservationInfoStep
            v-else-if="currentStep === 1"
            v-model:reservationInfo="reservationData"
            :selected-device="reservationData.device"
            @next="handleNext"
            @previous="handlePrevious"
            @info-filled="onInfoFilled"
          />

          <!-- Venue Selection Step -->
          <VenueSelectionStep
            v-else-if="currentStep === 2"
            v-model:selectedVenue="reservationData.venue"
            :reservation-time="reservationTime"
            :location="reservationData.device?.location"
            @next="handleNext"
            @previous="handlePrevious"
            @venue-selected="onVenueSelected"
          />

          <!-- Final Confirmation Step -->
          <FinalConfirmationStep
            v-else-if="currentStep === 4"
            :reservation-data="reservationData"
            :is-submitting="isSubmitting"
            @submit="handleSubmit"
            @previous="handlePrevious"
          />
        </div>
      </el-card>
    </div>

    <!-- Navigation Controls -->
    <div class="navigation-controls">
      <el-button 
        v-if="currentStep > 0" 
        @click="handlePrevious"
        :disabled="isSubmitting"
      >
        <el-icon><ArrowLeft /></el-icon>
        Previous
      </el-button>
      
      <div class="spacer"></div>
      
      <el-button 
        v-if="currentStep < steps.length - 1"
        type="primary"
        @click="handleNext"
        :disabled="!canProceedToNext"
      >
        Next
        <el-icon><ArrowRight /></el-icon>
      </el-button>
    </div>

    <!-- Debug Panel (Development Only) -->
    <div v-if="isDevelopment" class="debug-panel">
      <el-collapse>
        <el-collapse-item title="Debug Information" name="debug">
          <pre>{{ JSON.stringify(reservationData, null, 2) }}</pre>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, ArrowRight, Calendar, Location, Monitor, Check } from '@element-plus/icons-vue'

// Import step components
import DeviceSelectionStep from './steps/DeviceSelectionStep.vue'
import ReservationInfoStep from './steps/ReservationInfoStep.vue'
import VenueSelectionStep from './steps/VenueSelectionStep.vue'
import FloorPlanConfirmationStep from './steps/FloorPlanConfirmationStep.vue'
import FinalConfirmationStep from './steps/FinalConfirmationStep.vue'

// Import API services
import { enhancedReservationAPI } from '@/api/enhancedReservations'
import { venueAPI } from '@/api/venues'

export default {
  name: 'EnhancedReservationFlow',
  components: {
    DeviceSelectionStep,
    ReservationInfoStep,
    VenueSelectionStep,
    FloorPlanConfirmationStep,
    FinalConfirmationStep,
    ArrowLeft,
    ArrowRight
  },
  props: {
    initialDevice: {
      type: Object,
      default: null
    },
    autoStart: {
      type: Boolean,
      default: false
    }
  },
  emits: ['reservation-created', 'flow-cancelled', 'step-changed'],
  setup(props, { emit }) {
    // Reactive state
    const currentStep = ref(0)
    const isSubmitting = ref(false)
    const didRetryPastStart = ref(false)
    const isDevelopment = process.env.NODE_ENV === 'development'

    // Reservation data
    const reservationData = reactive({
      device: props.initialDevice || null,
      startTime: null,
      endTime: null,
      purpose: '',
      notes: '',
      priority: 'normal',
      venue: null,
      workflowStatus: 'device_selected'
    })

    // Step definitions
    const steps = [
      {
        title: 'Select Device',
        description: 'Choose the equipment you want to reserve',
        icon: Monitor,
        key: 'device_selection'
      },
      {
        title: 'Reservation Details',
        description: 'Fill in your reservation information',
        icon: Calendar,
        key: 'reservation_info'
      },
      // Steps 3 is conditional when a device requires venue (merged floor plan confirmation)
      {
        title: 'Choose Venue',
        description: 'Select your preferred venue location',
        icon: Location,
        key: 'venue_selection'
      },
      {
        title: 'Confirm & Submit',
        description: 'Review and submit your reservation',
        icon: Check,
        key: 'final_confirmation'
      }
    ]

    // Computed properties
    const currentStepData = computed(() => steps[currentStep.value])
    
    const reservationTime = computed(() => ({
      startTime: reservationData.startTime,
      endTime: reservationData.endTime
    }))

    const deviceRequiresVenue = computed(() => !!reservationData.device?.requires_venue)

    const canProceedToNext = computed(() => {
      switch (currentStep.value) {
        case 0: // Device Selection
          return !!reservationData.device
        case 1: // Reservation Info
          // Basic client-side checks: time presence, order, and purpose length
          if (!(reservationData.startTime && reservationData.endTime)) return false
          try {
            const st = new Date(reservationData.startTime)
            const et = new Date(reservationData.endTime)
            if (!(st instanceof Date && !isNaN(st)) || !(et instanceof Date && !isNaN(et))) return false
            if (et <= st) return false
          } catch (_) { return false }
          const purpose = (reservationData.purpose || '').trim()
          if (!purpose || purpose.length < 10) return false
          return true
        case 2: // Venue Selection (only if required)
          return deviceRequiresVenue.value ? !!reservationData.venue : true
        case 3:
          return true
        default:
          return false
      }
    })

    // Step navigation methods
    const skipIfNotRequired = (stepIndex) => {
      // If device does not require venue, skip venue-related steps
      if (!deviceRequiresVenue.value && (stepIndex === 2 || stepIndex === 3)) {
        return stepIndex + 1
      }
      return stepIndex
    }

    const handleNext = () => {
      // Inline guard messages to guide users before proceeding
      if (currentStep.value === 1) {
        if (!reservationData.startTime || !reservationData.endTime) {
          ElMessage.warning('Please select reservation time')
          return
        }
        try {
          const st = new Date(reservationData.startTime)
          const et = new Date(reservationData.endTime)
          if (et <= st) {
            ElMessage.warning('End time must be after start time')
            return
          }
        } catch (_) {
          ElMessage.warning('Invalid reservation time')
          return
        }
        const purpose = (reservationData.purpose || '').trim()
        if (!purpose || purpose.length < 10) {
          ElMessage.warning('Purpose must be at least 10 characters')
          return
        }
        if (reservationData.notes && reservationData.notes.length > 300) {
          ElMessage.warning('Notes must be no more than 300 characters')
          return
        }
      }
      if (canProceedToNext.value && currentStep.value < steps.length - 1) {
        currentStep.value = skipIfNotRequired(currentStep.value + 1)
        emit('step-changed', {
          step: currentStep.value,
          stepData: currentStepData.value,
          reservationData: { ...reservationData }
        })
      }
    }

    const handlePrevious = () => {
      if (currentStep.value > 0) {
        currentStep.value--
        emit('step-changed', {
          step: currentStep.value,
          stepData: currentStepData.value,
          reservationData: { ...reservationData }
        })
      }
    }

    const goToStep = (stepIndex) => {
      if (stepIndex >= 0 && stepIndex < steps.length) {
        currentStep.value = stepIndex
        emit('step-changed', {
          step: currentStep.value,
          stepData: currentStepData.value,
          reservationData: { ...reservationData }
        })
      }
    }

    // Step event handlers
    const onDeviceSelected = (device) => {
      reservationData.device = device
      reservationData.workflowStatus = 'device_selected'
      
      ElMessage.success(`Selected device: ${device.name}`)
      
      // Auto-advance if device is pre-selected
      if (props.autoStart) {
        setTimeout(() => handleNext(), 500)
      }
    }

    const onInfoFilled = (info) => {
      Object.assign(reservationData, info)
      reservationData.workflowStatus = 'info_filled'
      
      ElMessage.success('Reservation information saved')
    }

    const onVenueSelected = (venue) => {
      reservationData.venue = venue
      reservationData.workflowStatus = 'venue_selected'
      
      ElMessage.success(`Selected venue: ${venue.name}`)
      // Simplify flow: directly submit after selecting venue
      // Skips additional confirmation step per requirement
      handleSubmit({ skipConfirm: true })
    }

    const onVenueReselected = (venue) => {
      reservationData.venue = venue
      reservationData.workflowStatus = 'venue_selected'
      
      ElMessage.info(`Venue changed to: ${venue.name}`)
      
      // Go back to venue selection step
      currentStep.value = 2
    }

    const onFloorPlanConfirmed = (confirmationData) => {
      reservationData.workflowStatus = 'location_confirmed'
      
      ElMessage.success('Venue location confirmed!')
    }

    // Form submission
    const handleSubmit = async (options = {}) => {
      const { skipConfirm = false } = options
      try {
        isSubmitting.value = true

        // Auto-bump to next day if start time is in the past (keep duration)
        try {
          const now = new Date()
          let st = new Date(reservationData.startTime)
          let et = new Date(reservationData.endTime)
          if (st instanceof Date && !isNaN(st) && et instanceof Date && !isNaN(et) && st <= now) {
            const durationMs = Math.max(30 * 60 * 1000, et.getTime() - st.getTime())
            st.setDate(st.getDate() + 1)
            const newEnd = new Date(st.getTime() + durationMs)
            reservationData.startTime = st.toISOString()
            reservationData.endTime = newEnd.toISOString()
          }
        } catch (_) { /* noop safe guard */ }

        // Validate all required fields
        if (!validateReservationData()) {
          return
        }

        // Optional confirmation dialog (skipped when selecting venue directly)
        if (!skipConfirm) {
          await ElMessageBox.confirm(
            'Are you sure you want to submit this reservation?',
            'Confirm Reservation',
            {
              confirmButtonText: 'Submit',
              cancelButtonText: 'Cancel',
              type: 'info'
            }
          )
        }

        // Final conflict check before submission
        try {
          const conflictCheck = await enhancedReservationAPI.checkConflicts({
            device_id: reservationData.device.id,
            venue_id: reservationData.venue?.id,
            start_time: reservationData.startTime,
            end_time: reservationData.endTime
          })
          
          if (conflictCheck.data.has_conflicts) {
            const conflictMessages = []
            if (conflictCheck.data.device_conflicts?.conflicts?.length > 0) {
              conflictMessages.push('Device time conflict detected')
            }
            if (conflictCheck.data.venue_conflicts?.conflicts?.length > 0) {
              conflictMessages.push('Venue time conflict detected')
            }
            
            ElMessage.error({
              message: conflictMessages.join('. ') + '. Please select a different time slot.',
              duration: 5000
            })
            isSubmitting.value = false
            return
          }
        } catch (conflictError) {
          console.error('Conflict check failed:', conflictError)
          // If conflict check fails, show warning but allow submission
          // (to avoid blocking users if the conflict check service is down)
        }

        // Submit the reservation
        const response = await enhancedReservationAPI.create({
          device: reservationData.device.id,
          start_time: reservationData.startTime,
          end_time: reservationData.endTime,
          purpose: reservationData.purpose,
          notes: reservationData.notes,
          priority: reservationData.priority,
          venue: reservationData.venue?.id
        })

        ElMessage.success('Reservation submitted successfully!')
        
        emit('reservation-created', {
          reservation: response.data,
          reservationData: { ...reservationData }
        })

        // Reset form or redirect
        resetFlow()

      } catch (error) {
        console.error('Failed to submit reservation:', error)

        // If server says start_time is in the past, auto-bump by 1 day once and retry
        try {
          const fieldErr = error.response?.data?.field_errors?.start_time?.[0] || ''
          const msg = String(fieldErr).toLowerCase()
          if (!didRetryPastStart.value && msg.includes('past')) {
            didRetryPastStart.value = true
            const st = new Date(reservationData.startTime)
            const et = new Date(reservationData.endTime)
            if (st instanceof Date && !isNaN(st) && et instanceof Date && !isNaN(et)) {
              const durationMs = Math.max(30 * 60 * 1000, et.getTime() - st.getTime())
              st.setDate(st.getDate() + 1)
              const newEnd = new Date(st.getTime() + durationMs)
              reservationData.startTime = st.toISOString()
              reservationData.endTime = newEnd.toISOString()
              ElMessage.info('Start time adjusted to the next day. Resubmitting...')
              await handleSubmit({ skipConfirm: true })
              return
            }
          }
        } catch (_) { /* noop */ }

        const errorMessage = error.response?.data?.message || 
                           error.response?.data?.detail ||
                           'Failed to submit reservation. Please try again.'

        ElMessage.error(errorMessage)
      } finally {
        isSubmitting.value = false
      }
    }

    // Validation
    const validateReservationData = () => {
      const errors = []

      if (!reservationData.device) {
        errors.push('Please select a device')
      }

      if (!reservationData.startTime || !reservationData.endTime) {
        errors.push('Please select reservation time')
      }

      const purpose = (reservationData.purpose || '').trim()
      if (!purpose) {
        errors.push('Please provide a purpose for the reservation')
      } else if (purpose.length < 10) {
        errors.push('Purpose must be at least 10 characters')
      }

      // Additional client-side checks
      try {
        const st = new Date(reservationData.startTime)
        const et = new Date(reservationData.endTime)
        if (et <= st) {
          errors.push('End time must be after start time')
        }
        // Not exceed 7 days
        const maxMs = 7 * 24 * 60 * 60 * 1000
        if (et - st > maxMs) {
          errors.push('Reservation duration cannot exceed 7 days')
        }
      } catch (_) {
        errors.push('Invalid reservation time')
      }

      if (reservationData.notes && reservationData.notes.length > 300) {
        errors.push('Notes must be no more than 300 characters')
      }

      if (deviceRequiresVenue.value && !reservationData.venue) {
        errors.push('Please select a venue')
      }

      if (errors.length > 0) {
        ElMessage.error(errors.join(', '))
        return false
      }

      return true
    }

    // Utility methods
    const resetFlow = () => {
      currentStep.value = 0
      Object.assign(reservationData, {
        device: null,
        startTime: null,
        endTime: null,
        purpose: '',
        notes: '',
        priority: 'normal',
        venue: null,
        workflowStatus: 'device_selected'
      })
    }

    const saveProgress = () => {
      // Save to localStorage for recovery
      const progressData = {
        currentStep: currentStep.value,
        reservationData: { ...reservationData },
        timestamp: Date.now()
      }
      
      localStorage.setItem('enhanced_reservation_progress', JSON.stringify(progressData))
    }

    const loadProgress = () => {
      try {
        const saved = localStorage.getItem('enhanced_reservation_progress')
        if (saved) {
          const progressData = JSON.parse(saved)
          
          // Check if saved data is recent (within 1 hour)
          const isRecent = Date.now() - progressData.timestamp < 3600000
          
          if (isRecent) {
            currentStep.value = progressData.currentStep
            Object.assign(reservationData, progressData.reservationData)
            
            ElMessage.info('Restored previous reservation progress')
          }
        }
      } catch (error) {
        console.warn('Failed to load saved progress:', error)
      }
    }

    // Watchers
    watch(reservationData, saveProgress, { deep: true })
    watch(currentStep, saveProgress)

    // Lifecycle
    onMounted(() => {
      // Load saved progress if available
      if (!props.initialDevice) {
        loadProgress()
      }

      // Set initial device if provided
      if (props.initialDevice) {
        reservationData.device = props.initialDevice
        onDeviceSelected(props.initialDevice)
      }
    })

    return {
      // State
      currentStep,
      isSubmitting,
      isDevelopment,
      reservationData,
      steps,
      
      // Computed
      currentStepData,
      reservationTime,
      canProceedToNext,
      
      // Methods
      handleNext,
      handlePrevious,
      goToStep,
      handleSubmit,
      onDeviceSelected,
      onInfoFilled,
      onVenueSelected,
      onVenueReselected,
      onFloorPlanConfirmed,
      resetFlow
    }
  }
}
</script>

<style scoped>
.enhanced-reservation-flow {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.progress-container {
  margin-bottom: 30px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.flow-content {
  margin-bottom: 20px;
}

.step-card {
  min-height: 500px;
}

.step-header {
  text-align: center;
}

.step-header h2 {
  margin: 0 0 8px 0;
  color: #D82027;
  font-size: 1.5em;
}

.step-description {
  margin: 0;
  color: #6b7280;
  font-size: 1em;
}

.step-content {
  padding: 20px 0;
  min-height: 400px;
}

.navigation-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.spacer {
  flex: 1;
}

.debug-panel {
  margin-top: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.debug-panel pre {
  font-size: 12px;
  max-height: 300px;
  overflow-y: auto;
}

/* Responsive Design */
@media (max-width: 768px) {
  .enhanced-reservation-flow {
    padding: 10px;
  }
  
  .progress-container {
    padding: 15px;
  }
  
  .step-card {
    min-height: 400px;
  }
  
  .navigation-controls {
    padding: 15px;
  }
  
  .step-header h2 {
    font-size: 1.3em;
  }
}

/* Cardiff University Theme */
.el-steps {
  --el-color-primary: #D82027;
}

.el-button--primary {
  --el-button-bg-color: #D82027;
  --el-button-border-color: #D82027;
}

.el-button--primary:hover {
  --el-button-bg-color: #C53030;
  --el-button-border-color: #C53030;
}

/* Step transitions */
.step-content {
  transition: all 0.3s ease-in-out;
}

/* Loading states */
.is-submitting {
  opacity: 0.7;
  pointer-events: none;
}
</style>