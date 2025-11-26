<template>
  <BaseModal
    :visible="visible"
    title="Extend Rental Period"
    size="medium"
    @close="$emit('close')"
  >
    <div class="rental-extension-modal">
      <!-- Current Rental Info -->
      <div class="current-rental-info">
        <h4>Current Rental Information</h4>
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">Computer Type</span>
            <span class="info-value">{{ computerTypeName }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Current End Date</span>
            <span class="info-value">{{ formatDate(rental.end_date) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Daily Rate</span>
            <span class="info-value">£{{ rental.daily_rate }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Current Status</span>
            <span :class="['status-badge', `status-${rental.status}`]">
              {{ getStatusText(rental.status) }}
            </span>
          </div>
        </div>
      </div>

      <!-- Extension Form -->
      <div class="extension-form">
        <h4>Extension Details</h4>
        <BaseForm @submit="handleSubmit">
          <BaseFormItem label="Extension Duration" required>
            <BaseSelect
              v-model="formData.extensionDays"
              placeholder="Select extension period"
              :options="extensionOptions"
              required
              @change="calculateCosts"
            />
          </BaseFormItem>

          <BaseFormItem 
            v-if="formData.extensionDays === 'custom'" 
            label="Custom Duration (days)" 
            required
          >
            <BaseInput
              v-model.number="formData.customDays"
              type="number"
              min="1"
              max="30"
              placeholder="Enter number of days"
              required
              @input="calculateCosts"
            />
          </BaseFormItem>

          <BaseFormItem label="New End Date">
            <BaseInput
              :value="newEndDate"
              readonly
              placeholder="Select extension duration first"
            />
          </BaseFormItem>

          <BaseFormItem label="Reason for Extension" required>
            <BaseSelect
              v-model="formData.reason"
              placeholder="Select a reason"
              :options="extensionReasons"
              required
            />
          </BaseFormItem>

          <BaseFormItem 
            v-if="formData.reason === 'other'" 
            label="Please specify" 
            required
          >
            <BaseTextarea
              v-model="formData.customReason"
              placeholder="Please provide details..."
              :rows="3"
              required
            />
          </BaseFormItem>

          <BaseFormItem label="Additional Comments">
            <BaseTextarea
              v-model="formData.comments"
              placeholder="Any additional information..."
              :rows="3"
            />
          </BaseFormItem>
        </BaseForm>
      </div>

      <!-- Cost Breakdown -->
      <div v-if="extensionCost > 0" class="cost-breakdown">
        <h4>Extension Cost Breakdown</h4>
        <div class="cost-details">
          <div class="cost-item">
            <span class="cost-label">Extension Duration</span>
            <span class="cost-value">{{ totalExtensionDays }} days</span>
          </div>
          <div class="cost-item">
            <span class="cost-label">Daily Rate</span>
            <span class="cost-value">£{{ rental.daily_rate }}</span>
          </div>
          <div class="cost-item">
            <span class="cost-label">Extension Fee</span>
            <span class="cost-value">£{{ extensionFee.toFixed(2) }}</span>
          </div>
          <div class="cost-item total">
            <span class="cost-label">Total Extension Cost</span>
            <span class="cost-value">£{{ extensionCost.toFixed(2) }}</span>
          </div>
        </div>
      </div>

      <!-- Extension Policy -->
      <div class="extension-policy">
        <h4>Extension Policy</h4>
        <ul>
          <li>Extensions must be requested before the current rental expires</li>
          <li>Maximum extension period is 30 days</li>
          <li>Extension fee of 10% applies to all extensions</li>
          <li>Payment will be processed upon approval</li>
          <li>Extension requests require approval</li>
        </ul>
      </div>
    </div>

    <template #footer>
      <div class="modal-actions">
        <BaseButton variant="outline" @click="$emit('close')">
          Cancel
        </BaseButton>
        <BaseButton 
          variant="primary" 
          @click="handleSubmit"
          :loading="isSubmitting"
          :disabled="!isFormValid"
        >
          Request Extension
        </BaseButton>
      </div>
    </template>
  </BaseModal>
</template>

<script>
import { ref, computed } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseForm from '@/components/ui/BaseForm.vue'
import BaseFormItem from '@/components/ui/BaseFormItem.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseTextarea from '@/components/ui/BaseTextarea.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { computerRentalAPI } from '@/api/computerRentals'

export default {
  name: 'RentalExtensionModal',
  components: {
    BaseModal,
    BaseForm,
    BaseFormItem,
    BaseSelect,
    BaseInput,
    BaseTextarea,
    BaseButton
  },
  props: {
    rental: {
      type: Object,
      required: true
    },
    visible: {
      type: Boolean,
      default: false
    }
  },
  emits: ['close', 'confirm'],
  setup(props, { emit }) {
    const isSubmitting = ref(false)
    
    const formData = ref({
      extensionDays: '',
      customDays: 1,
      reason: '',
      customReason: '',
      comments: ''
    })

    const extensionOptions = [
      { label: '1 day', value: '1' },
      { label: '3 days', value: '3' },
      { label: '7 days', value: '7' },
      { label: '14 days', value: '14' },
      { label: '30 days', value: '30' },
      { label: 'Custom duration', value: 'custom' }
    ]

    const extensionReasons = [
      { label: 'Project extended', value: 'project_extended' },
      { label: 'Additional work required', value: 'additional_work' },
      { label: 'Delayed completion', value: 'delayed_completion' },
      { label: 'Equipment still needed', value: 'still_needed' },
      { label: 'Other', value: 'other' }
    ]

    const computerTypeName = computed(() => {
      const types = computerRentalAPI.getComputerTypes()
      const type = types.find(t => t.key === props.rental.computer_type)
      return type ? type.name : props.rental.computer_type
    })

    const totalExtensionDays = computed(() => {
      if (formData.value.extensionDays === 'custom') {
        return formData.value.customDays || 0
      }
      return parseInt(formData.value.extensionDays) || 0
    })

    const newEndDate = computed(() => {
      if (totalExtensionDays.value === 0) return ''
      
      const currentEndDate = new Date(props.rental.end_date)
      const newDate = new Date(currentEndDate)
      newDate.setDate(newDate.getDate() + totalExtensionDays.value)
      
      return newDate.toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    })

    const extensionFee = computed(() => {
      const baseCost = props.rental.daily_rate * totalExtensionDays.value
      return baseCost * 0.1 // 10% extension fee
    })

    const extensionCost = computed(() => {
      const baseCost = props.rental.daily_rate * totalExtensionDays.value
      return baseCost + extensionFee.value
    })

    const isFormValid = computed(() => {
      if (!formData.value.extensionDays) return false
      if (formData.value.extensionDays === 'custom' && (!formData.value.customDays || formData.value.customDays < 1)) return false
      if (!formData.value.reason) return false
      if (formData.value.reason === 'other' && !formData.value.customReason.trim()) return false
      return true
    })

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const getStatusText = (status) => {
      const statusMap = {
        pending: 'Pending Approval',
        approved: 'Approved',
        active: 'Active',
        returned: 'Returned',
        overdue: 'Overdue',
        cancelled: 'Cancelled'
      }
      return statusMap[status] || status
    }

    const calculateCosts = () => {
      // Trigger reactivity for cost calculations
      // The computed properties will automatically recalculate
    }

    const handleSubmit = async () => {
      if (!isFormValid.value) return

      isSubmitting.value = true
      try {
        const extensionData = {
          extension_days: totalExtensionDays.value,
          new_end_date: new Date(props.rental.end_date).getTime() + (totalExtensionDays.value * 24 * 60 * 60 * 1000),
          reason: formData.value.reason === 'other' 
            ? formData.value.customReason 
            : formData.value.reason,
          comments: formData.value.comments,
          extension_cost: extensionCost.value,
          extension_fee: extensionFee.value
        }

        emit('confirm', extensionData)
      } finally {
        isSubmitting.value = false
      }
    }

    return {
      isSubmitting,
      formData,
      extensionOptions,
      extensionReasons,
      computerTypeName,
      totalExtensionDays,
      newEndDate,
      extensionFee,
      extensionCost,
      isFormValid,
      formatDate,
      getStatusText,
      calculateCosts,
      handleSubmit
    }
  }
}
</script><style sc
oped>
.rental-extension-modal {
  max-width: 600px;
}

.current-rental-info,
.extension-form,
.cost-breakdown,
.extension-policy {
  margin-bottom: var(--space-6);
}

.current-rental-info h4,
.extension-form h4,
.cost-breakdown h4,
.extension-policy h4 {
  color: var(--cardiff-gray-800);
  font-size: var(--text-lg);
  font-weight: 600;
  margin-bottom: var(--space-4);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.info-label {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
  font-weight: 500;
}

.info-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 600;
}

.status-badge {
  padding: var(--space-1) var(--space-3);
  border-radius: 20px;
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  align-self: flex-start;
}

.status-pending {
  background: #FEF3C7;
  color: #92400E;
}

.status-approved {
  background: #D1FAE5;
  color: #065F46;
}

.status-active {
  background: #DBEAFE;
  color: #1E40AF;
}

.status-returned {
  background: #F3F4F6;
  color: #374151;
}

.status-overdue {
  background: #FEE2E2;
  color: #991B1B;
}

.status-cancelled {
  background: #F3F4F6;
  color: #6B7280;
}

.cost-breakdown {
  background: var(--cardiff-gray-50);
  border-radius: 8px;
  padding: var(--space-4);
}

.cost-details {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.cost-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--cardiff-gray-200);
}

.cost-item:last-child {
  border-bottom: none;
}

.cost-item.total {
  border-top: 2px solid var(--cardiff-red);
  margin-top: var(--space-2);
  padding-top: var(--space-3);
  font-weight: 700;
}

.cost-label {
  color: var(--cardiff-gray-600);
  font-size: var(--text-base);
}

.cost-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 600;
}

.cost-item.total .cost-label,
.cost-item.total .cost-value {
  color: var(--cardiff-red);
  font-size: var(--text-lg);
}

.extension-policy ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.extension-policy li {
  padding: var(--space-2);
  background: var(--cardiff-gray-50);
  border-left: 3px solid var(--cardiff-red);
  margin-bottom: var(--space-2);
  font-size: var(--text-sm);
}

.modal-actions {
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .modal-actions {
    flex-direction: column-reverse;
  }
}
</style>