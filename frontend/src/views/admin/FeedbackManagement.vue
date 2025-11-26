<template>
  <div class="feedback-management">
    <!-- Page Header -->
    <div class="page-header">
      <h1 class="page-title">Feedback Management</h1>
      <p class="page-subtitle">
        Manage user feedback and equipment issue reports
      </p>
    </div>

    <!-- Filters and Actions -->
    <div class="filters-section">
      <BaseCard class="filters-card">
        <div class="filters-content">
          <div class="filter-group">
            <label class="filter-label">Status</label>
            <select v-model="filters.status" class="filter-select" @change="applyFilters">
              <option value="">All Status</option>
              <option value="unread">Unread</option>
              <option value="read">Read</option>
            </select>
          </div>
          
          <div class="filter-group">
            <label class="filter-label">Type</label>
            <select v-model="filters.type" class="filter-select" @change="applyFilters">
              <option value="">All Types</option>
              <option value="equipment_issue">Equipment Issue</option>
              <option value="booking_problem">Booking Problem</option>
              <option value="technical_support">Technical Support</option>
              <option value="general_feedback">General Feedback</option>
              <option value="feature_request">Feature Request</option>
              <option value="complaint">Complaint</option>
              <option value="compliment">Compliment</option>
            </select>
          </div>
          
          <div class="filter-group">
            <label class="filter-label">Search</label>
            <input 
              v-model="filters.search" 
              type="text" 
              class="filter-input"
              placeholder="Search feedback..."
              @input="debounceSearch"
            />
          </div>
          
          <div class="filter-actions">
            <BaseButton variant="ghost" @click="clearFilters">
              Clear Filters
            </BaseButton>
            <BaseButton 
              variant="primary" 
              @click="markAllAsRead"
              :disabled="!hasUnreadFeedback"
            >
              Mark All Read
            </BaseButton>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- Feedback List -->
    <div class="feedback-section">
      <BaseCard>
        <template #header>
          <div class="section-header">
            <h2 class="section-title">
              Feedback Items ({{ totalCount }})
            </h2>
            <div class="unread-indicator" v-if="unreadCount > 0">
              <BaseIcon name="message-circle" :size="16" />
              {{ unreadCount }} unread
            </div>
          </div>
        </template>
        
        <!-- Loading State -->
        <div v-if="loading" class="loading-state">
          <div v-for="n in 5" :key="n" class="feedback-skeleton">
            <div class="skeleton-header">
              <div class="skeleton-line skeleton-title"></div>
              <div class="skeleton-badge"></div>
            </div>
            <div class="skeleton-line skeleton-text"></div>
            <div class="skeleton-line skeleton-meta"></div>
          </div>
        </div>
        
        <!-- Feedback List -->
        <div v-else-if="feedback.length > 0" class="feedback-list">
          <div 
            v-for="item in feedback" 
            :key="item.id"
            :class="['feedback-item', { 'unread': !item.is_read }]"
          >
            <div class="feedback-header">
              <div class="feedback-info">
                <h3 class="feedback-subject">{{ item.subject }}</h3>
                <div class="feedback-meta">
                  <span class="feedback-user">{{ item.user_name }}</span>
                  <span class="feedback-separator">•</span>
                  <span class="feedback-type">{{ item.feedback_type_display }}</span>
                  <span class="feedback-separator">•</span>
                  <span class="feedback-date">{{ formatDate(item.created_at) }}</span>
                  <span v-if="item.device_name" class="feedback-separator">•</span>
                  <span v-if="item.device_name" class="feedback-device">{{ item.device_name }}</span>
                </div>
              </div>
              
              <div class="feedback-actions">
                <div class="status-badge" :class="{ 'read': item.is_read, 'unread': !item.is_read }">
                  {{ item.is_read ? 'Read' : 'Unread' }}
                </div>
                
                <BaseButton
                  v-if="!item.is_read"
                  variant="ghost"
                  size="sm"
                  @click="markAsRead(item)"
                  class="action-button"
                >
                  <BaseIcon name="check" :size="14" />
                  Mark Read
                </BaseButton>
                
                <BaseButton
                  v-else
                  variant="ghost"
                  size="sm"
                  @click="markAsUnread(item)"
                  class="action-button"
                >
                  <BaseIcon name="x" :size="14" />
                  Mark Unread
                </BaseButton>
                
                <BaseButton
                  variant="ghost"
                  size="sm"
                  @click="toggleExpanded(item.id)"
                  class="action-button"
                >
                  <BaseIcon :name="expandedItems.has(item.id) ? 'chevron-up' : 'chevron-down'" :size="14" />
                </BaseButton>
              </div>
            </div>
            
            <div class="feedback-message">
              {{ item.message }}
            </div>
            
            <!-- Expanded Details -->
            <div v-if="expandedItems.has(item.id)" class="feedback-details">
              <div class="details-grid">
                <div class="detail-item">
                  <label class="detail-label">User Email:</label>
                  <span class="detail-value">{{ item.user_email }}</span>
                </div>
                <div class="detail-item" v-if="item.user_department">
                  <label class="detail-label">Department:</label>
                  <span class="detail-value">{{ item.user_department }}</span>
                </div>
                <div class="detail-item" v-if="item.read_by_name">
                  <label class="detail-label">Read by:</label>
                  <span class="detail-value">{{ item.read_by_name }} on {{ formatDate(item.read_at) }}</span>
                </div>
              </div>
              
              <!-- Response Section -->
              <div class="response-section">
                <div v-if="item.response" class="existing-response">
                  <h4 class="response-title">Response:</h4>
                  <p class="response-text">{{ item.response }}</p>
                  <div class="response-meta">
                    Responded by {{ item.responded_by_name }} on {{ formatDate(item.responded_at) }}
                  </div>
                </div>
                
                <div v-else class="response-form">
                  <h4 class="response-title">Add Response:</h4>
                  <textarea 
                    v-model="responseTexts[item.id]" 
                    class="response-textarea"
                    placeholder="Type your response here..."
                    rows="3"
                  ></textarea>
                  <div class="response-actions">
                    <BaseButton
                      variant="primary"
                      size="sm"
                      @click="submitResponse(item)"
                      :disabled="!responseTexts[item.id]?.trim()"
                      :loading="submittingResponse === item.id"
                    >
                      Send Response
                    </BaseButton>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Empty State -->
        <div v-else class="empty-state">
          <BaseIcon name="message-circle" :size="48" class="empty-icon" />
          <h3 class="empty-title">No feedback found</h3>
          <p class="empty-description">
            No feedback matches your current filters.
          </p>
        </div>
        
        <!-- Pagination -->
        <div v-if="totalPages > 1" class="pagination-section">
          <BasePagination
            :current-page="currentPage"
            :total-pages="totalPages"
            :total-items="totalCount"
            @page-change="handlePageChange"
          />
        </div>
      </BaseCard>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import { useToast } from '@/composables/useToast'
import { useFeedbackService } from '@/api/services/feedbackService'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BasePagination from '@/components/ui/BasePagination.vue'

export default {
  name: 'FeedbackManagement',
  components: {
    BaseButton,
    BaseCard,
    BaseIcon,
    BasePagination
  },
  setup() {
    const router = useRouter()
    const { user } = useAuth()
    const { showToast } = useToast()
    const feedbackService = useFeedbackService()
    
    // Check if user is staff
    if (!user.value?.is_staff) {
      router.push('/dashboard')
      return
    }
    
    // State
    const feedback = ref([])
    const loading = ref(false)
    const currentPage = ref(1)
    const totalPages = ref(1)
    const totalCount = ref(0)
    const unreadCount = ref(0)
    const expandedItems = ref(new Set())
    const responseTexts = ref({})
    const submittingResponse = ref(null)
    
    const filters = reactive({
      status: '',
      type: '',
      search: ''
    })
    
    let searchTimeout = null
    
    // Computed
    const hasUnreadFeedback = computed(() => {
      return feedback.value.some(item => !item.is_read)
    })
    
    // Methods
    const fetchFeedback = async (page = 1) => {
      loading.value = true
      try {
        const params = {
          page,
          page_size: 20
        }
        
        // Apply filters
        if (filters.status === 'read') {
          params.is_read = true
        } else if (filters.status === 'unread') {
          params.is_read = false
        }
        
        if (filters.type) {
          params.feedback_type = filters.type
        }
        
        if (filters.search) {
          params.search = filters.search
        }
        
        const response = await feedbackService.getAllFeedback(params, { showErrorToast: false })
        
        feedback.value = response.results || []
        totalCount.value = response.count || 0
        totalPages.value = Math.ceil(totalCount.value / 20)
        currentPage.value = page
        
        // Count unread items
        unreadCount.value = feedback.value.filter(item => !item.is_read).length
        
      } catch (error) {
        console.error('Failed to fetch feedback:', error)
        showToast('Failed to load feedback', 'error')
      } finally {
        loading.value = false
      }
    }
    
    const markAsRead = async (item) => {
      try {
        await feedbackService.markAsRead(item.id)
        item.is_read = true
        item.read_by_name = user.value.first_name + ' ' + user.value.last_name
        item.read_at = new Date().toISOString()
        unreadCount.value = Math.max(0, unreadCount.value - 1)
        showToast('Marked as read', 'success')
      } catch (error) {
        console.error('Failed to mark as read:', error)
        showToast('Failed to mark as read', 'error')
      }
    }
    
    const markAsUnread = async (item) => {
      try {
        await feedbackService.markAsUnread(item.id)
        item.is_read = false
        item.read_by_name = null
        item.read_at = null
        unreadCount.value++
        showToast('Marked as unread', 'success')
      } catch (error) {
        console.error('Failed to mark as unread:', error)
        showToast('Failed to mark as unread', 'error')
      }
    }
    
    const markAllAsRead = async () => {
      try {
        const unreadItems = feedback.value.filter(item => !item.is_read)
        
        for (const item of unreadItems) {
          await feedbackService.markAsRead(item.id)
          item.is_read = true
          item.read_by_name = user.value.first_name + ' ' + user.value.last_name
          item.read_at = new Date().toISOString()
        }
        
        unreadCount.value = 0
        showToast(`Marked ${unreadItems.length} items as read`, 'success')
      } catch (error) {
        console.error('Failed to mark all as read:', error)
        showToast('Failed to mark all as read', 'error')
      }
    }
    
    const submitResponse = async (item) => {
      const responseText = responseTexts.value[item.id]?.trim()
      if (!responseText) return
      
      submittingResponse.value = item.id
      try {
        await feedbackService.respondToFeedback(item.id, { response: responseText })
        
        // Update local state
        item.response = responseText
        item.responded_by_name = user.value.first_name + ' ' + user.value.last_name
        item.responded_at = new Date().toISOString()
        
        // Clear response text
        responseTexts.value[item.id] = ''
        
        showToast('Response sent successfully', 'success')
      } catch (error) {
        console.error('Failed to send response:', error)
        showToast('Failed to send response', 'error')
      } finally {
        submittingResponse.value = null
      }
    }
    
    const toggleExpanded = (itemId) => {
      if (expandedItems.value.has(itemId)) {
        expandedItems.value.delete(itemId)
      } else {
        expandedItems.value.add(itemId)
      }
    }
    
    const applyFilters = () => {
      currentPage.value = 1
      fetchFeedback(1)
    }
    
    const clearFilters = () => {
      filters.status = ''
      filters.type = ''
      filters.search = ''
      applyFilters()
    }
    
    const debounceSearch = () => {
      if (searchTimeout) {
        clearTimeout(searchTimeout)
      }
      searchTimeout = setTimeout(() => {
        applyFilters()
      }, 500)
    }
    
    const handlePageChange = (page) => {
      fetchFeedback(page)
    }
    
    const formatDate = (timestamp) => {
      return new Date(timestamp).toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    // Lifecycle
    onMounted(() => {
      fetchFeedback()
    })
    
    return {
      feedback,
      loading,
      currentPage,
      totalPages,
      totalCount,
      unreadCount,
      expandedItems,
      responseTexts,
      submittingResponse,
      filters,
      hasUnreadFeedback,
      fetchFeedback,
      markAsRead,
      markAsUnread,
      markAllAsRead,
      submitResponse,
      toggleExpanded,
      applyFilters,
      clearFilters,
      debounceSearch,
      handlePageChange,
      formatDate
    }
  }
}
</script>

<style scoped>
.feedback-management {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--space-6) var(--space-4);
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
  line-height: 1.6;
}

/* Filters Section */
.filters-section {
  margin-bottom: var(--space-6);
}

.filters-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
  align-items: end;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.filter-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
}

.filter-select,
.filter-input {
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  background: var(--bg-primary);
}

.filter-select:focus,
.filter-input:focus {
  outline: none;
  border-color: var(--cardiff-red);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.filter-actions {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

/* Section Header */
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
}

.section-title {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-family-heading);
}

.unread-indicator {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-3);
  background: var(--color-warning);
  color: var(--text-inverse);
  border-radius: var(--radius-full);
  font-size: var(--text-xs);
  font-weight: 500;
}

/* Feedback List */
.feedback-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.feedback-item {
  padding: var(--space-4);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
  transition: all 0.2s ease;
}

.feedback-item.unread {
  border-left: 4px solid var(--color-warning);
  background: var(--color-warning-light);
}

.feedback-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--space-4);
  margin-bottom: var(--space-3);
}

.feedback-info {
  flex: 1;
}

.feedback-subject {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.feedback-meta {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--text-secondary);
  flex-wrap: wrap;
}

.feedback-separator {
  color: var(--cardiff-gray-400);
}

.feedback-device {
  color: var(--cardiff-red);
  font-weight: 500;
}

.feedback-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-shrink: 0;
}

.status-badge {
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-badge.read {
  background: var(--color-success-light);
  color: var(--color-success-dark);
}

.status-badge.unread {
  background: var(--color-warning-light);
  color: var(--color-warning-dark);
}

.action-button {
  display: flex;
  align-items: center;
  gap: var(--space-1);
}

.feedback-message {
  font-size: var(--text-base);
  color: var(--text-primary);
  line-height: 1.6;
  margin-bottom: var(--space-3);
}

/* Expanded Details */
.feedback-details {
  border-top: 1px solid var(--cardiff-gray-200);
  padding-top: var(--space-4);
  margin-top: var(--space-4);
}

.details-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.detail-label {
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.detail-value {
  font-size: var(--text-sm);
  color: var(--text-primary);
}

/* Response Section */
.response-section {
  border-top: 1px solid var(--cardiff-gray-200);
  padding-top: var(--space-4);
}

.response-title {
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
}

.existing-response {
  padding: var(--space-3);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
  border-left: 4px solid var(--cardiff-red);
}

.response-text {
  font-size: var(--text-sm);
  color: var(--text-primary);
  line-height: 1.6;
  margin: 0 0 var(--space-2) 0;
}

.response-meta {
  font-size: var(--text-xs);
  color: var(--text-secondary);
}

.response-textarea {
  width: 100%;
  padding: var(--space-3);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-family: var(--font-family-base);
  resize: vertical;
  min-height: 80px;
  margin-bottom: var(--space-3);
}

.response-textarea:focus {
  outline: none;
  border-color: var(--cardiff-red);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.response-actions {
  display: flex;
  gap: var(--space-2);
}

/* Loading State */
.loading-state {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.feedback-skeleton {
  padding: var(--space-4);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
}

.skeleton-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-3);
}

.skeleton-line {
  height: 12px;
  background: var(--cardiff-gray-200);
  border-radius: var(--radius-sm);
  margin-bottom: var(--space-2);
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-title {
  width: 60%;
}

.skeleton-text {
  width: 90%;
}

.skeleton-meta {
  width: 40%;
}

.skeleton-badge {
  width: 60px;
  height: 20px;
  background: var(--cardiff-gray-200);
  border-radius: var(--radius-sm);
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  color: var(--text-secondary);
}

.empty-icon {
  color: var(--cardiff-gray-400);
  margin-bottom: var(--space-4);
}

.empty-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.empty-description {
  font-size: var(--text-base);
  margin: 0;
  line-height: 1.6;
}

/* Pagination */
.pagination-section {
  margin-top: var(--space-6);
  padding-top: var(--space-4);
  border-top: 1px solid var(--cardiff-gray-200);
}

/* Responsive Design */
@media (max-width: 768px) {
  .feedback-management {
    padding: var(--space-4) var(--space-2);
  }
  
  .filters-content {
    grid-template-columns: 1fr;
  }
  
  .feedback-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-3);
  }
  
  .feedback-actions {
    align-self: stretch;
    justify-content: space-between;
  }
  
  .details-grid {
    grid-template-columns: 1fr;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
}
</style>