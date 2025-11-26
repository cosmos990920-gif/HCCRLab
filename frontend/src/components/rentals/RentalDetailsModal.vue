<template>
  <BaseModal
    :visible="visible"
    :title="`Rental Details - ${computerTypeName}`"
    size="large"
    @close="$emit('close')"
  >
    <div class="rental-details-modal">
      <!-- Status and Basic Info -->
      <div class="details-section">
        <div class="section-header">
          <h3>Rental Information</h3>
          <span :class="['status-badge', `status-${rental.status}`]">
            {{ getStatusText(rental.status) }}
          </span>
        </div>
        
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">Rental ID</span>
            <span class="info-value">{{ rental.id }}</span>
          </div>
          
          <div class="info-item">
            <span class="info-label">Computer Type</span>
            <span class="info-value">{{ computerTypeName }}</span>
          </div>
          
          <div class="info-item">
            <span class="info-label">Start Date</span>
            <span class="info-value">{{ formatDateTime(rental.start_date) }}</span>
          </div>
          
          <div class="info-item">
            <span class="info-label">End Date</span>
            <span class="info-value">{{ formatDateTime(rental.end_date) }}</span>
          </div>
          
          <div class="info-item">
            <span class="info-label">Duration</span>
            <span class="info-value">{{ rentalDuration }} days</span>
          </div>
          
          <div class="info-item">
            <span class="info-label">Delivery Method</span>
            <span class="info-value">{{ getDeliveryMethodText(rental.delivery_method) }}</span>
          </div>
        </div>
      </div>

      <!-- Computer Specifications -->
      <div v-if="rental.specifications" class="details-section">
        <h3>Computer Specifications</h3>
        <div class="specs-grid">
          <div v-if="rental.specifications.ram" class="spec-item">
            <BaseIcon name="memory" />
            <div>
              <span class="spec-label">RAM</span>
              <span class="spec-value">{{ rental.specifications.ram }}</span>
            </div>
          </div>
          
          <div v-if="rental.specifications.cpu" class="spec-item">
            <BaseIcon name="cpu" />
            <div>
              <span class="spec-label">Processor</span>
              <span class="spec-value">{{ rental.specifications.cpu }}</span>
            </div>
          </div>
          
          <div v-if="rental.specifications.gpu" class="spec-item">
            <BaseIcon name="monitor" />
            <div>
              <span class="spec-label">Graphics</span>
              <span class="spec-value">{{ rental.specifications.gpu }}</span>
            </div>
          </div>
          
          <div v-if="rental.specifications.storage" class="spec-item">
            <BaseIcon name="hard-drive" />
            <div>
              <span class="spec-label">Storage</span>
              <span class="spec-value">{{ rental.specifications.storage }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Purpose and Delivery -->
      <div class="details-section">
        <h3>Usage Details</h3>
        <div class="usage-details">
          <div class="usage-item">
            <span class="usage-label">Purpose</span>
            <p class="usage-value">{{ rental.purpose }}</p>
          </div>
          
          <div v-if="rental.delivery_address" class="usage-item">
            <span class="usage-label">Delivery Address</span>
            <p class="usage-value">{{ rental.delivery_address }}</p>
          </div>
        </div>
      </div>

      <!-- Cost Breakdown -->
      <div class="details-section">
        <h3>Cost Information</h3>
        <div class="cost-breakdown">
          <div class="cost-item">
            <span class="cost-label">Daily Rate</span>
            <span class="cost-value">£{{ rental.daily_rate }}</span>
          </div>
          
          <div class="cost-item">
            <span class="cost-label">Duration</span>
            <span class="cost-value">{{ rentalDuration }} days</span>
          </div>
          
          <div class="cost-item">
            <span class="cost-label">Subtotal</span>
            <span class="cost-value">£{{ (rental.daily_rate * rentalDuration).toFixed(2) }}</span>
          </div>
          
          <div class="cost-item">
            <span class="cost-label">Deposit</span>
            <span class="cost-value">£{{ rental.deposit }}</span>
          </div>
          
          <div class="cost-item total">
            <span class="cost-label">Total Cost</span>
            <span class="cost-value">£{{ rental.total_cost }}</span>
          </div>
        </div>
      </div>

      <!-- Timeline -->
      <div v-if="rental.status === 'active'" class="details-section">
        <h3>Rental Progress</h3>
        <div class="rental-timeline">
          <div class="timeline-item completed">
            <div class="timeline-marker"></div>
            <div class="timeline-content">
              <span class="timeline-title">Rental Started</span>
              <span class="timeline-date">{{ formatDateTime(rental.start_date) }}</span>
            </div>
          </div>
          
          <div class="timeline-item current">
            <div class="timeline-marker"></div>
            <div class="timeline-content">
              <span class="timeline-title">Currently Active</span>
              <span class="timeline-date">{{ progressText }}</span>
            </div>
          </div>
          
          <div class="timeline-item">
            <div class="timeline-marker"></div>
            <div class="timeline-content">
              <span class="timeline-title">Expected Return</span>
              <span class="timeline-date">{{ formatDateTime(rental.end_date) }}</span>
            </div>
          </div>
        </div>
        
        <div class="progress-section">
          <BaseProgress 
            :percentage="progressPercentage" 
            :color="getProgressColor(progressPercentage)"
          />
          <div class="progress-info">
            <span>{{ progressPercentage }}% complete</span>
            <span v-if="daysRemaining > 0">{{ daysRemaining }} days remaining</span>
            <span v-else-if="hoursRemaining > 0" class="urgent">{{ hoursRemaining }} hours remaining</span>
            <span v-else class="overdue">Overdue</span>
          </div>
        </div>
      </div>

      <!-- Action History -->
      <div v-if="rental.history && rental.history.length > 0" class="details-section">
        <h3>Action History</h3>
        <div class="history-list">
          <div 
            v-for="(action, index) in rental.history" 
            :key="index"
            class="history-item"
          >
            <div class="history-icon">
              <BaseIcon :name="getHistoryIcon(action.type)" />
            </div>
            <div class="history-content">
              <span class="history-action">{{ action.description }}</span>
              <span class="history-date">{{ formatDateTime(action.timestamp) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="modal-actions">
        <BaseButton variant="outline" @click="$emit('close')">
          Close
        </BaseButton>
        
        <BaseButton
          v-if="canExtend"
          variant="primary"
          @click="$emit('extend-rental', rental)"
        >
          <BaseIcon name="plus" />
          Extend Rental
        </BaseButton>
        
        <BaseButton
          v-if="canCancel"
          variant="danger"
          @click="$emit('cancel-rental', rental)"
        >
          <BaseIcon name="x" />
          Cancel Rental
        </BaseButton>
        
        <BaseButton
          v-if="canReturn"
          variant="success"
          @click="$emit('return-rental', rental)"
        >
          <BaseIcon name="check" />
          Mark as Returned
        </BaseButton>
        
        <BaseButton
          variant="outline"
          @click="$emit('download-receipt', rental)"
        >
          <BaseIcon name="download" />
          Download Receipt
        </BaseButton>
      </div>
    </template>
  </BaseModal>
</template>

<script>
import { computed } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseProgress from '@/components/ui/BaseProgress.vue'
import { computerRentalAPI } from '@/api/computerRentals'

export default {
  name: 'RentalDetailsModal',
  components: {
    BaseModal,
    BaseIcon,
    BaseButton,
    BaseProgress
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
  emits: ['close', 'extend-rental', 'cancel-rental', 'return-rental', 'download-receipt'],
  setup(props) {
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

    const progressText = computed(() => {
      if (daysRemaining.value > 0) {
        return `${daysRemaining.value} days remaining`
      } else if (hoursRemaining.value > 0) {
        return `${hoursRemaining.value} hours remaining`
      } else {
        return 'Overdue'
      }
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

    const formatDateTime = (dateString) => {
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

    const getHistoryIcon = (type) => {
      const iconMap = {
        created: 'plus',
        approved: 'check',
        started: 'play',
        extended: 'clock',
        returned: 'check-circle',
        cancelled: 'x-circle'
      }
      return iconMap[type] || 'info'
    }

    return {
      computerTypeName,
      rentalDuration,
      progressPercentage,
      daysRemaining,
      hoursRemaining,
      progressText,
      canCancel,
      canExtend,
      canReturn,
      formatDateTime,
      getStatusText,
      getDeliveryMethodText,
      getProgressColor,
      getHistoryIcon
    }
  }
}
</script>

<style scoped>
.rental-details-modal {
  max-width: 800px;
}

.details-section {
  margin-bottom: var(--space-8);
  padding-bottom: var(--space-6);
  border-bottom: 1px solid var(--cardiff-gray-200);
}

.details-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
}

.details-section h3 {
  color: var(--cardiff-gray-800);
  font-size: var(--text-xl);
  font-weight: 600;
  margin: 0;
}

.status-badge {
  padding: var(--space-2) var(--space-4);
  border-radius: 20px;
  font-size: var(--text-sm);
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

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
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
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 600;
}

.specs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
}

.spec-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  background: var(--cardiff-gray-50);
  border-radius: 8px;
}

.spec-item svg {
  color: var(--cardiff-red);
  flex-shrink: 0;
}

.spec-label {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
  font-weight: 500;
  display: block;
}

.spec-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 600;
  display: block;
  margin-top: var(--space-1);
}

.usage-details {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.usage-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.usage-label {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.usage-value {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  line-height: 1.6;
  margin: 0;
}

.cost-breakdown {
  background: var(--cardiff-gray-50);
  border-radius: 8px;
  padding: var(--space-4);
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

.rental-timeline {
  margin-bottom: var(--space-6);
}

.timeline-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
  position: relative;
}

.timeline-item:not(:last-child)::after {
  content: '';
  position: absolute;
  left: 12px;
  top: 32px;
  width: 2px;
  height: 24px;
  background: var(--cardiff-gray-300);
}

.timeline-marker {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--cardiff-gray-300);
  flex-shrink: 0;
  position: relative;
}

.timeline-item.completed .timeline-marker {
  background: var(--color-success);
}

.timeline-item.current .timeline-marker {
  background: var(--cardiff-red);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.timeline-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.timeline-title {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 600;
}

.timeline-date {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
}

.progress-section {
  background: var(--cardiff-gray-50);
  border-radius: 8px;
  padding: var(--space-4);
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: var(--space-3);
  font-size: var(--text-sm);
  font-weight: 500;
}

.progress-info .urgent {
  color: var(--color-warning);
}

.progress-info .overdue {
  color: var(--color-error);
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.history-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  background: var(--cardiff-gray-50);
  border-radius: 8px;
}

.history-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--cardiff-red);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.history-action {
  color: var(--cardiff-gray-800);
  font-size: var(--text-base);
  font-weight: 500;
}

.history-date {
  color: var(--cardiff-gray-500);
  font-size: var(--text-sm);
}

.modal-actions {
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
  flex-wrap: wrap;
}

/* Responsive design */
@media (max-width: 768px) {
  .rental-details-modal {
    max-width: 100%;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
  
  .info-grid,
  .specs-grid {
    grid-template-columns: 1fr;
  }
  
  .modal-actions {
    justify-content: center;
  }
  
  .progress-info {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
}

/* Accessibility improvements */
@media (prefers-reduced-motion: reduce) {
  .timeline-item.current .timeline-marker {
    animation: none;
  }
}

/* Focus management */
.modal-actions button:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}
</style>