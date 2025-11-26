<template>
  <BaseCard class="rental-card">
    <div class="rental-header">
      <div class="rental-info">
        <h3 class="rental-title">{{ computerTypeName }}</h3>
        <div class="rental-id">Rental #{{ rental.id.slice(-8) }}</div>
      </div>
      <div class="rental-status">
        <span :class="['status-badge', `status-${rental.status}`]">
          {{ getStatusText(rental.status) }}
        </span>
      </div>
    </div>

    <div class="rental-details">
      <div class="detail-row">
        <div class="detail-item">
          <BaseIcon name="calendar" />
          <div class="detail-content">
            <span class="detail-label">Rental Period</span>
            <span class="detail-value">
              {{ formatDate(rental.start_date) }} - {{ formatDate(rental.end_date) }}
            </span>
          </div>
        </div>
        
        <div class="detail-item">
          <BaseIcon name="clock" />
          <div class="detail-content">
            <span class="detail-label">Duration</span>
            <span class="detail-value">{{ rentalDuration }} days</span>
          </div>
        </div>
      </div>

      <div class="detail-row">
        <div class="detail-item">
          <BaseIcon name="truck" />
          <div class="detail-content">
            <span class="detail-label">Delivery Method</span>
            <span class="detail-value">{{ getDeliveryMethodText(rental.delivery_method) }}</span>
          </div>
        </div>
        
        <div class="detail-item">
          <BaseIcon name="pound-sign" />
          <div class="detail-content">
            <span class="detail-label">Total Cost</span>
            <span class="detail-value">£{{ rental.total_cost }}</span>
          </div>
        </div>
      </div>

      <div v-if="rental.purpose" class="purpose-section">
        <span class="detail-label">Purpose:</span>
        <p class="purpose-text">{{ rental.purpose }}</p>
      </div>
    </div>

    <!-- Progress indicator for active rentals -->
    <div v-if="rental.status === 'active'" class="rental-progress">
      <div class="progress-info">
        <span class="progress-label">Rental Progress</span>
        <span class="progress-percentage">{{ progressPercentage }}%</span>
      </div>
      <BaseProgress 
        :percentage="progressPercentage" 
        :color="getProgressColor(progressPercentage)"
      />
      <div class="time-remaining">
        <span v-if="daysRemaining > 0">{{ daysRemaining }} days remaining</span>
        <span v-else-if="hoursRemaining > 0" class="urgent">{{ hoursRemaining }} hours remaining</span>
        <span v-else class="overdue">Overdue</span>
      </div>
    </div>

    <!-- Action buttons -->
    <div class="rental-actions">
      <BaseButton
        type="default"
        size="small"
        @click="$emit('view-details', rental)"
      >
        <BaseIcon name="eye" />
        View Details
      </BaseButton>

      <BaseButton
        v-if="canCancel"
        type="danger"
        size="small"
        @click="handleCancel"
      >
        <BaseIcon name="x" />
        Cancel
      </BaseButton>

      <BaseButton
        v-if="canExtend"
        type="primary"
        size="small"
        @click="$emit('extend', rental)"
      >
        <BaseIcon name="plus" />
        Extend
      </BaseButton>

      <BaseButton
        v-if="canReturn"
        type="success"
        size="small"
        @click="handleReturn"
      >
        <BaseIcon name="check" />
        Mark as Returned
      </BaseButton>
    </div>
  </BaseCard>
</template>

<script>
import { computed } from 'vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseProgress from '@/components/ui/BaseProgress.vue'
import { computerRentalAPI } from '@/api/computerRentals'

export default {
  name: 'RentalCard',
  components: {
    BaseCard,
    BaseIcon,
    BaseButton,
    BaseProgress
  },
  props: {
    rental: {
      type: Object,
      required: true
    }
  },
  emits: ['view-details', 'cancel', 'extend', 'return'],
  setup(props, { emit }) {
    // Computed properties
    const computerTypeName = computed(() => {
      const types = computerRentalAPI.getComputerTypes()
      const type = types.find(t => t.key === props.rental.computer_type)
      return type ? type.name : props.rental.computer_type
    })

    const rentalDuration = computed(() => {
      const start = new Date(props.rental.start_date)
      const end = new Date(props.rental.end_date)
      const diffTime = Math.abs(end - start)
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
      return diffDays
    })

    const progressPercentage = computed(() => {
      if (props.rental.status !== 'active') return 0
      
      const start = new Date(props.rental.start_date)
      const end = new Date(props.rental.end_date)
      const now = new Date()
      
      const totalTime = end - start
      const elapsedTime = now - start
      
      const percentage = Math.min(100, Math.max(0, (elapsedTime / totalTime) * 100))
      return Math.round(percentage)
    })

    const daysRemaining = computed(() => {
      if (props.rental.status !== 'active') return 0
      
      const end = new Date(props.rental.end_date)
      const now = new Date()
      const diffTime = end - now
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
      
      return Math.max(0, diffDays)
    })

    const hoursRemaining = computed(() => {
      if (props.rental.status !== 'active' || daysRemaining.value > 0) return 0
      
      const end = new Date(props.rental.end_date)
      const now = new Date()
      const diffTime = end - now
      const diffHours = Math.ceil(diffTime / (1000 * 60 * 60))
      
      return Math.max(0, diffHours)
    })

    const canCancel = computed(() => {
      return ['pending', 'approved'].includes(props.rental.status)
    })

    const canExtend = computed(() => {
      return ['active', 'approved'].includes(props.rental.status)
    })

    const canReturn = computed(() => {
      return props.rental.status === 'active'
    })

    // Methods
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

    const getDeliveryMethodText = (method) => {
      return method === 'pickup' ? 'Pickup' : 'Delivery'
    }

    const getProgressColor = (percentage) => {
      if (percentage < 50) return '#10B981' // Green
      if (percentage < 80) return '#F59E0B' // Yellow
      return '#EF4444' // Red
    }

    const handleCancel = () => {
      emit('cancel', props.rental)
    }

    const handleReturn = () => {
      emit('return', props.rental)
    }

    return {
      computerTypeName,
      rentalDuration,
      progressPercentage,
      daysRemaining,
      hoursRemaining,
      canCancel,
      canExtend,
      canReturn,
      formatDate,
      getStatusText,
      getDeliveryMethodText,
      getProgressColor,
      handleCancel,
      handleReturn
    }
  }
}
</script>

<style scoped>
.rental-card {
  border: 1px solid var(--cardiff-gray-200);
  transition: all 0.2s ease;
}

.rental-card:hover {
  border-color: var(--cardiff-red);
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.1);
}

.rental-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--space-4);
}

.rental-title {
  color: var(--cardiff-gray-800);
  font-size: var(--text-lg);
  font-weight: 600;
  margin: 0 0 var(--space-1) 0;
}

.rental-id {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
  font-family: monospace;
}

.status-badge {
  padding: var(--space-1) var(--space-3);
  border-radius: 20px;
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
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

.rental-details {
  margin-bottom: var(--space-4);
}

.detail-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
  margin-bottom: var(--space-3);
}

.detail-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-2);
}

.detail-content {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.detail-label {
  color: var(--cardiff-gray-500);
  font-size: var(--text-xs);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.detail-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-sm);
  font-weight: 500;
  margin-top: var(--space-1);
}

.purpose-section {
  margin-top: var(--space-4);
  padding-top: var(--space-3);
  border-top: 1px solid var(--cardiff-gray-200);
}

.purpose-text {
  color: var(--cardiff-gray-700);
  font-size: var(--text-sm);
  line-height: 1.5;
  margin: var(--space-2) 0 0 0;
}

.rental-progress {
  margin: var(--space-4) 0;
  padding: var(--space-3);
  background: var(--cardiff-gray-50);
  border-radius: 8px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-2);
}

.progress-label {
  color: var(--cardiff-gray-600);
  font-size: var(--text-sm);
  font-weight: 500;
}

.progress-percentage {
  color: var(--cardiff-gray-800);
  font-size: var(--text-sm);
  font-weight: 600;
}

.time-remaining {
  margin-top: var(--space-2);
  text-align: center;
  font-size: var(--text-sm);
  font-weight: 500;
}

.time-remaining .urgent {
  color: var(--color-warning);
}

.time-remaining .overdue {
  color: var(--color-error);
}

.rental-actions {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
  margin-top: var(--space-4);
  padding-top: var(--space-3);
  border-top: 1px solid var(--cardiff-gray-200);
}

.warning-text {
  color: var(--color-warning);
  font-size: var(--text-sm);
  margin-top: var(--space-2);
}

/* Responsive design */
@media (max-width: 768px) {
  .rental-header {
    flex-direction: column;
    gap: var(--space-2);
  }
  
  .detail-row {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }
  
  .rental-actions {
    justify-content: center;
  }
}

/* Accessibility improvements */
@media (prefers-reduced-motion: reduce) {
  .rental-card {
    transition: none;
  }
}

/* Focus management */
.rental-actions button:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}
</style>