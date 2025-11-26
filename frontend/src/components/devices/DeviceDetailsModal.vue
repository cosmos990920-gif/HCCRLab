<template>
  <el-dialog
    v-model="dialogVisible"
    :title="device?.name || 'Device Details'"
    width="800px"
    center
    @close="handleClose"
  >
    <div v-if="currentDevice" class="device-details" v-loading="loading">
      <!-- Device Header -->
      <div class="device-header">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="device-image">
              <img 
                v-if="currentDevice.image" 
                :src="currentDevice.image" 
                :alt="currentDevice.name"
              />
              <div v-else class="no-image">
                <el-icon size="60"><Monitor /></el-icon>
              </div>
            </div>
          </el-col>
          <el-col :span="16">
            <div class="device-info">
              <h3>{{ currentDevice.name }}</h3>
              <p class="description">{{ currentDevice.description }}</p>
              
              <div class="device-meta">
                <el-tag :type="getStatusTagType(currentDevice.status)" size="large">
                  {{ getStatusText(currentDevice.status) }}
                </el-tag>
                <el-tag type="info" size="large">{{ currentDevice.category_name }}</el-tag>
                <el-tag type="info" size="large">{{ currentDevice.location_name }}</el-tag>
              </div>

              <div v-if="currentDevice.requires_training" class="training-alert">
                <el-alert
                  title="Training Required"
                  description="This device requires special training before use. Please ensure you have completed the required training."
                  type="warning"
                  :closable="false"
                  show-icon
                />
              </div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- Device Specifications -->
      <div v-if="currentDevice.specifications && Object.keys(currentDevice.specifications).length > 0" class="specifications-section">
        <h4>Specifications</h4>
        <div class="specifications-grid">
          <div 
            v-for="(value, key) in currentDevice.specifications" 
            :key="key"
            class="spec-item"
          >
            <label>{{ formatSpecKey(key) }}:</label>
            <span>{{ value }}</span>
          </div>
        </div>
      </div>

      <!-- Device Details -->
      <div class="details-section">
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="detail-group">
              <h4>Basic Information</h4>
              <div class="detail-item" v-if="currentDevice.model_number">
                <label>Model:</label>
                <span>{{ currentDevice.model_number }}</span>
              </div>
              <div class="detail-item" v-if="currentDevice.serial_number">
                <label>Serial Number:</label>
                <span>{{ currentDevice.serial_number }}</span>
              </div>
              <div class="detail-item" v-if="currentDevice.manufacturer">
                <label>Manufacturer:</label>
                <span>{{ currentDevice.manufacturer }}</span>
              </div>
              <div class="detail-item">
                <label>Condition:</label>
                <el-tag :type="getConditionTagType(currentDevice.condition)">
                  {{ formatCondition(currentDevice.condition) }}
                </el-tag>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="detail-group">
              <h4>Reservation Limits</h4>
              <div class="detail-item">
                <label>Max Reservation:</label>
                <span>{{ device.max_reservation_hours }} hours</span>
              </div>
              <div class="detail-item">
                <label>Advance Booking:</label>
                <span>{{ device.advance_booking_days }} days</span>
              </div>
              <div class="detail-item">
                <label>Training Required:</label>
                <el-tag :type="device.requires_training ? 'warning' : 'success'">
                  {{ device.requires_training ? 'Yes' : 'No' }}
                </el-tag>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- Availability Status -->
      <div class="availability-section">
        <h4>Current Status</h4>
        <div class="availability-content">
          <div class="status-indicator" :class="{ 'available': device.is_available }">
            <el-icon v-if="device.is_available"><CircleCheck /></el-icon>
            <el-icon v-else><CircleClose /></el-icon>
            <span>{{ device.is_available ? 'Available for reservation' : 'Not available' }}</span>
          </div>

          <!-- Current Reservation -->
          <div v-if="device.current_reservation" class="current-reservation">
            <h5>Currently Reserved</h5>
            <div class="reservation-info">
              <p><strong>User:</strong> {{ device.current_reservation.user }}</p>
              <p><strong>Until:</strong> {{ formatDateTime(device.current_reservation.end_time) }}</p>
              <p><strong>Purpose:</strong> {{ device.current_reservation.purpose }}</p>
            </div>
          </div>

          <!-- Next Reservation -->
          <div v-if="device.next_reservation" class="next-reservation">
            <h5>Next Reservation</h5>
            <div class="reservation-info">
              <p><strong>User:</strong> {{ device.next_reservation.user }}</p>
              <p><strong>Starts:</strong> {{ formatDateTime(device.next_reservation.start_time) }}</p>
            </div>
          </div>

          <!-- Usage Statistics -->
          <div v-if="device.usage_hours_today !== undefined" class="usage-stats">
            <h5>Today's Usage</h5>
            <div class="stats-content">
              <div class="stat-item">
                <span class="stat-value">{{ device.usage_hours_today }}h</span>
                <span class="stat-label">Hours Used</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ device.reservation_count || 0 }}</span>
                <span class="stat-label">Total Reservations</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Accessories Section -->
      <div v-if="currentDevice.accessories && currentDevice.accessories.length > 0" class="accessories-section">
        <h4>Associated Accessories</h4>
        <div class="accessories-grid">
          <div
            v-for="acc in currentDevice.accessories"
            :key="acc.id"
            class="accessory-item"
          >
            <div class="accessory-header">
              <h5>{{ acc.name }}</h5>
              <el-tag size="small" type="info">{{ acc.is_active ? 'Active' : 'Inactive' }}</el-tag>
            </div>
            <p v-if="acc.description" class="accessory-description">{{ acc.description }}</p>
            <div class="accessory-location">
              <el-icon><Location /></el-icon>
              <span>
                {{ acc.location_name }}
                <template v-if="acc.location_building"> - {{ acc.location_building }}</template>
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Manual/Documentation -->
      <div v-if="currentDevice.manual_url" class="manual-section">
        <h4>Documentation</h4>
        <el-button type="primary" @click="openManual">
          <el-icon><Document /></el-icon>
          View Manual
        </el-button>
      </div>

      <!-- Maintenance Information -->
      <div v-if="currentDevice.last_maintenance || currentDevice.next_maintenance" class="maintenance-section">
        <h4>Maintenance</h4>
        <div class="maintenance-info">
          <div v-if="currentDevice.last_maintenance" class="maintenance-item">
            <label>Last Maintenance:</label>
            <span>{{ formatDate(currentDevice.last_maintenance) }}</span>
          </div>
          <div v-if="currentDevice.next_maintenance" class="maintenance-item">
            <label>Next Maintenance:</label>
            <span>{{ formatDate(currentDevice.next_maintenance) }}</span>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleClose">Close</el-button>
        <el-button 
          type="primary" 
          :disabled="!currentDevice?.is_available"
          @click="handleReserve"
        >
          <el-icon><Calendar /></el-icon>
          Reserve Device
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script>
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Monitor, CircleCheck, CircleClose, Document, Calendar, Location
} from '@element-plus/icons-vue'
import { deviceAPI } from '@/api/devices'

export default {
  name: 'DeviceDetailsModal',
  components: {
    Monitor,
    CircleCheck,
    CircleClose,
    Document,
    Calendar,
    Location
  },
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    device: {
      type: Object,
      default: null
    }
  },
  emits: ['update:visible', 'reserve'],
  setup(props, { emit }) {
    // State
    const deviceDetails = ref(null)
    const loading = ref(false)

    // Computed properties
    const dialogVisible = computed({
      get: () => props.visible,
      set: (value) => emit('update:visible', value)
    })

    const currentDevice = computed(() => {
      return deviceDetails.value || props.device
    })

    // Methods
    const loadDeviceDetails = async () => {
      if (!props.device?.id) return
      
      try {
        loading.value = true
        const response = await deviceAPI.getById(props.device.id)
        deviceDetails.value = response.data
      } catch (error) {
        console.error('Failed to load device details:', error)
        ElMessage.error('Failed to load device details')
        deviceDetails.value = props.device
      } finally {
        loading.value = false
      }
    }

    const handleClose = () => {
      deviceDetails.value = null
      emit('update:visible', false)
    }

    const handleReserve = () => {
      if (currentDevice.value?.is_available) {
        emit('reserve', currentDevice.value)
        handleClose()
      }
    }

    // Watchers
    watch(() => props.visible, (newVisible) => {
      if (newVisible && props.device?.id) {
        loadDeviceDetails()
      }
    })

    const openManual = () => {
      if (currentDevice.value?.manual_url) {
        window.open(currentDevice.value.manual_url, '_blank')
      }
    }

    const getStatusTagType = (status) => {
      const statusTypes = {
        'available': 'success',
        'reserved': 'warning',
        'in_use': 'danger',
        'maintenance': 'info',
        'retired': 'info',
        'damaged': 'danger'
      }
      return statusTypes[status] || 'info'
    }

    const getStatusText = (status) => {
      const statusTexts = {
        'available': 'Available',
        'reserved': 'Reserved',
        'in_use': 'In Use',
        'maintenance': 'Under Maintenance',
        'retired': 'Retired',
        'damaged': 'Damaged'
      }
      return statusTexts[status] || 'Unknown'
    }

    const getConditionTagType = (condition) => {
      const conditionTypes = {
        'excellent': 'success',
        'good': 'success',
        'fair': 'warning',
        'poor': 'danger',
        'needs_repair': 'danger'
      }
      return conditionTypes[condition] || 'info'
    }

    const formatCondition = (condition) => {
      return condition.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
    }

    const formatSpecKey = (key) => {
      return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
    }

    const formatDateTime = (dateTimeString) => {
      if (!dateTimeString) return 'Not set'
      
      const date = new Date(dateTimeString)
      return date.toLocaleString('en-GB', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'Not set'
      
      const date = new Date(dateString)
      return date.toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    return {
      // State
      deviceDetails,
      loading,
      currentDevice,
      
      // Computed
      dialogVisible,
      
      // Methods
      handleClose,
      handleReserve,
      openManual,
      loadDeviceDetails,
      getStatusTagType,
      getStatusText,
      getConditionTagType,
      formatCondition,
      formatSpecKey,
      formatDateTime,
      formatDate
    }
  }
}
</script>

<style scoped>
.device-details {
  padding: 10px 0;
}

.device-header {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e5e7eb;
}

.device-image {
  text-align: center;
}

.device-image img {
  width: 100%;
  max-width: 200px;
  height: 150px;
  object-fit: cover;
  border-radius: 8px;
}

.no-image {
  width: 100%;
  height: 150px;
  background: #f3f4f6;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
}

.device-info h3 {
  margin: 0 0 12px 0;
  color: #374151;
  font-size: 1.5em;
}

.description {
  margin: 0 0 16px 0;
  color: #6b7280;
  line-height: 1.5;
}

.device-meta {
  margin-bottom: 16px;
}

.device-meta .el-tag {
  margin-right: 8px;
  margin-bottom: 8px;
}

.training-alert {
  margin-top: 16px;
}

.specifications-section,
.details-section,
.availability-section,
.manual-section,
.maintenance-section {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.specifications-section:last-child,
.details-section:last-child,
.availability-section:last-child,
.manual-section:last-child,
.maintenance-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.specifications-section h4,
.details-section h4,
.availability-section h4,
.manual-section h4,
.maintenance-section h4 {
  margin: 0 0 16px 0;
  color: #D82027;
  font-size: 1.2em;
}

.specifications-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.spec-item {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
}

.spec-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.spec-item span {
  color: #374151;
  font-weight: 500;
}

.detail-group h4 {
  margin: 0 0 12px 0;
  color: #374151;
  font-size: 1.1em;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  padding: 8px 0;
}

.detail-item label {
  font-weight: 500;
  color: #6b7280;
}

.detail-item span {
  color: #374151;
  font-weight: 500;
}

.availability-content {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1.1em;
  font-weight: 500;
  margin-bottom: 20px;
  color: #EF4444;
}

.status-indicator.available {
  color: #10B981;
}

.current-reservation,
.next-reservation,
.usage-stats {
  margin-bottom: 20px;
}

.current-reservation:last-child,
.next-reservation:last-child,
.usage-stats:last-child {
  margin-bottom: 0;
}

.current-reservation h5,
.next-reservation h5,
.usage-stats h5 {
  margin: 0 0 8px 0;
  color: #374151;
  font-size: 1em;
}

.reservation-info p {
  margin: 4px 0;
  color: #6b7280;
}

.stats-content {
  display: flex;
  gap: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 1.5em;
  font-weight: bold;
  color: #D82027;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.9em;
  color: #6b7280;
}

.maintenance-info {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 6px;
}

.maintenance-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.maintenance-item:last-child {
  margin-bottom: 0;
}

.maintenance-item label {
  font-weight: 500;
  color: #6b7280;
}

.maintenance-item span {
  color: #374151;
  font-weight: 500;
}

.accessories-section {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.accessories-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.accessories-section h4 {
  margin: 0 0 16px 0;
  color: #D82027;
  font-size: 1.2em;
}

.accessories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.accessory-item {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.accessory-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.accessory-header h5 {
  margin: 0;
  color: #374151;
  font-size: 1.1em;
  font-weight: 600;
}

.accessory-description {
  margin: 8px 0;
  color: #6b7280;
  font-size: 0.9em;
  line-height: 1.4;
}

.accessory-location {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.9em;
  color: #6b7280;
  margin-top: 8px;
}

.accessory-location span {
  font-weight: 500;
}

.dialog-footer {
  display: flex;
  gap: 12px;
}

/* Responsive Design */
@media (max-width: 768px) {
  .device-header .el-col:first-child {
    margin-bottom: 20px;
  }
  
  .specifications-grid {
    grid-template-columns: 1fr;
  }
  
  .detail-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .stats-content {
    flex-direction: column;
    gap: 12px;
  }
  
  .maintenance-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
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

/* Dialog customization */
:deep(.el-dialog__header) {
  background: #f8f9fa;
  border-bottom: 1px solid #e5e7eb;
}

:deep(.el-dialog__title) {
  color: #D82027;
  font-weight: 600;
}
</style>