<template>
  <div class="computer-rental-form">
    
    <BaseForm
      ref="rentalForm"
      :model="rentalData"
      :rules="rentalRules"
      label-position="top"
      @submit="handleSubmit"
    >
      <!-- Device Selection Section -->
      <div class="form-section">
        <h3>Select Computer</h3>
        
        <BaseFormField
          label="Device"
          prop="device_id"
          required
        >
          <BaseSelect
            v-model="rentalData.device_id"
            placeholder="Select a computer device"
            :options="deviceOptions"
          />
        </BaseFormField>

        <!-- Additional Specifications removed per requirements -->
      </div>

      <!-- Rental Period Section -->
      <div class="form-section">
        <h3>Rental Period</h3>
        
        <BaseFormField
          label="Rental Time Range"
          prop="timeRange"
          required
        >
          <el-time-picker
            v-model="rentalData.timeRange"
            is-range
            range-separator="to"
            start-placeholder="Start Time"
            end-placeholder="End Time"
            format="HH:mm"
            value-format="HH:mm:ss"
            @change="onTimeRangeChange"
          />
        </BaseFormField>

        <div v-if="rentalDuration" class="duration-info">
          <BaseCard>
            <div class="duration-details">
              <div class="duration-item">
                <span class="label">Rental Duration:</span>
                <span class="value">{{ rentalDuration }} hours</span>
              </div>
              <div class="duration-item">
                <span class="label">Start Time:</span>
                <span class="value">{{ rentalData.timeRange?.[0] || '--:--' }}</span>
              </div>
              <div class="duration-item">
                <span class="label">End Time:</span>
                <span class="value">{{ rentalData.timeRange?.[1] || '--:--' }}</span>
              </div>
            </div>
          </BaseCard>
        </div>
      </div>

      <!-- Purpose and Requirements Section -->
      <div class="form-section">
        <h3>Purpose and Requirements</h3>
        
        <BaseFormField
          label="Purpose of Use"
          prop="purpose"
          required
        >
          <BaseTextarea
            v-model="rentalData.purpose"
            :rows="4"
            placeholder="Please describe how you plan to use the computer (e.g., research, coursework, project development)"
            maxlength="500"
            show-word-limit
          />
        </BaseFormField>

        <BaseFormField
          label="Special Requirements"
          prop="special_requirements"
        >
          <BaseTextarea
            v-model="rentalData.special_requirements"
            :rows="3"
            placeholder="Any special software, hardware, or setup requirements (optional)"
            maxlength="300"
            show-word-limit
          />
        </BaseFormField>
      </div>

      <!-- Cost Preview Section removed per requirements -->

      <!-- Form Actions -->
      <div class="form-actions">
        <BaseButton
          type="default"
          @click="$emit('cancel')"
        >
          Cancel
        </BaseButton>
        <BaseButton
          type="primary"
          native-type="submit"
          :loading="isSubmitting"
          :disabled="!isFormValid"
        >
          Submit Reservation Application
        </BaseButton>
      </div>
    </BaseForm>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { ElDatePicker, ElOption } from 'element-plus'
import BaseForm from '@/components/ui/BaseForm.vue'
import BaseFormField from '@/components/ui/BaseFormField.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import BaseTextarea from '@/components/ui/BaseTextarea.vue'
import BaseRadioGroup from '@/components/ui/BaseRadioGroup.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import CostPreview from '@/components/rentals/CostPreview.vue'
import { computerRentalAPI } from '@/api/computerRentals'
import { useToast } from '@/composables/useToast'
import { useLoadingState } from '@/composables/useLoadingState'
import apiClient from '@/services/api'

export default {
  name: 'ComputerRentalForm',
  components: {
    ElDatePicker,
    ElOption,
    BaseForm,
    BaseFormField,
    BaseSelect,
    BaseTextarea,
    BaseRadioGroup,
    BaseCard,
    BaseButton,
    BaseIcon,
    CostPreview
  },
  emits: ['submit', 'cancel'],
  setup(props, { emit }) {
    const { showToast } = useToast()
    const { isLoading: isSubmitting, withLoading } = useLoadingState()

    // Form data
    const rentalData = ref({
      device_id: '',
      timeRange: null,
      purpose: '',
      special_requirements: ''
    })

    // Device options from backend
    const deviceOptions = ref([])

    // Form validation rules
    const rentalRules = {
      device_id: [
        { required: true, message: 'Please select a computer device', trigger: 'change' }
      ],
      timeRange: [
        { required: true, message: 'Please select reservation time range', trigger: 'change' }
      ],
      purpose: [
        { required: true, message: 'Please describe the purpose of use', trigger: 'blur' },
        { min: 10, message: 'Purpose description must be at least 10 characters', trigger: 'blur' }
      ],
    }

    // Date shortcuts
    const dateShortcuts = [
      {
        text: '12 Hours',
        value: () => {
          const start = new Date()
          start.setMinutes(0, 0, 0)
          const end = new Date(start.getTime() + 12 * 60 * 60 * 1000)
          return [start, end]
        }
      },
      {
        text: '24 Hours',
        value: () => {
          const start = new Date()
          start.setMinutes(0, 0, 0)
          const end = new Date(start.getTime() + 24 * 60 * 60 * 1000)
          return [start, end]
        }
      }
    ]

    const rentalDuration = computed(() => {
      if (!rentalData.value.timeRange || !rentalData.value.timeRange[0] || !rentalData.value.timeRange[1]) {
        return 0
      }
      const [startTime, endTime] = rentalData.value.timeRange
      const parseTime = (timeStr) => {
        const [hours, minutes, seconds = 0] = timeStr.split(':').map(Number)
        return hours * 60 + minutes + (seconds / 60)
      }
      const startMinutes = parseTime(startTime)
      const endMinutes = parseTime(endTime)
      let diffMinutes = endMinutes - startMinutes
      if (diffMinutes <= 0) diffMinutes += 24 * 60
      return Math.round(diffMinutes / 60 * 100) / 100
    })

    const isFormValid = computed(() => {
      return !!(rentalData.value.device_id && rentalData.value.timeRange && rentalData.value.purpose)
    })

    const onComputerTypeChange = () => {
      rentalData.value.specifications = { ram: '', cpu: '', gpu: '' }
    }

    const onTimeRangeChange = () => {
      const range = rentalData.value.timeRange
      if (range && range[0] && range[1]) {
        const parseTime = (timeStr) => {
          const [hours, minutes, seconds = 0] = timeStr.split(':').map(Number)
          return hours * 60 + minutes + (seconds / 60)
        }
        const startMinutes = parseTime(range[0])
        const endMinutes = parseTime(range[1])
        let diffMinutes = endMinutes - startMinutes
        if (diffMinutes <= 0) diffMinutes += 24 * 60
        if (diffMinutes > 24 * 60) {
          const adjustedEndMinutes = (startMinutes + 24 * 60) % (24 * 60)
          const adjustedHours = Math.floor(adjustedEndMinutes / 60)
          const adjustedMins = Math.floor(adjustedEndMinutes % 60)
          const adjustedEndTime = `${adjustedHours.toString().padStart(2, '0')}:${adjustedMins.toString().padStart(2, '0')}:00`
          rentalData.value.timeRange = [range[0], adjustedEndTime]
          showToast({
            title: 'Time Adjusted',
            message: 'Reservation duration cannot exceed 24 hours. End time has been adjusted.',
            type: 'warning'
          })
        }
      }
    }

    const handleSubmit = async () => {
      try {
        await withLoading(async () => {
          const submissionData = {
            start_date: (() => {
              const now = new Date()
              const currentTimeMinutes = now.getHours() * 60 + now.getMinutes()
              const [hours, minutes, seconds = 0] = rentalData.value.timeRange[0].split(':')
              const selectedTimeMinutes = parseInt(hours) * 60 + parseInt(minutes)
              const date = new Date(now)
              date.setHours(parseInt(hours), parseInt(minutes), parseInt(seconds), 0)
              if (selectedTimeMinutes <= currentTimeMinutes) date.setDate(date.getDate() + 1)
              return date.toISOString()
            })(),
            end_date: (() => {
              const now = new Date()
              const currentTimeMinutes = now.getHours() * 60 + now.getMinutes()
              const [startHours, startMinutes] = rentalData.value.timeRange[0].split(':')
              const startTimeMinutes = parseInt(startHours) * 60 + parseInt(startMinutes)
              const [hours, minutes, seconds = 0] = rentalData.value.timeRange[1].split(':')
              const selectedTimeMinutes = parseInt(hours) * 60 + parseInt(minutes)
              const date = new Date(now)
              date.setHours(parseInt(hours), parseInt(minutes), parseInt(seconds), 0)
              if (selectedTimeMinutes <= startTimeMinutes) {
                date.setDate(date.getDate() + 1)
              } else if (startTimeMinutes <= currentTimeMinutes) {
                date.setDate(date.getDate() + 1)
              }
              return date.toISOString()
            })(),
            purpose: rentalData.value.purpose,
            user_notes: rentalData.value.special_requirements || '',
            specifications: { selected_device_id: rentalData.value.device_id }
          }

          const response = await computerRentalAPI.create(submissionData)
          showToast({
            title: 'Application Submitted',
            message: 'Your computer reservation has been submitted successfully. You will receive a confirmation email shortly.',
            type: 'success'
          })
          emit('submit', response.data)
        })
      } catch (error) {
        console.error('Error submitting reservation application:', error)
        showToast({
          title: 'Submission Failed',
          message: error.response?.data?.message || 'Failed to submit reservation application. Please try again.',
          type: 'error'
        })
      }
    }

    // Load devices on mount
    onMounted(async () => {
      try {
        const resp = await apiClient.get('/api/devices/', { params: { status: 'available', ordering: '-created_at', page_size: 1000 } })
        const items = (resp.data?.results || resp.data || [])
        const isComputer = (cat) => {
          const c = String(cat || '').toLowerCase()
          return /(computer|laptop|desktop|workstation|tablet|chromebook)/.test(c)
        }
        deviceOptions.value = items
          .filter(d => isComputer(d.category_name))
          .map(d => ({ value: d.id, label: d.name }))
      } catch (e) {
        deviceOptions.value = []
      }
    })

    return {
      rentalData,
      rentalRules,
      deviceOptions,
      dateShortcuts,
      rentalDuration,
      isFormValid,
      isSubmitting,
      onComputerTypeChange,
      onTimeRangeChange,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.computer-rental-form {
  max-width: 800px;
  margin: 0 auto;
  padding: var(--space-6);
}

/* header removed (using page header) */

.form-section {
  margin-bottom: var(--space-8);
  padding: var(--space-6);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: 12px;
  background: var(--cardiff-gray-50);
}

.form-section h3 {
  color: var(--cardiff-gray-800);
  font-size: var(--text-xl);
  margin-bottom: var(--space-4);
  font-weight: 600;
}

.computer-type-option {
  padding: var(--space-2) 0;
}

.type-name {
  font-weight: 600;
  color: var(--cardiff-gray-800);
}

.type-description {
  font-size: var(--text-sm);
  color: var(--cardiff-gray-600);
  margin: var(--space-1) 0;
}

.type-price {
  font-weight: 600;
  color: var(--cardiff-red);
  font-size: var(--text-sm);
}

.selected-computer-details {
  margin-top: var(--space-4);
}

.computer-details h4 {
  color: var(--cardiff-red);
  margin-bottom: var(--space-2);
}

.pricing-info {
  display: flex;
  gap: var(--space-4);
  margin-top: var(--space-3);
}

.daily-rate {
  font-weight: 600;
  color: var(--color-success);
}

.deposit {
  font-size: var(--text-sm);
  color: var(--cardiff-gray-600);
}

.additional-specs {
  margin-top: var(--space-4);
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--space-4);
}

.duration-info,
.cost-preview-section {
  margin-top: var(--space-4);
}

.duration-details,
.cost-breakdown {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.duration-item,
.cost-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.cost-item.total {
  border-top: 2px solid var(--cardiff-gray-200);
  padding-top: var(--space-3);
  margin-top: var(--space-2);
  font-weight: 600;
  font-size: var(--text-lg);
}

.cost-item .label {
  color: var(--cardiff-gray-600);
}

.cost-item .value {
  font-weight: 600;
  color: var(--cardiff-gray-800);
}

.cost-item.total .value {
  color: var(--cardiff-red);
}

.cost-note {
  display: flex;
  align-items: flex-start;
  gap: var(--space-2);
  margin-top: var(--space-4);
  padding: var(--space-3);
  background: var(--color-info);
  color: white;
  border-radius: 8px;
  font-size: var(--text-sm);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
  margin-top: var(--space-8);
  padding-top: var(--space-6);
  border-top: 1px solid var(--cardiff-gray-200);
}

/* Responsive design */
@media (max-width: 768px) {
  .computer-rental-form {
    padding: var(--space-4);
  }
  
  .form-section {
    padding: var(--space-4);
  }
  
  .additional-specs {
    grid-template-columns: 1fr;
  }
  
  .pricing-info {
    flex-direction: column;
    gap: var(--space-2);
  }
  
  .form-actions {
    flex-direction: column;
  }
}

/* Accessibility improvements */
@media (prefers-reduced-motion: reduce) {
  * {
    transition: none !important;
    animation: none !important;
  }
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .form-section {
    border-width: 2px;
  }
  
  .cost-item.total {
    border-top-width: 3px;
  }
}
</style>