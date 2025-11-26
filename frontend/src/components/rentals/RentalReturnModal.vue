<template>
  <BaseModal
    :visible="visible"
    title="Confirm Return"
    size="medium"
    @close="$emit('close')"
  >
    <div class="rental-return-modal">
      <!-- Rental Info -->
      <div class="rental-info">
        <h4>Rental Information</h4>
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">Computer Type</span>
            <span class="info-value">{{ computerTypeName }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Rental ID</span>
            <span class="info-value">#{{ rental.id.slice(-8) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Expected Return</span>
            <span class="info-value">{{ formatDate(rental.end_date) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Return Status</span>
            <span :class="['return-status', returnStatusClass]">
              {{ returnStatusText }}
            </span>
          </div>
        </div>
      </div>

      <!-- Return Form -->
      <div class="return-form">
        <h4>Return Details</h4>
        <BaseForm @submit="handleSubmit">
          <BaseFormItem label="Return Method" required>
            <BaseRadioGroup
              v-model="formData.returnMethod"
              :options="returnMethodOptions"
              required
            />
          </BaseFormItem>

          <BaseFormItem 
            v-if="formData.returnMethod === 'pickup'" 
            label="Pickup Location" 
            required
          >
            <BaseSelect
              v-model="formData.pickupLocation"
              placeholder="Select pickup location"
              :options="pickupLocations"
              required
            />
          </BaseFormItem>

          <BaseFormItem 
            v-if="formData.returnMethod === 'delivery'" 
            label="Return Address" 
            required
          >
            <BaseTextarea
              v-model="formData.returnAddress"
              placeholder="Enter the address where equipment should be collected..."
              :rows="3"
              required
            />
          </BaseFormItem>

          <BaseFormItem label="Equipment Condition" required>
            <BaseSelect
              v-model="formData.condition"
              placeholder="Select equipment condition"
              :options="conditionOptions"
              required
            />
          </BaseFormItem>

          <BaseFormItem 
            v-if="formData.condition === 'damaged'" 
            label="Damage Description" 
            required
          >
            <BaseTextarea
              v-model="formData.damageDescription"
              placeholder="Please describe any damage to the equipment..."
              :rows="4"
              required
            />
          </BaseFormItem>

          <BaseFormItem label="Additional Notes">
            <BaseTextarea
              v-model="formData.notes"
              placeholder="Any additional information about the return..."
              :rows="3"
            />
          </BaseFormItem>

          <BaseFormItem label="Accessories Included">
            <BaseCheckboxGroup
              v-model="formData.accessories"
              :options="accessoryOptions"
            />
          </BaseFormItem>
        </BaseForm>
      </div>

      <!-- Return Policy -->
      <div class="return-policy">
        <h4>Return Policy</h4>
        <ul>
          <li>Equipment must be returned in original condition</li>
          <li>All accessories and cables must be included</li>
          <li>Late returns may incur additional charges</li>
          <li>Damage assessment will be conducted upon return</li>
          <li>Deposit refund processed within 3-5 business days</li>
        </ul>
      </div>
    </div>

    <template #footer>
      <div class="modal-actions">
        <BaseButton variant="outline" @click="$emit('close')">
          Cancel
        </BaseButton>
        <BaseButton 
          variant="success" 
          @click="handleSubmit"
          :loading="isSubmitting"
          :disabled="!isFormValid"
        >
          Confirm Return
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
import BaseRadioGroup from '@/components/ui/BaseRadioGroup.vue'
import BaseCheckboxGroup from '@/components/ui/BaseCheckboxGroup.vue'
import { computerRentalAPI } from '@/api/computerRentals'

export default {
  name: 'RentalReturnModal',
  components: {
    BaseModal,
    BaseForm,
    BaseFormItem,
    BaseSelect,
    BaseTextarea,
    BaseButton,
    BaseRadioGroup,
    BaseCheckboxGroup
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
      returnMethod: 'pickup',
      pickupLocation: '',
      returnAddress: '',
      condition: 'excellent',
      damageDescription: '',
      notes: '',
      accessories: []
    })

    const returnMethodOptions = [
      { label: 'Drop off at pickup location', value: 'pickup' },
      { label: 'Schedule collection', value: 'delivery' }
    ]

    const pickupLocations = [
      { label: 'Main Campus IT Services', value: 'main_campus' },
      { label: 'Engineering Building Reception', value: 'engineering' },
      { label: 'Library IT Desk', value: 'library' },
      { label: 'Student Union IT Support', value: 'student_union' }
    ]

    const conditionOptions = [
      { label: 'Excellent - No issues', value: 'excellent' },
      { label: 'Good - Minor wear', value: 'good' },
      { label: 'Fair - Some wear but functional', value: 'fair' },
      { label: 'Damaged - Requires repair', value: 'damaged' }
    ]

    const accessoryOptions = [
      { label: 'Power adapter', value: 'power_adapter' },
      { label: 'Mouse', value: 'mouse' },
      { label: 'Keyboard', value: 'keyboard' },
      { label: 'HDMI cable', value: 'hdmi_cable' },
      { label: 'USB cables', value: 'usb_cables' },
      { label: 'Carrying case', value: 'carrying_case' }
    ]

    const computerTypeName = computed(() => {
      const types = computerRentalAPI.getComputerTypes()
      const type = types.find(t => t.key === props.rental.computer_type)
      return type ? type.name : props.rental.computer_type
    })

    const returnStatusClass = computed(() => {
      const endDate = new Date(props.rental.end_date)
      const now = new Date()
      
      if (now <= endDate) return 'on-time'
      
      const daysLate = Math.ceil((now - endDate) / (1000 * 60 * 60 * 24))
      return daysLate <= 3 ? 'slightly-late' : 'overdue'
    })

    const returnStatusText = computed(() => {
      const endDate = new Date(props.rental.end_date)
      const now = new Date()
      
      if (now <= endDate) return 'On Time'
      
      const daysLate = Math.ceil((now - endDate) / (1000 * 60 * 60 * 24))
      return `${daysLate} day${daysLate > 1 ? 's' : ''} late`
    })

    const isFormValid = computed(() => {
      if (!formData.value.returnMethod) return false
      if (!formData.value.condition) return false
      
      if (formData.value.returnMethod === 'pickup' && !formData.value.pickupLocation) {
        return false
      }
      
      if (formData.value.returnMethod === 'delivery' && !formData.value.returnAddress.trim()) {
        return false
      }
      
      if (formData.value.condition === 'damaged' && !formData.value.damageDescription.trim()) {
        return false
      }
      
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
        const returnData = {
          return_method: formData.value.returnMethod,
          pickup_location: formData.value.pickupLocation,
          return_address: formData.value.returnAddress,
          condition: formData.value.condition,
          damage_description: formData.value.damageDescription,
          notes: formData.value.notes,
          accessories_included: formData.value.accessories,
          actual_return_date: new Date().toISOString()
        }

        emit('confirm', returnData)
      } finally {
        isSubmitting.value = false
      }
    }

    return {
      isSubmitting,
      formData,
      returnMethodOptions,
      pickupLocations,
      conditionOptions,
      accessoryOptions,
      computerTypeName,
      returnStatusClass,
      returnStatusText,
      isFormValid,
      formatDate,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.rental-return-modal {
  max-width: 600px;
}

.rental-info,
.return-form,
.return-policy {
  margin-bottom: var(--space-6);
}

.rental-info h4,
.return-form h4,
.return-policy h4 {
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

.return-status {
  font-weight: 600;
  padding: var(--space-1) var(--space-2);
  border-radius: 4px;
  font-size: var(--text-sm);
}

.return-status.on-time {
  background: #D1FAE5;
  color: #065F46;
}

.return-status.slightly-late {
  background: #FEF3C7;
  color: #92400E;
}

.return-status.overdue {
  background: #FEE2E2;
  color: #991B1B;
}

.return-policy ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.return-policy li {
  padding: var(--space-2);
  background: var(--cardiff-gray-50);
  border-left: 3px solid var(--color-success);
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