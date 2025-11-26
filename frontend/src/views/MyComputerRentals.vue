<template>
  <div class="my-computer-rentals">
    <div class="page-header">
      <h1>My Computer Rentals</h1>
      <p>Manage your computer rental applications and active rentals</p>
    </div>

    <!-- Quick Stats -->
    <div class="stats-grid">
      <BaseCard class="stat-card">
        <div class="stat-content">
          <div class="stat-icon active">
            <BaseIcon name="package" :size="24" />
          </div>
          <div class="stat-details">
            <div class="stat-value">{{ stats.active }}</div>
            <div class="stat-label">Active Rentals</div>
          </div>
        </div>
      </BaseCard>

      <BaseCard class="stat-card">
        <div class="stat-content">
          <div class="stat-icon pending">
            <BaseIcon name="clock" :size="24" />
          </div>
          <div class="stat-details">
            <div class="stat-value">{{ stats.pending }}</div>
            <div class="stat-label">Pending Approval</div>
          </div>
        </div>
      </BaseCard>

      <BaseCard class="stat-card">
        <div class="stat-content">
          <div class="stat-icon overdue">
            <BaseIcon name="alert-circle" :size="24" />
          </div>
          <div class="stat-details">
            <div class="stat-value">{{ stats.overdue }}</div>
            <div class="stat-label">Overdue</div>
          </div>
        </div>
      </BaseCard>

      <BaseCard class="stat-card">
        <div class="stat-content">
          <div class="stat-icon total">
            <BaseIcon name="list" :size="24" />
          </div>
          <div class="stat-details">
            <div class="stat-value">{{ stats.total }}</div>
            <div class="stat-label">Total Rentals</div>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- Filters and Actions -->
    <div class="controls-section">
      <div class="filters">
        <BaseSelect
          v-model="filters.status"
          placeholder="Filter by status"
          :options="statusOptions"
          @change="applyFilters"
        />
        <BaseSelect
          v-model="filters.computerType"
          placeholder="Filter by computer type"
          :options="computerTypeOptions"
          @change="applyFilters"
        />
        <BaseInput
          v-model="filters.search"
          placeholder="Search rentals..."
          @input="debouncedSearch"
        >
          <template #prefix>
            <BaseIcon name="search" :size="16" />
          </template>
        </BaseInput>
      </div>
      <div class="actions">
        <BaseButton
          variant="primary"
          @click="$router.push('/computer-reservations/new')"
        >
          <BaseIcon name="plus" :size="16" />
          New Rental
        </BaseButton>
        <BaseButton
          variant="outline"
          @click="refreshRentals"
          :loading="isLoading"
        >
          <BaseIcon name="refresh" :size="16" />
          Refresh
        </BaseButton>
      </div>
    </div>

    <!-- Rentals List -->
    <div class="rentals-section">
      <div v-if="isLoading && rentals.length === 0" class="loading-state">
        <BaseIcon name="loading" :size="48" class="loading-icon" />
        <p>Loading your rentals...</p>
      </div>

      <div v-else-if="filteredRentals.length === 0" class="empty-state">
        <BaseIcon name="package" :size="64" />
        <h3>No rentals found</h3>
        <p v-if="hasActiveFilters">Try adjusting your filters or search terms.</p>
        <p v-else>You haven't made any computer rental requests yet.</p>
        <BaseButton
          v-if="!hasActiveFilters"
          variant="primary"
          @click="$router.push('/computer-reservations/new')"
        >
          Create Your First Rental
        </BaseButton>
      </div>

      <div v-else class="rentals-grid">
        <RentalCard
          v-for="rental in filteredRentals"
          :key="rental.id"
          :rental="rental"
          @view-details="viewRentalDetails"
          @extend-rental="extendRental"
          @cancel-rental="cancelRental"
          @return-rental="openReturnModal"
          @download-receipt="downloadReceipt"
        />
      </div>

      <!-- Load More -->
      <div v-if="hasMoreRentals" class="load-more-section">
        <BaseButton
          variant="outline"
          @click="loadMoreRentals"
          :loading="isLoadingMore"
        >
          Load More Rentals
        </BaseButton>
      </div>
    </div>

    <!-- Rental Details Modal -->
    <RentalDetailsModal
      v-if="selectedRental"
      :rental="selectedRental"
      :visible="showDetailsModal"
      @close="closeDetailsModal"
      @extend-rental="extendRental"
      @cancel-rental="cancelRental"
      @return-rental="openReturnModal"
      @download-receipt="downloadReceipt"
    />

    <!-- Extension Modal -->
    <RentalExtensionModal
      v-if="extensionRental"
      :rental="extensionRental"
      :visible="showExtensionModal"
      @close="closeExtensionModal"
      @confirm="confirmExtension"
    />

    <!-- Cancellation Modal -->
    <RentalCancellationModal
      v-if="cancellationRental"
      :rental="cancellationRental"
      :visible="showCancellationModal"
      @close="closeCancellationModal"
      @confirm="confirmCancellation"
    />

    <!-- Return Modal -->
    <RentalReturnModal
      v-if="returnRental"
      :rental="returnRental"
      :visible="showReturnModal"
      @close="closeReturnModal"
      @confirm="confirmReturn"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import RentalCard from '@/components/rentals/RentalCard.vue'
import RentalDetailsModal from '@/components/rentals/RentalDetailsModal.vue'
import RentalExtensionModal from '@/components/rentals/RentalExtensionModal.vue'
import RentalCancellationModal from '@/components/rentals/RentalCancellationModal.vue'
import RentalReturnModal from '@/components/rentals/RentalReturnModal.vue'
import { computerRentalAPI } from '@/api/computerRentals'
import { useToast } from '@/composables/useToast'
import { useLoadingState } from '@/composables/useLoadingState'
import { debounce } from '@/utils/debounce'

export default {
  name: 'MyComputerRentals',
  components: {
    BaseCard,
    BaseButton,
    BaseIcon,
    BaseSelect,
    BaseInput,
    RentalCard,
    RentalDetailsModal,
    RentalExtensionModal,
    RentalCancellationModal,
    RentalReturnModal
  },
  setup() {
    const router = useRouter()
    const { showToast } = useToast()
    const { isLoading, withLoading } = useLoadingState()

    // Data
    const rentals = ref([])
    const isLoadingMore = ref(false)
    const hasMoreRentals = ref(false)
    const currentPage = ref(1)
    const pageSize = ref(12)

    // Filters
    const filters = ref({
      status: '',
      computerType: '',
      search: ''
    })

    // Modals
    const selectedRental = ref(null)
    const showDetailsModal = ref(false)
    const extensionRental = ref(null)
    const showExtensionModal = ref(false)
    const cancellationRental = ref(null)
    const showCancellationModal = ref(false)
    const returnRental = ref(null)
    const showReturnModal = ref(false)

    // Options
    const statusOptions = computed(() => [
      { label: 'All Statuses', value: '' },
      ...computerRentalAPI.getStatusOptions().map(status => ({
        label: status.name,
        value: status.key
      }))
    ])

    const computerTypeOptions = computed(() => [
      { label: 'All Types', value: '' },
      ...computerRentalAPI.getComputerTypes().map(type => ({
        label: type.name,
        value: type.key
      }))
    ])

    // Computed
    const stats = computed(() => {
      const statusCounts = rentals.value.reduce((acc, rental) => {
        acc[rental.status] = (acc[rental.status] || 0) + 1
        return acc
      }, {})

      return {
        active: (statusCounts.active || 0),
        pending: (statusCounts.pending || 0) + (statusCounts.approved || 0),
        overdue: statusCounts.overdue || 0,
        total: rentals.value.length
      }
    })

    const filteredRentals = computed(() => {
      let filtered = [...rentals.value]

      // Status filter
      if (filters.value.status) {
        filtered = filtered.filter(rental => rental.status === filters.value.status)
      }

      // Computer type filter
      if (filters.value.computerType) {
        filtered = filtered.filter(rental => rental.computer_type === filters.value.computerType)
      }

      // Search filter
      if (filters.value.search) {
        const searchTerm = filters.value.search.toLowerCase()
        filtered = filtered.filter(rental =>
          rental.computer_type.toLowerCase().includes(searchTerm) ||
          rental.purpose.toLowerCase().includes(searchTerm) ||
          rental.id.toLowerCase().includes(searchTerm)
        )
      }

      // Sort by creation date (newest first)
      return filtered.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    })

    const hasActiveFilters = computed(() => {
      return filters.value.status || filters.value.computerType || filters.value.search
    })

    // Methods
    const loadRentals = async (page = 1, append = false) => {
      try {
        const response = await computerRentalAPI.getUserRentals({
          page,
          page_size: pageSize.value
        })

        if (append) {
          rentals.value.push(...response.data.results)
        } else {
          rentals.value = response.data.results
        }

        hasMoreRentals.value = !!response.data.next
        currentPage.value = page
      } catch (error) {
        console.error('Error loading rentals:', error)
        showToast({
          title: 'Loading Error',
          message: 'Failed to load your rentals. Please try again.',
          type: 'error'
        })
      }
    }

    const refreshRentals = async () => {
      await withLoading(() => loadRentals(1, false))
    }

    const loadMoreRentals = async () => {
      isLoadingMore.value = true
      try {
        await loadRentals(currentPage.value + 1, true)
      } finally {
        isLoadingMore.value = false
      }
    }

    const applyFilters = () => {
      // Filters are applied via computed property
      // This method can be used for additional filter logic if needed
    }

    const debouncedSearch = debounce(() => {
      applyFilters()
    }, 300)

    // Modal methods
    const viewRentalDetails = (rental) => {
      selectedRental.value = rental
      showDetailsModal.value = true
    }

    const closeDetailsModal = () => {
      showDetailsModal.value = false
      selectedRental.value = null
    }

    const extendRental = (rental) => {
      extensionRental.value = rental
      showExtensionModal.value = true
    }

    const closeExtensionModal = () => {
      showExtensionModal.value = false
      extensionRental.value = null
    }

    const confirmExtension = async (extensionData) => {
      try {
        await withLoading(async () => {
          await computerRentalAPI.extendRental(extensionRental.value.id, extensionData)
          
          showToast({
            title: 'Extension Requested',
            message: 'Your rental extension request has been submitted for approval.',
            type: 'success'
          })

          closeExtensionModal()
          await refreshRentals()
        })
      } catch (error) {
        console.error('Error extending rental:', error)
        showToast({
          title: 'Extension Failed',
          message: error.response?.data?.message || 'Failed to extend rental. Please try again.',
          type: 'error'
        })
      }
    }

    const cancelRental = (rental) => {
      cancellationRental.value = rental
      showCancellationModal.value = true
    }

    const closeCancellationModal = () => {
      showCancellationModal.value = false
      cancellationRental.value = null
    }

    const confirmCancellation = async (cancellationData) => {
      try {
        await withLoading(async () => {
          await computerRentalAPI.cancel(cancellationRental.value.id, cancellationData.reason)
          
          showToast({
            title: 'Rental Cancelled',
            message: 'Your rental has been cancelled successfully.',
            type: 'success'
          })

          closeCancellationModal()
          await refreshRentals()
        })
      } catch (error) {
        console.error('Error cancelling rental:', error)
        showToast({
          title: 'Cancellation Failed',
          message: error.response?.data?.message || 'Failed to cancel rental. Please try again.',
          type: 'error'
        })
      }
    }

    const openReturnModal = (rental) => {
      returnRental.value = rental
      showReturnModal.value = true
    }

    const closeReturnModal = () => {
      showReturnModal.value = false
      returnRental.value = null
    }

    const confirmReturn = async (returnData) => {
      try {
        await withLoading(async () => {
          await computerRentalAPI.returnRental(returnRental.value.id, returnData)
          
          showToast({
            title: 'Return Processed',
            message: 'Your rental return has been processed successfully.',
            type: 'success'
          })

          closeReturnModal()
          await refreshRentals()
        })
      } catch (error) {
        console.error('Error returning rental:', error)
        showToast({
          title: 'Return Failed',
          message: error.response?.data?.message || 'Failed to process return. Please try again.',
          type: 'error'
        })
      }
    }

    const downloadReceipt = async (rental) => {
      try {
        await withLoading(async () => {
          const response = await computerRentalAPI.downloadReceipt(rental.id)
          
          // Create download link
          const url = window.URL.createObjectURL(new Blob([response.data]))
          const link = document.createElement('a')
          link.href = url
          link.setAttribute('download', `rental-receipt-${rental.id}.pdf`)
          document.body.appendChild(link)
          link.click()
          link.remove()
          window.URL.revokeObjectURL(url)

          showToast({
            title: 'Receipt Downloaded',
            message: 'Your rental receipt has been downloaded successfully.',
            type: 'success'
          })
        })
      } catch (error) {
        console.error('Error downloading receipt:', error)
        showToast({
          title: 'Download Failed',
          message: 'Failed to download receipt. Please try again.',
          type: 'error'
        })
      }
    }

    // Lifecycle
    onMounted(() => {
      refreshRentals()
    })

    return {
      // Data
      rentals,
      isLoading,
      isLoadingMore,
      hasMoreRentals,
      filters,
      
      // Modals
      selectedRental,
      showDetailsModal,
      extensionRental,
      showExtensionModal,
      cancellationRental,
      showCancellationModal,
      returnRental,
      showReturnModal,
      
      // Options
      statusOptions,
      computerTypeOptions,
      
      // Computed
      stats,
      filteredRentals,
      hasActiveFilters,
      
      // Methods
      refreshRentals,
      loadMoreRentals,
      applyFilters,
      debouncedSearch,
      viewRentalDetails,
      closeDetailsModal,
      extendRental,
      closeExtensionModal,
      confirmExtension,
      cancelRental,
      closeCancellationModal,
      confirmCancellation,
      returnRental,
      openReturnModal,
      closeReturnModal,
      confirmReturn,
      downloadReceipt
    }
  }
}
</script>

<style scoped>
.my-computer-rentals {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--space-6);
}

.page-header {
  text-align: center;
  margin-bottom: var(--space-8);
}

.page-header h1 {
  color: var(--cardiff-red);
  font-family: var(--font-family-heading);
  font-size: var(--text-4xl);
  margin-bottom: var(--space-2);
}

.page-header p {
  color: var(--cardiff-gray-600);
  font-size: var(--text-lg);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-8);
}

.stat-card {
  padding: var(--space-4);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.active {
  background: var(--color-success);
}

.stat-icon.pending {
  background: var(--color-warning);
}

.stat-icon.overdue {
  background: var(--color-error);
}

.stat-icon.total {
  background: var(--cardiff-red);
}

.stat-details {
  flex: 1;
}

.stat-value {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--cardiff-gray-800);
  line-height: 1;
}

.stat-label {
  font-size: var(--text-sm);
  color: var(--cardiff-gray-600);
  margin-top: var(--space-1);
}

.controls-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-6);
  padding: var(--space-4);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-lg);
}

.filters {
  display: flex;
  gap: var(--space-3);
  flex: 1;
}

.actions {
  display: flex;
  gap: var(--space-2);
}

.rentals-section {
  min-height: 400px;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-12);
  text-align: center;
}

.loading-icon {
  color: var(--cardiff-red);
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.empty-state h3 {
  color: var(--cardiff-gray-700);
  margin: var(--space-4) 0 var(--space-2);
}

.empty-state p {
  color: var(--cardiff-gray-500);
  margin-bottom: var(--space-4);
}

.rentals-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: var(--space-6);
}

.load-more-section {
  display: flex;
  justify-content: center;
  margin-top: var(--space-8);
}

/* Responsive design */
@media (max-width: 768px) {
  .my-computer-rentals {
    padding: var(--space-4);
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-3);
  }

  .controls-section {
    flex-direction: column;
    align-items: stretch;
  }

  .filters {
    flex-direction: column;
  }

  .actions {
    justify-content: center;
  }

  .rentals-grid {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .stat-card {
    border-width: 2px;
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .loading-icon {
    animation: none;
  }
}
</style>