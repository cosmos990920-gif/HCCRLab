<template>
  <div class="cost-preview">
    <div class="cost-header">
      <h3>Cost Breakdown</h3>
      <BaseButton
        v-if="showDetails"
        variant="ghost"
        size="sm"
        @click="toggleDetails"
      >
        <BaseIcon :name="detailsExpanded ? 'chevron-down' : 'chevron-right'" :size="16" />
        {{ detailsExpanded ? 'Hide Details' : 'Show Details' }}
      </BaseButton>
    </div>

    <BaseCard class="cost-breakdown-card">
      <!-- Basic Cost Information -->
      <div class="cost-section">
        <div class="cost-item">
          <span class="label">Computer Type:</span>
          <span class="value">{{ computerType?.name || 'Not selected' }}</span>
        </div>
        <div class="cost-item">
          <span class="label">Daily Rate:</span>
          <span class="value">£{{ costData?.dailyRate || '0.00' }}</span>
        </div>
        <div class="cost-item">
          <span class="label">Rental Period:</span>
          <span class="value">{{ costData?.rentalDays || 0 }} days</span>
        </div>
        <div class="cost-item">
          <span class="label">Base Subtotal:</span>
          <span class="value">£{{ costData?.baseSubtotal || '0.00' }}</span>
        </div>
      </div>

      <!-- Specification Upgrades -->
      <div v-if="costData?.specificationUpgrades?.length > 0" class="cost-section">
        <h4 class="section-title">Specification Upgrades</h4>
        <div
          v-for="upgrade in costData.specificationUpgrades"
          :key="upgrade.type"
          class="cost-item upgrade-item"
        >
          <span class="label">{{ upgrade.description }}:</span>
          <span class="value">+£{{ upgrade.totalCost.toFixed(2) }}/day</span>
        </div>
        <div class="cost-item subtotal">
          <span class="label">Upgrades Total:</span>
          <span class="value">£{{ costData.specificationTotal }}</span>
        </div>
      </div>

      <!-- Discounts -->
      <div v-if="costData?.discounts?.length > 0" class="cost-section discounts">
        <h4 class="section-title">
          <BaseIcon name="check-circle" :size="16" class="success-icon" />
          Discounts Applied
        </h4>
        <div
          v-for="discount in costData.discounts"
          :key="discount.type"
          class="cost-item discount-item"
        >
          <span class="label">{{ discount.description }}:</span>
          <span class="value discount-value">-£{{ discount.amount.toFixed(2) }}</span>
        </div>
        <div class="cost-item subtotal">
          <span class="label">Total Discounts:</span>
          <span class="value discount-value">-£{{ costData.totalDiscounts }}</span>
        </div>
      </div>

      <!-- Surcharges -->
      <div v-if="costData?.surcharges?.length > 0" class="cost-section surcharges">
        <h4 class="section-title">
          <BaseIcon name="alert-circle" :size="16" class="warning-icon" />
          Additional Charges
        </h4>
        <div
          v-for="surcharge in costData.surcharges"
          :key="surcharge.type"
          class="cost-item surcharge-item"
        >
          <span class="label">{{ surcharge.description }}:</span>
          <span class="value surcharge-value">+£{{ surcharge.amount.toFixed(2) }}</span>
        </div>
        <div class="cost-item subtotal">
          <span class="label">Total Surcharges:</span>
          <span class="value surcharge-value">+£{{ costData.totalSurcharges }}</span>
        </div>
      </div>

      <!-- Additional Fees -->
      <div class="cost-section">
        <div v-if="parseFloat(costData?.deliveryFee || 0) > 0" class="cost-item">
          <span class="label">Delivery Fee:</span>
          <span class="value">£{{ costData.deliveryFee }}</span>
        </div>
        <div class="cost-item">
          <span class="label">Security Deposit:</span>
          <span class="value">£{{ costData?.deposit || '0.00' }}</span>
        </div>
        <div v-if="parseFloat(costData?.vatAmount || 0) > 0" class="cost-item">
          <span class="label">VAT (20%):</span>
          <span class="value">£{{ costData.vatAmount }}</span>
        </div>
      </div>

      <!-- Total -->
      <div class="cost-section total-section">
        <div class="cost-item total">
          <span class="label">Total Cost:</span>
          <span class="value">£{{ costData?.finalTotal || '0.00' }}</span>
        </div>
      </div>

      <!-- Detailed Breakdown (Expandable) -->
      <div v-if="detailsExpanded && showDetails" class="cost-section details-section">
        <h4 class="section-title">Detailed Calculation</h4>
        <div class="calculation-steps">
          <div class="step">
            <span class="step-label">1. Base rental cost:</span>
            <span class="step-value">£{{ costData?.dailyRate || '0.00' }} × {{ costData?.rentalDays || 0 }} days = £{{ costData?.baseSubtotal || '0.00' }}</span>
          </div>
          <div v-if="costData?.specificationUpgrades?.length > 0" class="step">
            <span class="step-label">2. Specification upgrades:</span>
            <span class="step-value">+£{{ costData.specificationTotal }}</span>
          </div>
          <div v-if="costData?.discounts?.length > 0" class="step">
            <span class="step-label">3. Discounts applied:</span>
            <span class="step-value">-£{{ costData.totalDiscounts }}</span>
          </div>
          <div v-if="costData?.surcharges?.length > 0" class="step">
            <span class="step-label">4. Additional charges:</span>
            <span class="step-value">+£{{ costData.totalSurcharges }}</span>
          </div>
          <div class="step">
            <span class="step-label">5. Adjusted subtotal:</span>
            <span class="step-value">£{{ costData?.adjustedSubtotal || '0.00' }}</span>
          </div>
          <div v-if="parseFloat(costData?.deliveryFee || 0) > 0" class="step">
            <span class="step-label">6. Delivery fee:</span>
            <span class="step-value">+£{{ costData.deliveryFee }}</span>
          </div>
          <div class="step">
            <span class="step-label">7. Security deposit:</span>
            <span class="step-value">+£{{ costData?.deposit || '0.00' }}</span>
          </div>
          <div v-if="parseFloat(costData?.vatAmount || 0) > 0" class="step">
            <span class="step-label">8. VAT (20%):</span>
            <span class="step-value">+£{{ costData.vatAmount }}</span>
          </div>
        </div>
      </div>

      <!-- Important Notes -->
      <div class="cost-notes">
        <div class="note">
          <BaseIcon name="info" :size="16" />
          <span>The security deposit will be refunded upon successful return of the equipment in good condition.</span>
        </div>
        <div v-if="costData?.discounts?.length > 0" class="note success">
          <BaseIcon name="check-circle" :size="16" />
          <span>You're saving £{{ costData.totalDiscounts }} with applied discounts!</span>
        </div>
        <div v-if="costData?.calculatedAt" class="note timestamp">
          <BaseIcon name="clock" :size="16" />
          <span>Prices calculated at {{ formatTimestamp(costData.calculatedAt) }}</span>
        </div>
      </div>
    </BaseCard>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import { costCalculationService } from '@/services/costCalculationService'

export default {
  name: 'CostPreview',
  components: {
    BaseCard,
    BaseButton,
    BaseIcon
  },
  props: {
    computerType: {
      type: Object,
      default: null
    },
    startDate: {
      type: [String, Date],
      default: null
    },
    endDate: {
      type: [String, Date],
      default: null
    },
    deliveryMethod: {
      type: String,
      default: 'pickup'
    },
    specifications: {
      type: Object,
      default: () => ({})
    },
    userType: {
      type: String,
      default: 'student'
    },
    showDetails: {
      type: Boolean,
      default: true
    },
    autoUpdate: {
      type: Boolean,
      default: true
    }
  },
  emits: ['cost-calculated', 'cost-error'],
  setup(props, { emit }) {
    const detailsExpanded = ref(false)
    const costData = ref(null)
    const isCalculating = ref(false)
    const calculationError = ref(null)

    const toggleDetails = () => {
      detailsExpanded.value = !detailsExpanded.value
    }

    const formatTimestamp = (timestamp) => {
      return new Date(timestamp).toLocaleString('en-GB', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const calculateCost = () => {
      if (!props.computerType || !props.startDate || !props.endDate) {
        costData.value = null
        return
      }

      try {
        isCalculating.value = true
        calculationError.value = null

        const result = costCalculationService.calculateRentalCost({
          computerType: props.computerType,
          startDate: props.startDate,
          endDate: props.endDate,
          deliveryMethod: props.deliveryMethod,
          specifications: props.specifications,
          userType: props.userType
        })

        costData.value = result
        emit('cost-calculated', result)
      } catch (error) {
        console.error('Cost calculation error:', error)
        calculationError.value = error.message
        emit('cost-error', error)
      } finally {
        isCalculating.value = false
      }
    }

    // Watch for changes and recalculate if auto-update is enabled
    if (props.autoUpdate) {
      watch(
        [
          () => props.computerType,
          () => props.startDate,
          () => props.endDate,
          () => props.deliveryMethod,
          () => props.specifications,
          () => props.userType
        ],
        calculateCost,
        { immediate: true, deep: true }
      )
    }

    // Expose method for manual calculation
    const recalculate = () => {
      calculateCost()
    }

    return {
      detailsExpanded,
      costData,
      isCalculating,
      calculationError,
      toggleDetails,
      formatTimestamp,
      recalculate
    }
  }
}
</script>

<style scoped>
.cost-preview {
  width: 100%;
}

.cost-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
}

.cost-header h3 {
  color: var(--cardiff-gray-800);
  font-size: var(--text-xl);
  font-weight: 600;
  margin: 0;
}

.cost-breakdown-card {
  padding: var(--space-6);
}

.cost-section {
  margin-bottom: var(--space-6);
}

.cost-section:last-child {
  margin-bottom: 0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--cardiff-gray-700);
  margin-bottom: var(--space-3);
}

.success-icon {
  color: var(--color-success);
}

.warning-icon {
  color: var(--color-warning);
}

.cost-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--cardiff-gray-100);
}

.cost-item:last-child {
  border-bottom: none;
}

.cost-item .label {
  color: var(--cardiff-gray-600);
  font-size: var(--text-sm);
}

.cost-item .value {
  font-weight: 600;
  color: var(--cardiff-gray-800);
  font-size: var(--text-sm);
}

.upgrade-item .value {
  color: var(--color-info);
}

.discount-item .discount-value {
  color: var(--color-success);
}

.surcharge-item .surcharge-value {
  color: var(--color-warning);
}

.subtotal {
  border-top: 1px solid var(--cardiff-gray-200);
  padding-top: var(--space-3);
  margin-top: var(--space-2);
  font-weight: 600;
}

.total {
  font-size: var(--text-lg);
  font-weight: 700;
  color: var(--cardiff-red);
  border-top: 2px solid var(--cardiff-red);
  padding-top: var(--space-3);
  margin-top: var(--space-3);
}

.total-section {
  border-top: 2px solid var(--cardiff-gray-200);
  padding-top: var(--space-4);
  margin-top: var(--space-4);
}

.details-section {
  border-top: 1px solid var(--cardiff-gray-200);
  padding-top: var(--space-4);
  margin-top: var(--space-4);
}

.calculation-steps {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.step {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-2);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
}

.step-label {
  font-size: var(--text-sm);
  color: var(--cardiff-gray-600);
}

.step-value {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--cardiff-gray-800);
}

.cost-notes {
  margin-top: var(--space-6);
  padding-top: var(--space-4);
  border-top: 1px solid var(--cardiff-gray-200);
}

.note {
  display: flex;
  align-items: flex-start;
  gap: var(--space-2);
  margin-bottom: var(--space-3);
  padding: var(--space-3);
  background: var(--color-info);
  color: white;
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  line-height: 1.4;
}

.note:last-child {
  margin-bottom: 0;
}

.note.success {
  background: var(--color-success);
}

.note.timestamp {
  background: var(--cardiff-gray-100);
  color: var(--cardiff-gray-600);
}

/* Responsive design */
@media (max-width: 768px) {
  .cost-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }

  .cost-breakdown-card {
    padding: var(--space-4);
  }

  .cost-item {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
  }

  .step {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
  }
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .cost-item {
    border-bottom-width: 2px;
  }
  
  .total {
    border-top-width: 3px;
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  * {
    transition: none !important;
  }
}
</style>