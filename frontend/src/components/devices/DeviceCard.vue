<template>
  <div 
    class="device-card"
    :class="{ 
      'selected': selected,
      'unavailable': !device.is_available,
      'requires-training': device.requires_training
    }"
    @click="handleSelect"
  >
    <!-- Device Image -->
    <div class="device-image">
      <img 
        v-if="device.image" 
        :src="device.image" 
        :alt="device.name"
        @error="handleImageError"
      />
      <div v-else class="no-image">
        <el-icon size="40"><Monitor /></el-icon>
      </div>
      
      <!-- Status Badge -->
      <div class="status-badge" :class="getStatusClass(device.status)">
        {{ getStatusText(device.status) }}
      </div>
      
      <!-- Selection Indicator -->
      <div v-if="selected" class="selection-indicator">
        <el-icon><Check /></el-icon>
      </div>
    </div>

    <!-- Device Info -->
    <div class="device-info">
      <h4 class="device-name">{{ device.name }}</h4>
      <p class="device-description">{{ truncateText(device.description, 80) }}</p>
      
      <!-- Device Meta -->
      <div class="device-meta">
        <el-tag size="small" type="info">{{ device.category_name }}</el-tag>
        <el-tag size="small" type="info">{{ device.location_name }}</el-tag>
      </div>

      <!-- Training Notice -->
      <div v-if="device.requires_training" class="training-notice">
        <el-icon><Warning /></el-icon>
        <span>Training Required</span>
      </div>

      <!-- Availability Info -->
      <div class="availability-info">
        <div v-if="device.is_available" class="available">
          <el-icon><CircleCheck /></el-icon>
          <span>Available</span>
        </div>
        <div v-else class="unavailable">
          <el-icon><CircleClose /></el-icon>
          <span>{{ getUnavailableReason() }}</span>
        </div>
      </div>

      <!-- Current Usage -->
      <div v-if="device.current_reservation" class="current-usage">
        <div class="usage-info">
          <el-icon><Clock /></el-icon>
          <span>In use until {{ formatTime(device.current_reservation.end_time) }}</span>
        </div>
        <div class="user-info">
          by {{ device.current_reservation.user }}
        </div>
      </div>

      <!-- Next Reservation -->
      <div v-if="device.next_reservation && device.is_available" class="next-reservation">
        <div class="next-info">
          <el-icon><Calendar /></el-icon>
          <span>Next: {{ formatTime(device.next_reservation.start_time) }}</span>
        </div>
      </div>

      <!-- Accessories -->
      <div v-if="device.accessories && device.accessories.length > 0" class="device-accessories">
        <div class="accessories-header">
          <el-icon size="14"><Package /></el-icon>
          <span>{{ device.accessories.length }} accessory(ies)</span>
        </div>
        <div class="accessories-preview">
          <span
            v-for="(acc, index) in device.accessories.slice(0, 2)"
            :key="acc.id"
            class="accessory-tag"
          >
            {{ acc.name }}
          </span>
          <span v-if="device.accessories.length > 2" class="more-accessories">
            +{{ device.accessories.length - 2 }} more
          </span>
        </div>
      </div>
    </div>

    <!-- Action Buttons -->
    <div class="device-actions">
      <el-button 
        type="primary" 
        size="small"
        :disabled="!device.is_available"
        @click.stop="handleSelect"
      >
        {{ selected ? 'Selected' : 'Select' }}
      </el-button>
      
      <el-button 
        type="text" 
        size="small"
        @click.stop="handleViewDetails"
      >
        Details
      </el-button>
    </div>
  </div>
</template>

<script>
import {
  Monitor, Check, Warning, CircleCheck, CircleClose,
  Clock, Calendar, Package
} from '@element-plus/icons-vue'

export default {
  name: 'DeviceCard',
  components: {
    Monitor,
    Check,
    Warning,
    CircleCheck,
    CircleClose,
    Clock,
    Calendar,
    Package
  },
  props: {
    device: {
      type: Object,
      required: true
    },
    selected: {
      type: Boolean,
      default: false
    },
    compact: {
      type: Boolean,
      default: false
    }
  },
  emits: ['select', 'view-details'],
  setup(props, { emit }) {
    // Methods
    const handleSelect = () => {
      if (props.device.is_available) {
        emit('select', props.device)
      }
    }

    const handleViewDetails = () => {
      emit('view-details', props.device)
    }

    const handleImageError = (event) => {
      // Hide broken image
      event.target.style.display = 'none'
    }

    const getStatusClass = (status) => {
      const statusClasses = {
        'available': 'status-available',
        'reserved': 'status-reserved',
        'in_use': 'status-in-use',
        'maintenance': 'status-maintenance',
        'retired': 'status-retired',
        'damaged': 'status-damaged'
      }
      return statusClasses[status] || 'status-unknown'
    }

    const getStatusText = (status) => {
      const statusTexts = {
        'available': 'Available',
        'reserved': 'Reserved',
        'in_use': 'In Use',
        'maintenance': 'Maintenance',
        'retired': 'Retired',
        'damaged': 'Damaged'
      }
      return statusTexts[status] || 'Unknown'
    }

    const getUnavailableReason = () => {
      if (props.device.status === 'reserved') {
        return 'Currently reserved'
      } else if (props.device.status === 'in_use') {
        return 'Currently in use'
      } else if (props.device.status === 'maintenance') {
        return 'Under maintenance'
      } else if (props.device.status === 'damaged') {
        return 'Damaged'
      } else if (props.device.status === 'retired') {
        return 'Retired'
      }
      return 'Not available'
    }

    const truncateText = (text, maxLength) => {
      if (!text) return ''
      if (text.length <= maxLength) return text
      return text.substring(0, maxLength) + '...'
    }

    const formatTime = (timeString) => {
      if (!timeString) return ''
      
      const date = new Date(timeString)
      return date.toLocaleString('en-GB', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    return {
      handleSelect,
      handleViewDetails,
      handleImageError,
      getStatusClass,
      getStatusText,
      getUnavailableReason,
      truncateText,
      formatTime
    }
  }
}
</script>

<style scoped>
.device-card {
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  padding: 16px;
  background: white;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.device-card:hover {
  border-color: #D82027;
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.1);
  transform: translateY(-2px);
}

.device-card.selected {
  border-color: #10B981;
  background: #f0fdf4;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
}

.device-card.unavailable {
  opacity: 0.7;
  cursor: not-allowed;
}

.device-card.unavailable:hover {
  transform: none;
  border-color: #e5e7eb;
  box-shadow: none;
}

.device-card.requires-training {
  border-left: 4px solid #F59E0B;
}

.device-image {
  position: relative;
  text-align: center;
  margin-bottom: 12px;
}

.device-image img {
  width: 100%;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
}

.no-image {
  width: 100%;
  height: 120px;
  background: #f3f4f6;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
}

.status-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.75em;
  font-weight: 500;
  color: white;
}

.status-available {
  background: #10B981;
}

.status-reserved {
  background: #F59E0B;
}

.status-in-use {
  background: #EF4444;
}

.status-maintenance {
  background: #6B7280;
}

.status-retired {
  background: #9CA3AF;
}

.status-damaged {
  background: #DC2626;
}

.selection-indicator {
  position: absolute;
  top: 8px;
  left: 8px;
  width: 24px;
  height: 24px;
  background: #10B981;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.device-info {
  flex: 1;
  margin-bottom: 12px;
}

.device-name {
  margin: 0 0 8px 0;
  font-size: 1.1em;
  font-weight: 600;
  color: #374151;
  line-height: 1.3;
}

.device-description {
  margin: 0 0 12px 0;
  color: #6b7280;
  font-size: 0.9em;
  line-height: 1.4;
}

.device-meta {
  margin-bottom: 12px;
}

.device-meta .el-tag {
  margin-right: 6px;
  margin-bottom: 4px;
}

.training-notice {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #F59E0B;
  font-size: 0.85em;
  font-weight: 500;
  margin-bottom: 12px;
}

.availability-info {
  margin-bottom: 8px;
}

.available,
.unavailable {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.9em;
  font-weight: 500;
}

.available {
  color: #10B981;
}

.unavailable {
  color: #EF4444;
}

.current-usage,
.next-reservation {
  font-size: 0.85em;
  color: #6b7280;
  margin-bottom: 8px;
}

.usage-info,
.next-info {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 2px;
}

.user-info {
  padding-left: 20px;
  font-style: italic;
}

.device-accessories {
  font-size: 0.85em;
  color: #6b7280;
  margin-bottom: 8px;
}

.accessories-header {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 4px;
  font-weight: 500;
  color: #374151;
}

.accessories-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
}

.accessory-tag {
  background: #f3f4f6;
  color: #374151;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.75em;
  font-weight: 500;
  border: 1px solid #e5e7eb;
}

.more-accessories {
  color: #9ca3af;
  font-size: 0.75em;
  font-style: italic;
}

.device-actions {
  display: flex;
  gap: 8px;
  margin-top: auto;
}

.device-actions .el-button {
  flex: 1;
}

/* Compact variant */
.device-card.compact {
  padding: 12px;
}

.device-card.compact .device-image img,
.device-card.compact .no-image {
  height: 80px;
}

.device-card.compact .device-name {
  font-size: 1em;
}

.device-card.compact .device-description {
  font-size: 0.85em;
}

/* Responsive Design */
@media (max-width: 768px) {
  .device-card {
    padding: 12px;
  }
  
  .device-image img,
  .no-image {
    height: 100px;
  }
  
  .device-actions {
    flex-direction: column;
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

.el-button--primary:disabled {
  --el-button-bg-color: #e5e7eb;
  --el-button-border-color: #e5e7eb;
  --el-button-text-color: #9ca3af;
}

/* Animations */
.device-card {
  animation: fadeInUp 0.3s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>