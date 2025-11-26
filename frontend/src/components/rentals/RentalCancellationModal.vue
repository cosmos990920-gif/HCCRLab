<template>
  <BaseModal
    :visible="visible"
    title="Cancel Rental"
    size="medium"
    @close="$emit('close')"
  >
    <div class="rental-cancellation-modal">
      <!-- Rental Info -->
      <div class="rental-info">
        <h4>Rental Information</h4>
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">Computer Type</span>
            <span class="info-value">{{ computerTypeName }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Rental Period</span>
            <span class="info-value">
              {{ formatDate(rental.start_date) }} - {{ formatDate(rental.end_date) }}
            </span>
          </div>
          <div class="info-item">
            <span class="info-label">Total Cost</span>
            <span class="info-value">£{{ rental.total_cost }}</span>
          </div>
        </div>
      </div>

      <!-- Cancellation Form -->
      <div class="cancellation-form">
        <h4>Cancellation Details</h4>
        <BaseForm @submit="handleSubmit">
          <BaseFormItem label="Reason for Cancellation" required>
            <BaseSelect
              v-model="formData.reason"
              placeholder="Select a reason"
              :options="cancellationReasons"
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

      <!-- Cancellation Policy -->
      <div class="cancellation-policy">
        <h4>Cancellation Policy</h4>
        <ul>
          <li v-if="canCancelFree">Free cancellation available</li>
          <li v-else>Cancellation fee may apply: £{{ cancellationFee }}</li>
          <li>Refund will be processed within 5-7 business days</li>
          <li>Deposit will be refunded if equipment not yet delivered</li>
        </ul>
      </div>
    </div>

    <template #footer>
      <div class="modal-actions">
        <BaseButton variant="outline" @click="$emit('close')">
          Keep Rental
        </BaseButton>
        <BaseButton 
          variant="danger" 
          @click="handleSubmit"
          :loading="isSubmitting"
          :disabled="!isFormValid"
        >
          Cancel Rental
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
import BaseTextarea from '@/components/ui/BaseTextarea.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { computerRentalAPI } from '@/api/computerRentals'

export default {
  name: 'RentalCancellationModal',
  components: {
    BaseModal,
    BaseForm,
    BaseFormItem,
    BaseSelect,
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
      reason: '',
      customReason: '',
      comments: ''
    })

    const cancellationReasons = [
      { label: 'No longer needed', value: 'not_needed' },
      { label: 'Found alternative solution', value: 'alternative' },
      { label: 'Schedule changed', value: 'schedule_change' },
      { label: 'Technical requirements changed', value: 'requirements_change' },
      { label: 'Budget constraints', value: 'budget' },
      { label: 'Other', value: 'other' }
    ]

    const computerTypeName = computed(() => {
      const types = computerRentalAPI.getComputerTypes()
      const type = types.find(t => t.key === props.rental.computer_type)
      return type ? type.name : props.rental.computer_type
    })

    const canCancelFree = computed(() => {
      const startDate = new Date(props.rental.start_date)
      const now = new Date()
      const hoursUntilStart = (startDate - now) / (1000 * 60 * 60)
      return hoursUntilStart > 24 // Free cancellation if more than 24 hours before start
    })

    const cancellationFee = computed(() => {
      if (canCancelFree.value) return 0
      return Math.min(50, props.rental.total_cost * 0.1) // 10% or £50, whichever is less
    })

    const isFormValid = computed(() => {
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

    const handleSubmit = async () => {
      if (!isFormValid.value) return

      isSubmitting.value = true
      try {
        const cancellationData = {
          reason: formData.value.reason === 'other' 
            ? formData.value.customReason 
            : formData.value.reason,
          comments: formData.value.comments,
          cancellation_fee: cancellationFee.value
        }

        emit('confirm', cancellationData)
      } finally {
        isSubmitting.value = false
      }
    }

    return {
      isSubmitting,
      formData,
      cancellationReasons,
      computerTypeName,
      canCancelFree,
      cancellationFee,
      isFormValid,
      formatDate,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.rental-cancellation-modal {
  max-width: 600px;
}

.rental-info,
.cancellation-form,
.cancellation-policy {
  margin-bottom: var(--space-6);
}

.rental-info h4,
.cancellation-form h4,
.cancellation-policy h4 {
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

.cancellation-policy ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.cancellation-policy li {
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