<template>
  <div class="error-boundary">
    <!-- Connection Status Banner -->
    <Transition name="banner">
      <div v-if="showConnectionBanner" class="connection-banner" :class="connectionBannerClass">
        <div class="banner-content">
          <BaseIcon :name="connectionIcon" :size="20" class="banner-icon" />
          <div class="banner-text">
            <span class="banner-message">{{ connectionMessage }}</span>
            <span v-if="pendingSyncCount > 0" class="banner-detail">
              {{ pendingSyncCount }} operations pending sync
            </span>
          </div>
          <div class="banner-actions">
            <BaseButton
              v-if="canRetry"
              variant="ghost"
              size="xs"
              @click="retryConnection"
              :loading="retrying"
              class="banner-button"
            >
              Retry
            </BaseButton>
            <BaseButton
              variant="ghost"
              size="xs"
              @click="dismissBanner"
              class="banner-button"
              aria-label="Dismiss banner"
            >
              <BaseIcon name="x" :size="16" />
            </BaseButton>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Error Display -->
    <div v-if="error" class="error-display" :class="errorDisplayClass">
      <div class="error-content">
        <!-- Error Icon -->
        <div class="error-icon">
          <BaseIcon :name="errorIcon" :size="48" />
        </div>

        <!-- Error Message -->
        <div class="error-message">
          <h3 class="error-title">{{ errorTitle }}</h3>
          <p class="error-description">{{ errorDescription }}</p>
          
          <!-- Error Details (Expandable) -->
          <div v-if="showDetails" class="error-details">
            <BaseButton
              variant="ghost"
              size="sm"
              @click="toggleDetails"
              class="details-toggle"
            >
              <BaseIcon :name="detailsExpanded ? 'chevron-up' : 'chevron-down'" :size="16" />
              {{ detailsExpanded ? 'Hide' : 'Show' }} Details
            </BaseButton>
            
            <Transition name="details">
              <div v-if="detailsExpanded" class="details-content">
                <div class="detail-item">
                  <span class="detail-label">Error Type:</span>
                  <span class="detail-value">{{ error.apiError?.type || 'Unknown' }}</span>
                </div>
                <div v-if="error.apiError?.statusCode" class="detail-item">
                  <span class="detail-label">Status Code:</span>
                  <span class="detail-value">{{ error.apiError.statusCode }}</span>
                </div>
                <div v-if="error.apiError?.requestId" class="detail-item">
                  <span class="detail-label">Request ID:</span>
                  <span class="detail-value">{{ error.apiError.requestId }}</span>
                </div>
                <div v-if="error.apiError?.timestamp" class="detail-item">
                  <span class="detail-label">Timestamp:</span>
                  <span class="detail-value">{{ formatTimestamp(error.apiError.timestamp) }}</span>
                </div>
                <div v-if="error.apiError?.details" class="detail-item">
                  <span class="detail-label">Details:</span>
                  <span class="detail-value">{{ error.apiError.details }}</span>
                </div>
              </div>
            </Transition>
          </div>
        </div>

        <!-- Error Actions -->
        <div class="error-actions">
          <BaseButton
            v-if="canRetry"
            variant="primary"
            @click="handleRetry"
            :loading="retrying"
            :disabled="retrying"
          >
            {{ retryButtonText }}
          </BaseButton>
          
          <BaseButton
            v-if="showReportButton"
            variant="outline"
            @click="reportError"
            :disabled="reporting"
          >
            {{ reporting ? 'Reporting...' : 'Report Issue' }}
          </BaseButton>
          
          <BaseButton
            v-if="showRefreshButton"
            variant="outline"
            @click="refreshPage"
          >
            Refresh Page
          </BaseButton>
          
          <BaseButton
            v-if="showGoBackButton"
            variant="ghost"
            @click="goBack"
          >
            Go Back
          </BaseButton>
        </div>

        <!-- Offline Help -->
        <div v-if="isOfflineError" class="offline-help">
          <h4 class="offline-help-title">Working Offline</h4>
          <ul class="offline-help-list">
            <li>Your changes will be saved and synced when connection is restored</li>
            <li>Some features may be limited while offline</li>
            <li>Check your internet connection and try again</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- Slot for content -->
    <slot v-if="!error" />
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useApi } from '@/composables/useApi'
import { useOfflineSync } from '@/composables/useOfflineSync'
import { useToast } from '@/composables/useToast'
import BaseButton from './BaseButton.vue'
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'ErrorBoundary',
  components: {
    BaseButton,
    BaseIcon
  },
  props: {
    error: {
      type: [Error, Object],
      default: null
    },
    showDetails: {
      type: Boolean,
      default: true
    },
    showReportButton: {
      type: Boolean,
      default: true
    },
    showRefreshButton: {
      type: Boolean,
      default: true
    },
    showGoBackButton: {
      type: Boolean,
      default: true
    },
    onRetry: {
      type: Function,
      default: null
    },
    onReport: {
      type: Function,
      default: null
    }
  },
  emits: ['retry', 'report', 'dismiss'],
  setup(props, { emit }) {
    const router = useRouter()
    const { isOnline } = useApi()
    const { hasPendingSync, getSyncStatus } = useOfflineSync()
    const { showToast } = useToast()

    // State
    const detailsExpanded = ref(false)
    const retrying = ref(false)
    const reporting = ref(false)
    const showConnectionBanner = ref(false)
    const bannerDismissed = ref(false)
    const lastConnectionState = ref(isOnline.value)

    // Computed properties
    const isOfflineError = computed(() => {
      return !isOnline.value || props.error?.apiError?.type === 'network'
    })

    const errorIcon = computed(() => {
      if (!props.error) return 'alert-circle'
      
      const errorType = props.error.apiError?.type
      const iconMap = {
        'network': 'wifi-off',
        'timeout': 'clock',
        'authentication': 'lock',
        'authorization': 'shield-off',
        'validation': 'alert-triangle',
        'not_found': 'search',
        'conflict': 'alert-octagon',
        'rate_limit': 'zap-off',
        'server': 'server-off'
      }
      
      return iconMap[errorType] || 'alert-circle'
    })

    const errorTitle = computed(() => {
      if (!props.error) return ''
      
      const errorType = props.error.apiError?.type
      const titleMap = {
        'network': 'Connection Problem',
        'timeout': 'Request Timeout',
        'authentication': 'Authentication Required',
        'authorization': 'Access Denied',
        'validation': 'Invalid Data',
        'not_found': 'Not Found',
        'conflict': 'Conflict Detected',
        'rate_limit': 'Too Many Requests',
        'server': 'Server Error'
      }
      
      return titleMap[errorType] || 'Something Went Wrong'
    })

    const errorDescription = computed(() => {
      if (!props.error) return ''
      
      return props.error.apiError?.message || props.error.message || 'An unexpected error occurred'
    })

    const errorDisplayClass = computed(() => {
      const errorType = props.error?.apiError?.type
      return {
        'error-network': errorType === 'network',
        'error-auth': errorType === 'authentication' || errorType === 'authorization',
        'error-validation': errorType === 'validation',
        'error-server': errorType === 'server',
        'error-offline': isOfflineError.value
      }
    })

    const canRetry = computed(() => {
      if (!props.error) return false
      return props.error.apiError?.retry === true || props.onRetry
    })

    const retryButtonText = computed(() => {
      if (isOfflineError.value) return 'Try Again'
      return 'Retry'
    })

    const connectionIcon = computed(() => {
      if (isOnline.value) return 'wifi'
      return 'wifi-off'
    })

    const connectionMessage = computed(() => {
      if (isOnline.value) {
        return 'Connection restored'
      }
      return 'You are offline'
    })

    const connectionBannerClass = computed(() => {
      return {
        'banner-online': isOnline.value,
        'banner-offline': !isOnline.value
      }
    })

    const pendingSyncCount = computed(() => {
      const status = getSyncStatus()
      return status.pendingOperations || 0
    })

    // Methods
    const toggleDetails = () => {
      detailsExpanded.value = !detailsExpanded.value
    }

    const handleRetry = async () => {
      retrying.value = true
      
      try {
        if (props.onRetry) {
          await props.onRetry()
        }
        emit('retry')
      } catch (error) {
        console.error('Retry failed:', error)
        showToast('Retry failed. Please try again.', 'error')
      } finally {
        retrying.value = false
      }
    }

    const reportError = async () => {
      reporting.value = true
      
      try {
        const errorReport = {
          error: props.error?.message || 'Unknown error',
          type: props.error?.apiError?.type || 'unknown',
          statusCode: props.error?.apiError?.statusCode,
          requestId: props.error?.apiError?.requestId,
          timestamp: new Date().toISOString(),
          url: window.location.href,
          userAgent: navigator.userAgent
        }

        if (props.onReport) {
          await props.onReport(errorReport)
        } else {
          // Default error reporting
          console.log('Error report:', errorReport)
          showToast('Error report submitted. Thank you for your feedback.', 'success')
        }
        
        emit('report', errorReport)
      } catch (error) {
        console.error('Error reporting failed:', error)
        showToast('Failed to submit error report', 'error')
      } finally {
        reporting.value = false
      }
    }

    const refreshPage = () => {
      window.location.reload()
    }

    const goBack = () => {
      if (window.history.length > 1) {
        router.go(-1)
      } else {
        router.push('/')
      }
    }

    const retryConnection = async () => {
      retrying.value = true
      
      try {
        // Try to make a simple request to test connectivity
        const response = await fetch('/api/health/', { 
          method: 'GET',
          cache: 'no-cache'
        })
        
        if (response.ok) {
          showToast('Connection restored', 'success')
          dismissBanner()
        } else {
          throw new Error('Health check failed')
        }
      } catch (error) {
        showToast('Still unable to connect. Please check your internet connection.', 'error')
      } finally {
        retrying.value = false
      }
    }

    const dismissBanner = () => {
      showConnectionBanner.value = false
      bannerDismissed.value = true
      emit('dismiss')
    }

    const formatTimestamp = (timestamp) => {
      try {
        return new Date(timestamp).toLocaleString()
      } catch (error) {
        return timestamp
      }
    }

    // Watch for connection state changes
    watch(isOnline, (newValue, oldValue) => {
      if (oldValue !== undefined && newValue !== oldValue) {
        lastConnectionState.value = oldValue
        
        if (!bannerDismissed.value) {
          showConnectionBanner.value = true
          
          // Auto-dismiss success banner after 3 seconds
          if (newValue) {
            setTimeout(() => {
              if (showConnectionBanner.value && isOnline.value) {
                dismissBanner()
              }
            }, 3000)
          }
        }
      }
    })

    // Watch for pending sync changes
    watch(hasPendingSync, (newValue) => {
      if (newValue && !isOnline.value && !bannerDismissed.value) {
        showConnectionBanner.value = true
      }
    })

    // Reset banner dismissal when error changes
    watch(() => props.error, () => {
      bannerDismissed.value = false
    })

    onMounted(() => {
      // Show banner if offline on mount
      if (!isOnline.value) {
        showConnectionBanner.value = true
      }
    })

    return {
      // State
      detailsExpanded,
      retrying,
      reporting,
      showConnectionBanner,
      
      // Computed
      isOfflineError,
      errorIcon,
      errorTitle,
      errorDescription,
      errorDisplayClass,
      canRetry,
      retryButtonText,
      connectionIcon,
      connectionMessage,
      connectionBannerClass,
      pendingSyncCount,
      
      // Methods
      toggleDetails,
      handleRetry,
      reportError,
      refreshPage,
      goBack,
      retryConnection,
      dismissBanner,
      formatTimestamp
    }
  }
}
</script>

<style scoped>
.error-boundary {
  position: relative;
}

/* Connection Banner */
.connection-banner {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  padding: var(--space-3) var(--space-4);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.banner-online {
  background: rgba(16, 185, 129, 0.9);
  color: white;
}

.banner-offline {
  background: rgba(245, 158, 11, 0.9);
  color: white;
}

.banner-content {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  max-width: 1200px;
  margin: 0 auto;
}

.banner-icon {
  flex-shrink: 0;
}

.banner-text {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.banner-message {
  font-weight: 500;
  font-size: var(--text-sm);
}

.banner-detail {
  font-size: var(--text-xs);
  opacity: 0.9;
}

.banner-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.banner-button {
  color: white;
  border-color: rgba(255, 255, 255, 0.3);
}

.banner-button:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.5);
}

/* Error Display */
.error-display {
  padding: var(--space-8) var(--space-4);
  text-align: center;
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.error-content {
  max-width: 500px;
  width: 100%;
}

.error-icon {
  margin-bottom: var(--space-6);
  color: var(--color-error);
}

.error-network .error-icon {
  color: var(--color-warning);
}

.error-auth .error-icon {
  color: var(--cardiff-red);
}

.error-validation .error-icon {
  color: var(--color-warning);
}

.error-message {
  margin-bottom: var(--space-6);
}

.error-title {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
  font-family: var(--font-family-heading);
}

.error-description {
  font-size: var(--text-base);
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

/* Error Details */
.error-details {
  margin-top: var(--space-4);
  text-align: left;
}

.details-toggle {
  margin-bottom: var(--space-3);
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.details-content {
  background: var(--cardiff-gray-50);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  padding: var(--space-4);
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--space-3);
  margin-bottom: var(--space-2);
  font-size: var(--text-sm);
}

.detail-item:last-child {
  margin-bottom: 0;
}

.detail-label {
  font-weight: 500;
  color: var(--text-secondary);
  flex-shrink: 0;
}

.detail-value {
  color: var(--text-primary);
  word-break: break-all;
  text-align: right;
}

/* Error Actions */
.error-actions {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  align-items: center;
}

@media (min-width: 480px) {
  .error-actions {
    flex-direction: row;
    justify-content: center;
  }
}

/* Offline Help */
.offline-help {
  margin-top: var(--space-6);
  padding: var(--space-4);
  background: var(--cardiff-gray-50);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  text-align: left;
}

.offline-help-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
}

.offline-help-list {
  margin: 0;
  padding-left: var(--space-5);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  line-height: 1.6;
}

.offline-help-list li {
  margin-bottom: var(--space-2);
}

.offline-help-list li:last-child {
  margin-bottom: 0;
}

/* Animations */
.banner-enter-active,
.banner-leave-active {
  transition: all 0.3s ease;
}

.banner-enter-from,
.banner-leave-to {
  opacity: 0;
  transform: translateY(-100%);
}

.details-enter-active,
.details-leave-active {
  transition: all 0.3s ease;
}

.details-enter-from,
.details-leave-to {
  opacity: 0;
  max-height: 0;
  padding-top: 0;
  padding-bottom: 0;
}

.details-enter-to,
.details-leave-from {
  opacity: 1;
  max-height: 300px;
}

/* Responsive */
@media (max-width: 768px) {
  .banner-content {
    padding: 0 var(--space-2);
  }
  
  .banner-text {
    min-width: 0;
  }
  
  .banner-message {
    font-size: var(--text-xs);
  }
  
  .banner-detail {
    font-size: 10px;
  }
  
  .error-display {
    padding: var(--space-6) var(--space-2);
    min-height: 300px;
  }
  
  .error-title {
    font-size: var(--text-xl);
  }
  
  .error-description {
    font-size: var(--text-sm);
  }
  
  .detail-item {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
  }
  
  .detail-value {
    text-align: left;
  }
}

@media (max-width: 480px) {
  .banner-actions {
    display: none; /* Hide actions on very small screens */
  }
  
  .error-actions {
    gap: var(--space-2);
  }
  
  .offline-help {
    padding: var(--space-3);
  }
  
  .offline-help-title {
    font-size: var(--text-base);
  }
  
  .offline-help-list {
    font-size: var(--text-xs);
    padding-left: var(--space-4);
  }
}
</style>