<template>
  <div class="device-selection-step">
    <!-- Search and Filter Controls -->
    <div class="controls-section">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-input
            v-model="searchQuery"
            placeholder="Search devices..."
            clearable
            @input="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-col>
        <el-col :span="6">
          <el-select
            v-model="selectedCategory"
            placeholder="Category"
            clearable
            @change="handleCategoryChange"
          >
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select
            v-model="availabilityFilter"
            placeholder="Availability"
            @change="handleAvailabilityChange"
          >
            <el-option label="All Devices" value="all" />
            <el-option label="Available Only" value="available" />
            <el-option label="Reserved" value="reserved" />
          </el-select>
        </el-col>
      </el-row>
    </div>

    <!-- Device Grid -->
    <div class="devices-section">
      <el-row :gutter="20" v-loading="loading">
        <el-col 
          v-for="device in filteredDevices" 
          :key="device.id"
          :xs="24" :sm="12" :md="8" :lg="6"
          class="device-col"
        >
          <DeviceCard
            :device="device"
            :selected="selectedDevice?.id === device.id"
            @select="handleDeviceSelect"
            @view-details="handleViewDetails"
          />
        </el-col>
      </el-row>

      <!-- Empty State -->
      <div v-if="!loading && filteredDevices.length === 0" class="empty-state">
        <el-empty description="No devices found">
          <el-button type="primary" @click="clearFilters">Clear Filters</el-button>
        </el-empty>
      </div>
    </div>

    <!-- Selected Device Summary -->
    <div v-if="selectedDevice" class="selected-device-summary">
      <el-card class="summary-card">
        <template #header>
          <div class="summary-header">
            <h3>Selected Device</h3>
            <el-button type="text" @click="clearSelection">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
        </template>
        
        <div class="summary-content">
          <el-row :gutter="20">
            <el-col :span="4">
              <div class="device-image">
                <img 
                  v-if="selectedDevice.image" 
                  :src="selectedDevice.image" 
                  :alt="selectedDevice.name"
                />
                <div v-else class="no-image">
                  <el-icon size="40"><Monitor /></el-icon>
                </div>
              </div>
            </el-col>
            <el-col :span="20">
              <div class="device-info">
                <h4>{{ selectedDevice.name }}</h4>
                <p class="device-description">{{ selectedDevice.description }}</p>
                
                <div class="device-meta">
                  <el-tag :type="getStatusTagType(selectedDevice.status)">
                    {{ selectedDevice.status }}
                  </el-tag>
                  <el-tag type="info">{{ selectedDevice.category_name }}</el-tag>
                  <el-tag type="info">{{ selectedDevice.location_name }}</el-tag>
                </div>

                <div v-if="selectedDevice.requires_training" class="training-notice">
                  <el-alert
                    title="Training Required"
                    description="This device requires special training before use."
                    type="warning"
                    :closable="false"
                    show-icon
                  />
                </div>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-card>
    </div>

    <!-- Action Buttons -->
    <div class="actions-section">
      <el-button 
        type="primary" 
        size="large"
        :disabled="!selectedDevice"
        @click="handleNext"
      >
        Continue with Selected Device
        <el-icon><ArrowRight /></el-icon>
      </el-button>
    </div>

    <!-- Device Details Modal -->
    <DeviceDetailsModal
      v-model:visible="detailsModalVisible"
      :device="deviceForDetails"
      @reserve="handleDeviceSelect"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Monitor, Close, ArrowRight } from '@element-plus/icons-vue'

// Import child components
import DeviceCard from '@/components/devices/DeviceCard.vue'
import DeviceDetailsModal from '@/components/devices/DeviceDetailsModal.vue'

// Import API services
import { deviceAPI } from '@/api/devices'
import { categoryAPI } from '@/api/categories'

export default {
  name: 'DeviceSelectionStep',
  components: {
    DeviceCard,
    DeviceDetailsModal,
    Search,
    Monitor,
    Close,
    ArrowRight
  },
  props: {
    selectedDevice: {
      type: Object,
      default: null
    },
    prefilterCategory: {
      type: String,
      default: null
    },
    prefilterLocation: {
      type: String,
      default: null
    }
  },
  emits: ['update:selectedDevice', 'device-selected', 'next'],
  setup(props, { emit }) {
    // Reactive state
    const loading = ref(false)
    const devices = ref([])
    const categories = ref([])
    const searchQuery = ref('')
    const selectedCategory = ref(props.prefilterCategory || '')
    const availabilityFilter = ref('available')
    const detailsModalVisible = ref(false)
    const deviceForDetails = ref(null)

    // Computed properties
    const filteredDevices = computed(() => {
      let filtered = devices.value

      // Search filter
      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        filtered = filtered.filter(device => 
          device.name.toLowerCase().includes(query) ||
          device.description.toLowerCase().includes(query) ||
          device.category_name.toLowerCase().includes(query)
        )
      }

      // Category filter
      if (selectedCategory.value) {
        filtered = filtered.filter(device => 
          device.category === selectedCategory.value
        )
      }

      // Availability filter
      if (availabilityFilter.value !== 'all') {
        if (availabilityFilter.value === 'available') {
          filtered = filtered.filter(device => device.is_available)
        } else if (availabilityFilter.value === 'reserved') {
          filtered = filtered.filter(device => !device.is_available)
        }
      }

      return filtered
    })

    // Methods
    const loadDevices = async () => {
      try {
        loading.value = true
        const response = await deviceAPI.list({
          is_active: true,
          availability: availabilityFilter.value === 'available' ? 'available' : undefined
        })
        devices.value = response.data.results || []
      } catch (error) {
        console.error('Failed to load devices:', error)
        ElMessage.error('Failed to load devices')
      } finally {
        loading.value = false
      }
    }

    const loadCategories = async () => {
      try {
        const response = await categoryAPI.list()
        categories.value = response.data.results || []
      } catch (error) {
        console.error('Failed to load categories:', error)
      }
    }

    const handleDeviceSelect = (device) => {
      emit('update:selectedDevice', device)
      emit('device-selected', device)
      
      // Scroll to summary
      setTimeout(() => {
        const summaryElement = document.querySelector('.selected-device-summary')
        if (summaryElement) {
          summaryElement.scrollIntoView({ behavior: 'smooth' })
        }
      }, 100)
    }

    const handleViewDetails = (device) => {
      deviceForDetails.value = device
      detailsModalVisible.value = true
    }

    const handleSearch = () => {
      // Debounced search is handled by the computed property
    }

    const handleCategoryChange = () => {
      // Filter will be applied by computed property
    }

    const handleAvailabilityChange = () => {
      loadDevices() // Reload with new availability filter
    }

    const clearFilters = () => {
      searchQuery.value = ''
      selectedCategory.value = ''
      availabilityFilter.value = 'all'
    }

    const clearSelection = () => {
      emit('update:selectedDevice', null)
    }

    const handleNext = () => {
      if (props.selectedDevice) {
        emit('next')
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

    // Watchers
    watch(() => props.prefilterCategory, (newCategory) => {
      if (newCategory) {
        selectedCategory.value = newCategory
      }
    })

    // Lifecycle
    onMounted(() => {
      loadDevices()
      loadCategories()
    })

    return {
      // State
      loading,
      devices,
      categories,
      searchQuery,
      selectedCategory,
      availabilityFilter,
      detailsModalVisible,
      deviceForDetails,
      
      // Computed
      filteredDevices,
      
      // Methods
      handleDeviceSelect,
      handleViewDetails,
      handleSearch,
      handleCategoryChange,
      handleAvailabilityChange,
      clearFilters,
      clearSelection,
      handleNext,
      getStatusTagType
    }
  }
}
</script>

<style scoped>
.device-selection-step {
  padding: 20px 0;
}

.controls-section {
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.devices-section {
  margin-bottom: 30px;
  min-height: 300px;
}

.device-col {
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.selected-device-summary {
  margin-bottom: 30px;
}

.summary-card {
  border: 2px solid #D82027;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-header h3 {
  margin: 0;
  color: #D82027;
}

.summary-content {
  padding: 10px 0;
}

.device-image {
  text-align: center;
}

.device-image img {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 8px;
}

.no-image {
  width: 80px;
  height: 80px;
  background: #f0f0f0;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
}

.device-info h4 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 1.2em;
}

.device-description {
  margin: 0 0 12px 0;
  color: #666;
  line-height: 1.4;
}

.device-meta {
  margin-bottom: 12px;
}

.device-meta .el-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}

.training-notice {
  margin-top: 12px;
}

.actions-section {
  text-align: center;
  padding: 20px;
  border-top: 1px solid #e5e7eb;
}

/* Responsive Design */
@media (max-width: 768px) {
  .controls-section .el-col {
    margin-bottom: 10px;
  }
  
  .summary-content .el-col:first-child {
    margin-bottom: 15px;
  }
  
  .device-image {
    display: flex;
    justify-content: center;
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

.el-select {
  width: 100%;
}

/* Loading states */
.el-loading-mask {
  border-radius: 8px;
}

/* Animations */
.device-col {
  transition: transform 0.2s ease;
}

.device-col:hover {
  transform: translateY(-2px);
}
</style>