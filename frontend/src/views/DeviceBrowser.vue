<template>
  <div class="device-browser">
    <!-- Page Header -->
    <header class="page-header">
      <h1 class="page-title">Browse Equipment</h1>
      <p class="page-subtitle">Explore available lab equipment and make reservations for your research projects.</p>
    </header>

    <!-- Search and Filters -->
    <section class="search-section" aria-label="Search and filter equipment">
      <BaseCard class="search-card">
        <div class="search-content">
          <div class="search-input">
            <label for="equipment-search" class="sr-only">Search equipment</label>
            <input 
              id="equipment-search"
              type="text" 
              placeholder="Search equipment..." 
              v-model="searchQuery"
              class="search-field"
              :aria-describedby="searchQuery ? 'search-results-count' : null"
              @input="announceSearchResults"
            />
            <BaseIcon name="search" :size="18" class="search-icon" aria-hidden="true" />
          </div>
          <div class="filter-buttons" role="group" aria-label="Filter equipment by status">
            <button 
              v-for="(status, index) in statusFilters" 
              :key="status.value"
              :class="['filter-btn', { 'active': selectedStatus === status.value }]"
              :aria-pressed="selectedStatus === status.value"
              :aria-label="`Filter by ${status.label}`"
              @click="handleStatusFilter(status.value)"
              @keydown="handleFilterKeydown($event, index)"
            >
              {{ status.label }}
            </button>
          </div>
          <div id="search-results-count" class="sr-only" aria-live="polite">
            {{ filteredDevices.length }} equipment items found
          </div>
        </div>
      </BaseCard>
    </section>

    <!-- Enhanced Reservation Flow Modal -->
    <div 
      v-if="showEnhancedReservation" 
      class="reservation-modal-overlay" 
      role="dialog"
      aria-modal="true"
      aria-labelledby="reservation-modal-title"
      aria-describedby="reservation-modal-description"
      @click="closeEnhancedReservation"
      @keydown.escape="closeEnhancedReservation"
    >
      <div class="reservation-modal" @click.stop>
        <div class="modal-header">
          <h2 id="reservation-modal-title">Enhanced Reservation</h2>
          <p id="reservation-modal-description" class="sr-only">
            Complete your equipment reservation using the enhanced booking flow
          </p>
          <BaseButton 
            variant="ghost" 
            size="sm" 
            @click="closeEnhancedReservation"
            aria-label="Close reservation flow"
            ref="closeModalButton"
          >
            <BaseIcon name="close" :size="20" aria-hidden="true" />
          </BaseButton>
        </div>
        <div class="modal-content">
          <EnhancedReservationFlow
            :initial-device="selectedDeviceForReservation"
            :auto-start="true"
            @reservation-created="onReservationCreated"
            @flow-cancelled="closeEnhancedReservation"
          />
        </div>
      </div>
    </div>

    <!-- Error Boundary -->
    <ErrorBoundary
      :error="error"
      :on-retry="() => retryOperation(() => fetchDevices(currentPage), 'Load devices')"
      @retry="error = null"
    >
      <!-- Loading State with Skeleton -->
      <div v-if="loading" class="devices-grid">
        <DeviceCardSkeleton 
          v-for="n in 6" 
          :key="`skeleton-${n}`"
        />
      </div>

      <!-- Devices Grid -->
      <section v-else class="devices-grid" role="grid" aria-label="Equipment grid">
      <article 
        v-for="(device, index) in filteredDevices" 
        :key="device.id"
        class="device-card"
        role="gridcell"
        :aria-label="`${device.name}, ${getStatusText(device.status)}, ${getVenueRequirementText(device)}`"
        :aria-describedby="`device-desc-${device.id}`"
        tabindex="0"
        @click="$router.push(`/devices/${device.id}`)"
        @keydown="handleDeviceKeydown($event, index)"
      >
        <div class="device-image">
          <DeviceImage 
            :src="device.image" 
            alt=""
            size="md"
            aspect-ratio="4/3"
            :label="device.name"
            rounded
            aria-hidden="true"
          />
          <div 
            class="device-status" 
            :class="`status-${device.status}`"
            :aria-label="`Status: ${getStatusText(device.status)}`"
          >
            {{ getStatusText(device.status) }}
          </div>
          <!-- Venue Requirement Indicator -->
          <div 
            v-if="device.requires_venue"
            class="venue-indicator"
            :aria-label="'Requires venue selection'"
            title="This device requires venue selection"
          >
            <BaseIcon name="location" :size="16" />
          </div>
        </div>
        <div class="device-info">
          <h3 class="device-name">{{ device.name }}</h3>
          <p :id="`device-desc-${device.id}`" class="device-description">
            {{ device.description || 'No description available' }}
          </p>
          
          <!-- Venue Requirements Info -->
          <div v-if="device.requires_venue || device.compatible_venues?.length" class="venue-info">
            <div class="venue-requirement">
              <BaseIcon name="location" :size="14" />
              <span class="venue-text">
                {{ device.requires_venue ? 'Venue required' : 'Venue optional' }}
                <span v-if="device.compatible_venues?.length" class="venue-count">
                  ({{ device.compatible_venues.length }} available)
                </span>
              </span>
            </div>
          </div>

          <!-- Real-time Availability -->
          <div v-if="device.status === 'available'" class="availability-info">
            <div class="availability-indicator">
              <div class="availability-dot"></div>
              <span class="availability-text">Available now</span>
              <span v-if="device.next_available" class="next-available">
                Next: {{ formatTime(device.next_available) }}
              </span>
            </div>
          </div>

          <div class="device-actions">
            <BaseButton 
              variant="primary" 
              size="sm"
              :aria-label="`View details for ${device.name}`"
              @click.stop="$router.push(`/devices/${device.id}`)"
            >
              View Details
            </BaseButton>
          </div>
        </div>
      </article>
    </section>

      <!-- Empty State -->
      <BaseEmptyState
        v-if="!loading && filteredDevices.length === 0"
        title="No equipment found"
        :description="searchQuery ? 'Try adjusting your search terms or filters.' : 'No equipment is currently available.'"
        icon="package"
        variant="search"
        :primary-action="searchQuery ? {
          text: 'Clear Search',
          handler: () => { searchQuery = ''; selectedStatus = 'all'; }
        } : null"
      />
    </ErrorBoundary>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDeviceService } from '@/api/services/deviceService'
import { useReservationService } from '@/api/services/reservationService'
import { useApi } from '@/composables/useApi'
import { useToast } from '@/composables/useToast'
import { useAuth } from '@/composables/useAuth'
import { useRealTimeUpdates } from '@/composables/useRealTimeUpdates'
import BaseButton from '@/components/ui/BaseButton.vue';
import BaseCard from '@/components/ui/BaseCard.vue';
import BaseIcon from '@/components/ui/BaseIcon.vue';
import DeviceImage from '@/components/ui/DeviceImage.vue';
import DeviceCardSkeleton from '@/components/ui/DeviceCardSkeleton.vue';
import BaseEmptyState from '@/components/ui/BaseEmptyState.vue';
import ErrorBoundary from '@/components/ui/ErrorBoundary.vue';
import EnhancedReservationFlow from '@/components/reservations/EnhancedReservationFlow.vue';

export default {
  name: 'DeviceBrowser',
  components: {
    BaseButton,
    BaseCard,
    BaseIcon,
    DeviceImage,
    DeviceCardSkeleton,
    BaseEmptyState,
    ErrorBoundary,
    EnhancedReservationFlow
  },
  setup() {
    // Services
    const router = useRouter()
    const deviceService = useDeviceService()
    const reservationService = useReservationService()
    const { getOperationLoadingState, isOnline } = useApi()
    const { showToast } = useToast()
    const { isAuthenticated, requireAuth } = useAuth()

    // Reactive state
    const devices = ref([])
    const categories = ref([])
    const locations = ref([])
    const searchQuery = ref('')
    const selectedStatus = ref('computer') // Default to showing computers first
    const selectedCategory = ref('')
    const selectedLocation = ref('')
    const currentPage = ref(1)
    const totalPages = ref(1)
    const totalCount = ref(0)
    const error = ref(null)
    const retryCount = ref(0)
    const maxRetries = 3

    // Filter options - Split "All Equipment" into Computer and Device types
    const statusFilters = ref([
      { value: 'computer', label: 'Computers' },
      { value: 'device', label: 'Devices' },
      { value: 'available', label: 'Available' },
      { value: 'reserved', label: 'Reserved' },
      { value: 'maintenance', label: 'Maintenance' }
    ])

    // Loading states
    const devicesLoading = computed(() => getOperationLoadingState('devices-list').isLoading)
    const categoriesLoading = computed(() => getOperationLoadingState('device-categories').isLoading)
    const locationsLoading = computed(() => getOperationLoadingState('device-locations').isLoading)
    const quickBookLoading = ref(new Set()) // Track loading state for individual quick book operations

    // Enhanced reservation state
    const showEnhancedReservation = ref(false)
    const selectedDeviceForReservation = ref(null)

    // Computed properties
    const filteredDevices = computed(() => {
      let filtered = devices.value

      // Client-side filtering for immediate feedback
      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        filtered = filtered.filter(device => 
          device.name.toLowerCase().includes(query) ||
          (device.description && device.description.toLowerCase().includes(query))
        )
      }

      // Filter by equipment type (Computer vs Device) or status
      if (selectedStatus.value === 'computer') {
        // Show only computers
        filtered = filtered.filter(device => {
          const categoryName = device.category_name || device.category?.name || ''
          return categoryName.toLowerCase().includes('computer')
        })
      } else if (selectedStatus.value === 'device') {
        // Show only non-computer devices
        filtered = filtered.filter(device => {
          const categoryName = device.category_name || device.category?.name || ''
          return !categoryName.toLowerCase().includes('computer')
        })
      } else if (selectedStatus.value && selectedStatus.value !== 'all') {
        // Filter by status (available, reserved, maintenance)
        filtered = filtered.filter(device => device.status === selectedStatus.value)
      }

      if (selectedCategory.value) {
        filtered = filtered.filter(device => device.category === selectedCategory.value)
      }

      if (selectedLocation.value) {
        filtered = filtered.filter(device => device.location === selectedLocation.value)
      }

      return filtered
    })

    const hasFilters = computed(() => {
      return searchQuery.value || 
             selectedStatus.value || 
             selectedCategory.value || 
             selectedLocation.value
    })

    // Methods
    const fetchDevices = async (page = 1, showRetryToast = false) => {
      try {
        error.value = null
        const filters = {
          page,
          pageSize: 100,
          search: searchQuery.value,
          // Only pass status if it's a real status (not equipment type filter)
          status: ['available', 'reserved', 'maintenance'].includes(selectedStatus.value) ? selectedStatus.value : '',
          category: selectedCategory.value,
          location: selectedLocation.value
        }

        const response = await deviceService.getDevices(filters, {
          useOfflineCache: true,
          offlineCacheKey: `devices-${JSON.stringify(filters)}`,
          offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
          showErrorToast: !showRetryToast
        })
        
        devices.value = response.results || response
        currentPage.value = response.page || 1
        totalPages.value = response.total_pages || 1
        totalCount.value = response.count || devices.value.length
        retryCount.value = 0

        if (showRetryToast) {
          showToast('Devices loaded successfully', 'success')
        }

      } catch (err) {
        console.error('Failed to fetch devices:', err)
        error.value = err
        
        if (retryCount.value < maxRetries && isOnline.value) {
          retryCount.value++
          showToast(`Retrying... (${retryCount.value}/${maxRetries})`, 'info')
          setTimeout(() => fetchDevices(page, true), 2000 * retryCount.value)
        } else if (!isOnline.value) {
          showToast('You are offline. Showing cached data if available.', 'warning')
        } else {
          showToast('Failed to load devices. Please check your connection and try again.', 'error')
        }
      }
    }

    const fetchCategories = async () => {
      try {
        const response = await deviceService.getCategories()
        categories.value = response.results || response
      } catch (error) {
        console.error('Failed to fetch categories:', error)
      }
    }

    const fetchLocations = async () => {
      try {
        const response = await deviceService.getLocations()
        locations.value = response.results || response
      } catch (error) {
        console.error('Failed to fetch locations:', error)
      }
    }

    const searchDevices = async () => {
      if (searchQuery.value && searchQuery.value.length >= 2) {
        try {
          const filters = {
            category: selectedCategory.value,
            location: selectedLocation.value,
            status: selectedStatus.value !== 'all' ? selectedStatus.value : ''
          }

          const response = await deviceService.searchDevices(searchQuery.value, filters)
          devices.value = response.results || response
          totalCount.value = response.count || devices.value.length
        } catch (error) {
          console.error('Search failed:', error)
          showToast('Search failed. Please try again.', 'error')
        }
      } else {
        // If search query is too short, fetch all devices
        await fetchDevices()
      }
    }

    const quickBook = async (device) => {
      if (!isAuthenticated.value) {
        showToast('Please sign in to make a reservation', 'warning')
        requireAuth()
        return
      }

      if (device.status !== 'available') {
        showToast('This device is not available for booking', 'warning')
        return
      }

      // Add device to loading set
      quickBookLoading.value.add(device.id)

      try {
        // Optimistic update - temporarily mark device as reserved
        const originalStatus = device.status
        device.status = 'reserved'

        const optimisticUpdate = () => {
          device.status = 'reserved'
        }

        const revertOptimisticUpdate = () => {
          device.status = originalStatus
        }

        // Quick reserve for 2 hours with optimistic update
        await reservationService.quickReserve(device.id, 2, 'Quick reservation from device browser', {
          optimisticUpdate,
          onError: revertOptimisticUpdate
        })

        showToast(`${device.name} has been reserved for 2 hours`, 'success')
        
        // Refresh devices to get updated data
        setTimeout(() => fetchDevices(currentPage.value), 1000)

      } catch (error) {
        console.error('Quick booking failed:', error)
        
        // Revert optimistic update
        device.status = 'available'
        
        if (error.apiError?.type === 'conflict') {
          showToast('This device is no longer available. Please try another time slot.', 'error')
        } else if (error.apiError?.type === 'validation') {
          showToast('Unable to create reservation. Please check the device details.', 'error')
        } else if (!isOnline.value) {
          showToast('You are offline. Reservation will be created when connection is restored.', 'info')
        } else {
          showToast('Quick booking failed. Please try the detailed booking form.', 'error')
        }
        
        // Navigate to device detail page as fallback for complex bookings
        if (error.apiError?.type === 'validation' || error.apiError?.type === 'conflict') {
          setTimeout(() => router.push(`/devices/${device.id}`), 2000)
        }
      } finally {
        // Remove device from loading set
        quickBookLoading.value.delete(device.id)
      }
    }

    const getStatusText = (status) => {
      const statusMap = {
        'available': 'Available',
        'reserved': 'Reserved',
        'maintenance': 'Maintenance',
        'in_use': 'In Use'
      }
      return statusMap[status] || status
    }

    const handleStatusFilter = (value) => {
      selectedStatus.value = value
      fetchDevices(1) // Reset to first page when filtering
      announceSearchResults()
    }

    const clearFilters = () => {
      searchQuery.value = ''
      selectedStatus.value = 'all'
      selectedCategory.value = ''
      selectedLocation.value = ''
      fetchDevices(1)
    }

    const announceTimeout = ref(null)
    const announceSearchResults = () => {
      // Debounce the announcement to avoid too many announcements
      clearTimeout(announceTimeout.value)
      announceTimeout.value = setTimeout(() => {
        const count = filteredDevices.value.length
        const message = `${count} equipment item${count !== 1 ? 's' : ''} found`
        
        // Update the live region
        const liveRegion = document.getElementById('search-results-count')
        if (liveRegion) {
          liveRegion.textContent = message
        }
      }, 500)
    }

    const handleFilterKeydown = (event, index) => {
      const filters = statusFilters.value
      let newIndex = index
      
      switch (event.key) {
        case 'ArrowRight':
        case 'ArrowDown':
          newIndex = (index + 1) % filters.length
          break
        case 'ArrowLeft':
        case 'ArrowUp':
          newIndex = (index - 1 + filters.length) % filters.length
          break
        case 'Home':
          newIndex = 0
          break
        case 'End':
          newIndex = filters.length - 1
          break
        default:
          return
      }
      
      if (newIndex !== index) {
        event.preventDefault()
        const nextButton = document.querySelector(`.filter-btn:nth-child(${newIndex + 1})`)
        if (nextButton) {
          nextButton.focus()
        }
      }
    }

    const handleDeviceKeydown = (event, index) => {
      const deviceList = filteredDevices.value
      let newIndex = index
      const columns = getGridColumns()
      
      switch (event.key) {
        case 'Enter':
        case ' ':
          event.preventDefault()
          router.push(`/devices/${deviceList[index].id}`)
          break
        case 'ArrowRight':
          newIndex = (index + 1) % deviceList.length
          break
        case 'ArrowLeft':
          newIndex = (index - 1 + deviceList.length) % deviceList.length
          break
        case 'ArrowDown':
          newIndex = Math.min(index + columns, deviceList.length - 1)
          break
        case 'ArrowUp':
          newIndex = Math.max(index - columns, 0)
          break
        case 'Home':
          newIndex = 0
          break
        case 'End':
          newIndex = deviceList.length - 1
          break
        case 'PageDown':
          newIndex = Math.min(index + (columns * 3), deviceList.length - 1)
          break
        case 'PageUp':
          newIndex = Math.max(index - (columns * 3), 0)
          break
        default:
          return
      }
      
      if (newIndex !== index) {
        event.preventDefault()
        const nextCard = document.querySelector(`.device-card:nth-child(${newIndex + 1})`)
        if (nextCard) {
          nextCard.focus()
          nextCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
        }
      }
    }

    const getGridColumns = () => {
      const width = window.innerWidth
      if (width < 768) return 1
      if (width < 1024) return 2
      if (width < 1280) return 3
      return 4
    }

    // Watchers for reactive search
    watch(searchQuery, (newQuery) => {
      if (newQuery.length >= 2) {
        searchDevices()
      } else if (newQuery.length === 0) {
        fetchDevices()
      }
    }, { debounce: 300 })

    watch([selectedCategory, selectedLocation], () => {
      fetchDevices(1)
    })

    // Real-time updates
    const { subscribe: subscribeToUpdates } = useRealTimeUpdates()
    let unsubscribeDeviceUpdates = null
    let unsubscribeReservationUpdates = null

    // Subscribe to real-time device updates
    const setupRealTimeUpdates = () => {
      unsubscribeDeviceUpdates = subscribeToUpdates('device_update', (payload) => {
        const { device, action } = payload
        
        // Update device in local state
        const deviceIndex = devices.value.findIndex(d => d.id === device.id)
        if (deviceIndex > -1) {
          devices.value[deviceIndex] = { ...devices.value[deviceIndex], ...device }
        }
        
        // Show toast for relevant updates
        if (action === 'status_changed' && device.status === 'available') {
          showToast(`${device.name} is now available for booking`, 'success')
        }
      })

      unsubscribeReservationUpdates = subscribeToUpdates('reservation_update', (payload) => {
        const { reservation, action } = payload
        
        // Update device status if reservation affects it
        if (reservation.device_id) {
          const deviceIndex = devices.value.findIndex(d => d.id === reservation.device_id)
          if (deviceIndex > -1) {
            const device = devices.value[deviceIndex]
            
            // Update device status based on reservation action
            if (action === 'approved' && device.status === 'available') {
              device.status = 'reserved'
            } else if (action === 'cancelled' && device.status === 'reserved') {
              device.status = 'available'
            }
          }
        }
      })
    }

    // Retry mechanism for failed operations
    const retryOperation = async (operation, operationName) => {
      try {
        await operation()
        showToast(`${operationName} completed successfully`, 'success')
      } catch (error) {
        console.error(`Retry failed for ${operationName}:`, error)
        showToast(`${operationName} failed. Please try again.`, 'error')
      }
    }

    // Lifecycle hooks
    onMounted(async () => {
      try {
        // Load initial data with error handling
        await Promise.allSettled([
          fetchDevices(),
          fetchCategories(),
          fetchLocations()
        ])

        // Set up real-time updates
        setupRealTimeUpdates()

      } catch (error) {
        console.error('Failed to initialize DeviceBrowser:', error)
        showToast('Failed to load initial data. Some features may not work properly.', 'error')
      }
    })

    onUnmounted(() => {
      // Clean up real-time subscriptions
      if (unsubscribeDeviceUpdates) {
        unsubscribeDeviceUpdates()
      }
      if (unsubscribeReservationUpdates) {
        unsubscribeReservationUpdates()
      }
    })

    // Enhanced reservation methods
    const startEnhancedReservation = (device) => {
      if (!isAuthenticated.value) {
        showToast('Please sign in to make a reservation', 'warning')
        requireAuth()
        return
      }

      if (device.status !== 'available') {
        showToast('This device is not available for booking', 'warning')
        return
      }

      selectedDeviceForReservation.value = device
      showEnhancedReservation.value = true
    }

    const closeEnhancedReservation = () => {
      showEnhancedReservation.value = false
      selectedDeviceForReservation.value = null
    }

    const onReservationCreated = (data) => {
      showToast(`Reservation created successfully for ${data.reservationData.device.name}`, 'success')
      closeEnhancedReservation()
      
      // Refresh devices to get updated data
      fetchDevices(currentPage.value)
    }

    const getVenueRequirementText = (device) => {
      if (device.requires_venue) {
        return 'Venue required'
      } else if (device.compatible_venues?.length) {
        return 'Venue optional'
      }
      return ''
    }

    const formatTime = (timeString) => {
      if (!timeString) return ''
      
      try {
        const date = new Date(timeString)
        return date.toLocaleTimeString([], { 
          hour: '2-digit', 
          minute: '2-digit',
          hour12: true 
        })
      } catch (error) {
        return timeString
      }
    }

    return {
      // State
      devices,
      categories,
      locations,
      searchQuery,
      selectedStatus,
      selectedCategory,
      selectedLocation,
      currentPage,
      totalPages,
      totalCount,
      statusFilters,
      error,
      quickBookLoading,
      showEnhancedReservation,
      selectedDeviceForReservation,
      
      // Computed
      filteredDevices,
      hasFilters,
      loading: devicesLoading,
      
      // Methods
      fetchDevices,
      searchDevices,
      quickBook,
      getStatusText,
      handleStatusFilter,
      clearFilters,
      announceSearchResults,
      handleFilterKeydown,
      handleDeviceKeydown,
      getGridColumns,
      retryOperation,
      startEnhancedReservation,
      closeEnhancedReservation,
      onReservationCreated,
      getVenueRequirementText,
      formatTime
    }
  }
}
</script>

<style scoped>
.device-browser {
  width: 100%;
}

/* Page Header */
.page-header {
  margin-bottom: var(--space-8);
  text-align: center;
}

.page-title {
  font-size: var(--text-3xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
  font-family: var(--font-family-heading);
}

.page-subtitle {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin: 0;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
}

/* Search Section */
.search-section {
  margin-bottom: var(--space-8);
}

.search-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.search-input {
  position: relative;
  max-width: 500px;
  margin: 0 auto;
}

.search-field {
  width: 100%;
  padding: var(--space-3) var(--space-4) var(--space-3) var(--space-12);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  font-size: var(--text-base);
  font-family: var(--font-family-base);
  transition: all 0.2s ease;
  background: var(--bg-primary);
}

.search-field:focus {
  outline: none;
  border-color: var(--cardiff-red);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.search-icon {
  position: absolute;
  left: var(--space-4);
  top: 50%;
  transform: translateY(-50%);
  font-size: var(--text-lg);
  color: var(--text-tertiary);
}

.filter-buttons {
  display: flex;
  justify-content: center;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.filter-btn {
  padding: var(--space-2) var(--space-4);
  border: 1px solid var(--cardiff-gray-300);
  background: var(--bg-primary);
  color: var(--text-secondary);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.filter-btn:hover {
  border-color: var(--cardiff-red);
  color: var(--cardiff-red);
}

.filter-btn.active {
  background: var(--cardiff-red);
  border-color: var(--cardiff-red);
  color: var(--text-inverse);
}

/* Loading state handled by skeleton components */

/* Devices Grid */
.devices-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--space-6);
  margin-bottom: var(--space-8);
}

.device-card {
  transition: transform 0.2s ease;
  overflow: hidden;
}

.device-card:hover {
  transform: translateY(-2px);
}

.device-image {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.device-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.device-card:hover .device-img {
  transform: scale(1.05);
}

.device-status {
  position: absolute;
  top: var(--space-3);
  right: var(--space-3);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-available {
  background: var(--color-success);
  color: var(--text-inverse);
}

.status-reserved {
  background: var(--color-warning);
  color: var(--text-inverse);
}

.status-maintenance {
  background: var(--color-error);
  color: var(--text-inverse);
}

.status-in_use {
  background: var(--cardiff-gray-600);
  color: var(--text-inverse);
}

.device-info {
  padding: var(--space-4);
}

.device-name {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.device-description {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0 0 var(--space-4) 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.device-actions {
  display: flex;
  gap: var(--space-2);
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: var(--space-12) var(--space-4);
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: var(--space-4);
  opacity: 0.5;
}

.empty-title {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.empty-text {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
}

/* Responsive Design */
@media (max-width: 768px) {
  .page-header {
    margin-bottom: var(--space-6);
    padding: 0 var(--space-2);
  }
  
  .page-title {
    font-size: var(--text-2xl);
  }
  
  .page-subtitle {
    font-size: var(--text-base);
  }
  
  .devices-grid {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
  
  .search-content {
    gap: var(--space-3);
  }
  
  .search-input {
    max-width: none;
  }
  
  .filter-buttons {
    gap: var(--space-1);
    justify-content: flex-start;
    overflow-x: auto;
    padding-bottom: var(--space-2);
  }
  
  .filter-btn {
    padding: var(--space-2) var(--space-3);
    font-size: var(--text-xs);
    white-space: nowrap;
    flex-shrink: 0;
  }
  
  .device-card {
    margin: 0 var(--space-2);
  }
}

@media (max-width: 480px) {
  .page-header {
    margin-bottom: var(--space-4);
    text-align: left;
  }
  
  .page-title {
    font-size: var(--text-xl);
  }
  
  .page-subtitle {
    font-size: var(--text-sm);
  }
  
  .search-field {
    padding: var(--space-3) var(--space-3) var(--space-3) var(--space-10);
    font-size: var(--text-sm);
  }
  
  .device-actions {
    flex-direction: column;
    gap: var(--space-2);
  }
  
  .device-info {
    padding: var(--space-3);
  }
  
  .device-name {
    font-size: var(--text-base);
  }
  
  .device-description {
    font-size: var(--text-xs);
  }
  
  .filter-btn {
    min-height: 44px; /* Touch target size */
    padding: var(--space-3) var(--space-4);
  }
}

/* Enhanced Reservation Modal */
.reservation-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--space-4);
}

.reservation-modal {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  max-width: 1000px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-6);
  border-bottom: 1px solid var(--cardiff-gray-200);
  background: var(--bg-secondary);
}

.modal-header h2 {
  margin: 0;
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  font-family: var(--font-family-heading);
}

.modal-content {
  flex: 1;
  overflow-y: auto;
  padding: 0;
}

/* Venue Requirements */
.venue-info {
  margin: var(--space-2) 0;
  padding: var(--space-2);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-sm);
  border-left: 3px solid var(--cardiff-red);
}

.venue-requirement {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.venue-text {
  font-weight: 500;
}

.venue-count {
  color: var(--text-tertiary);
  font-weight: 400;
}

/* Venue Indicator */
.venue-indicator {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  background: var(--cardiff-red);
  color: var(--text-inverse);
  padding: var(--space-1);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Real-time Availability */
.availability-info {
  margin: var(--space-2) 0;
}

.availability-indicator {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
}

.availability-dot {
  width: 8px;
  height: 8px;
  background: var(--color-success);
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.availability-text {
  color: var(--color-success);
  font-weight: 500;
}

.next-available {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
}

/* Enhanced Device Actions */
.device-actions {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.device-actions .base-button {
  flex: 1;
  min-width: 0;
}

/* Screen reader only content */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* Touch device improvements */
@media (hover: none) and (pointer: coarse) {
  .device-card {
    padding: var(--space-2);
  }
  
  .device-card:hover {
    transform: none; /* Disable hover effects on touch devices */
  }
  
  .filter-btn,
  .device-card {
    min-height: 44px;
  }
  
  .search-field {
    min-height: 44px;
    font-size: 16px; /* Prevent zoom on iOS */
  }
  
  .reservation-modal-overlay {
    padding: var(--space-2);
  }
  
  .modal-header {
    padding: var(--space-4);
  }
}

/* Responsive Modal */
@media (max-width: 768px) {
  .reservation-modal {
    max-width: none;
    width: 100%;
    height: 100vh;
    max-height: 100vh;
    border-radius: 0;
  }
  
  .modal-header {
    padding: var(--space-4);
  }
  
  .modal-header h2 {
    font-size: var(--text-lg);
  }
  
  .device-actions {
    flex-direction: column;
    gap: var(--space-3);
  }
  
  .device-actions .base-button {
    width: 100%;
    justify-content: center;
  }
  
  .venue-info {
    margin: var(--space-3) 0;
    padding: var(--space-3);
  }
  
  .venue-requirement {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
  }
  
  .availability-indicator {
    flex-wrap: wrap;
    gap: var(--space-1);
  }
}

@media (max-width: 480px) {
  .device-actions .base-button {
    font-size: var(--text-sm);
    padding: var(--space-3) var(--space-4);
    min-height: 44px; /* Touch target size */
  }
  
  .venue-requirement {
    font-size: var(--text-sm);
  }
  
  .availability-indicator {
    font-size: var(--text-sm);
  }
  
  .device-card {
    margin: 0;
  }
  
  .device-info {
    padding: var(--space-3);
  }
  
  .device-name {
    font-size: var(--text-base);
    line-height: 1.4;
  }
  
  .device-description {
    font-size: var(--text-sm);
    line-height: 1.5;
  }
  
  .venue-info {
    padding: var(--space-2);
    margin: var(--space-2) 0;
  }
  
  .availability-info {
    margin: var(--space-1) 0;
  }
}

/* Landscape orientation on mobile */
@media (max-width: 768px) and (orientation: landscape) {
  .reservation-modal {
    padding: var(--space-2);
  }
  
  .modal-header {
    padding: var(--space-3);
  }
  
  .device-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .device-actions .base-button {
    flex: 1;
    min-width: 120px;
  }
}

/* High DPI displays */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) {
  .device-image img {
    image-rendering: -webkit-optimize-contrast;
    image-rendering: crisp-edges;
  }
}

/* Reduced motion preferences */
@media (prefers-reduced-motion: reduce) {
  .device-card {
    transition: none;
  }
  
  .device-card:hover {
    transform: none;
  }
  
  .availability-dot {
    animation: none;
  }
  
  .reservation-modal {
    animation: none;
  }
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .device-status {
    border: 2px solid currentColor;
  }
  
  .venue-indicator {
    border: 2px solid var(--text-inverse);
  }
  
  .availability-dot {
    border: 2px solid var(--color-success);
  }
}
</style>
