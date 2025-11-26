<template>
  <div class="feedback-page">
    <!-- Page Header -->
    <div class="page-header">
      <h1 class="page-title">Report Issue</h1>
      <p class="page-subtitle">
        Having trouble with equipment or need assistance? Let us know and we'll help you out.
      </p>
    </div>

    <!-- Feedback Form -->
    <div class="form-section">
      <BaseCard class="feedback-form-card">
        <template #header>
          <h2 class="form-title">Submit Feedback</h2>
        </template>
        
        <form @submit.prevent="submitFeedback" class="feedback-form">
          <div class="form-group">
            <label class="form-label">Equipment (Optional)</label>
            <select v-model="form.device" class="form-select">
              <option value="">Select equipment (if related to specific device)</option>
              <option v-for="device in devices" :key="device.id" :value="device.id">
                {{ device.name }}
              </option>
            </select>
          </div>
          
          <div class="form-group">
            <label class="form-label">Issue Type</label>
            <div class="issue-type-buttons">
              <button 
                v-for="type in issueTypes" 
                :key="type.value"
                type="button"
                :class="['issue-type-btn', { 'active': form.issueType === type.value }]"
                @click="form.issueType = type.value"
              >
                <BaseIcon :name="type.iconName" :size="24" class="issue-icon" />
                <span class="issue-label">{{ type.label }}</span>
              </button>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">Message</label>
            <textarea 
              v-model="form.message" 
              class="form-textarea"
              :class="{ 'has-error': formErrors.message }"
              placeholder="Please describe the issue or provide your feedback..."
              rows="5"
              required
              @input="clearError('message')"
            ></textarea>
            <p v-if="formErrors.message" class="form-error">{{ formErrors.message }}</p>
            <p v-else class="form-help">We'll contact you at your registered email if we need more information.</p>
          </div>
          
          <div class="form-actions">
            <BaseButton 
              type="submit" 
              variant="primary" 
              :loading="submitting"
              :disabled="!form.message.trim()"
            >
              {{ submitting ? 'Submitting...' : 'Submit Feedback' }}
            </BaseButton>
            <BaseButton 
              type="button" 
              variant="ghost"
              @click="resetForm"
            >
              Clear Form
            </BaseButton>
          </div>
        </form>
      </BaseCard>
    </div>

    <!-- My Previous Feedback -->
    <div class="previous-feedback-section">
      <BaseCard>
        <template #header>
          <h2 class="section-title">My Previous Feedback</h2>
        </template>
        
        <div v-if="myFeedback.length === 0" class="empty-state">
          <div class="empty-icon">
            <BaseIcon name="message" :size="48" variant="secondary" />
          </div>
          <p class="empty-text">You haven't submitted any feedback yet.</p>
        </div>
        
        <div v-else class="feedback-list">
          <div 
            v-for="item in myFeedback" 
            :key="item.id"
            class="feedback-item"
          >
            <div class="feedback-header">
              <div class="feedback-info">
                <h4 class="feedback-device">{{ item.device_name || 'General Feedback' }}</h4>
                <span class="feedback-date">{{ formatDate(item.created_at) }}</span>
              </div>
              <div class="feedback-status" :class="{ 'has-response': item.response }">
                {{ item.response ? 'Responded' : 'Pending' }}
              </div>
            </div>
            <p class="feedback-message">{{ item.message }}</p>
            <div v-if="item.response" class="feedback-response">
              <h5 class="response-title">Response:</h5>
              <p class="response-text">{{ item.response }}</p>
            </div>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- Quick Help -->
    <div class="help-section">
      <BaseCard class="help-card">
        <template #header>
          <h2 class="section-title">Quick Help</h2>
        </template>
        
        <div class="help-content">
          <div class="help-item">
            <div class="help-icon">
              <BaseIcon name="message" :size="24" />
            </div>
            <div class="help-text">
              <h4>Email Support</h4>
              <p>For urgent issues, contact us directly at <a href="mailto:support@cardiff.ac.uk">support@cardiff.ac.uk</a></p>
            </div>
          </div>
          
          <div class="help-item">
            <div class="help-icon">
              <BaseIcon name="bell" :size="24" />
            </div>
            <div class="help-text">
              <h4>Phone Support</h4>
              <p>Call us during office hours: <strong>+44 29 2087 4000</strong></p>
            </div>
          </div>
          
          <div class="help-item">
            <div class="help-icon">
              <BaseIcon name="warning" :size="24" />
            </div>
            <div class="help-text">
              <h4>Office Hours</h4>
              <p>Monday - Friday: 9:00 AM - 5:00 PM</p>
            </div>
          </div>
        </div>
      </BaseCard>
    </div>
  </div>
</template>

<script>
import { api } from '@/api';
import { ElMessage } from 'element-plus';
import BaseButton from '@/components/ui/BaseButton.vue';
import BaseCard from '@/components/ui/BaseCard.vue';
import BaseIcon from '@/components/ui/BaseIcon.vue';

export default {
  name: 'Feedback',
  components: {
    BaseButton,
    BaseCard,
    BaseIcon
  },
  data() {
    return {
      devices: [],
      myFeedback: [],
      loading: false,
      submitting: false,
      form: {
        device: '',
        issueType: 'technical_support',
        message: ''
      },
      formErrors: {
        message: ''
      },
      issueTypes: [
        { value: 'technical_support', label: 'Technical Issue', iconName: 'settings' },
        { value: 'booking_problem', label: 'Booking Problem', iconName: 'calendar' },
        { value: 'equipment_issue', label: 'Equipment Damage', iconName: 'warning' },
        { value: 'feature_request', label: 'Suggestion', iconName: 'message' },
        { value: 'general_feedback', label: 'Other', iconName: 'help' }
      ]
    };
  },
  created() {
    this.fetchDevices();
    this.fetchMyFeedback();
  },
  methods: {
    async fetchDevices() {
      this.loading = true;
      try {
        const { useDeviceService } = await import('@/api/services/deviceService')
        const deviceService = useDeviceService()
        const res = await deviceService.getDevices({ page_size: 100 }, { showErrorToast: false })
        const list = res.results || res || []
        this.devices = list.map(d => ({
          id: d.id,
          name: d.name || d.title || d.model_number || d.serial_number || 'Device'
        }))
      } catch (error) {
        this.handleError(error, 'Failed to load devices');
      } finally {
        this.loading = false;
      }
    },
    
    async fetchMyFeedback() {
      this.loading = true;
      try {
        const { useFeedbackService } = await import('@/api/services/feedbackService')
        const feedbackService = useFeedbackService()
        const res = await feedbackService.getMyFeedback({ showErrorToast: false })
        this.myFeedback = res.results || res || []
      } catch (error) {
        this.handleError(error, 'Failed to load feedback');
      } finally {
        this.loading = false;
      }
    },
    
    clearError(field) {
      this.formErrors[field] = '';
    },
    
    async submitFeedback() {
      // 清除之前的错误
      this.formErrors.message = '';
      
      // 前端验证
      if (!this.form.message.trim()) {
        this.formErrors.message = 'Please enter a message';
        return;
      }
      
      if (this.form.message.trim().length < 10) {
        this.formErrors.message = 'Message must be at least 10 characters long';
        return;
      }

      this.submitting = true;
      try {
        const { useFeedbackService } = await import('@/api/services/feedbackService')
        const feedbackService = useFeedbackService()
        const payload = {
          subject: `Feedback: ${this.form.issueType}`,
          message: this.form.message,
          feedback_type: this.form.issueType,
          device: this.form.device || null
        }
        await feedbackService.submitFeedback(payload, { 
          showSuccessToast: true,
          showErrorToast: false  // 禁用错误通知，在表单中显示
        })
        await this.fetchMyFeedback()
        this.resetForm()
      } catch (error) {
        // 处理所有验证错误，显示在表单中
        if (error.response?.data?.message) {
          // 后端验证错误
          this.formErrors.message = error.response.data.message;
        } else if (error.message) {
          // 前端 service 层验证错误
          if (error.message.includes('10 characters') || error.message.includes('at least')) {
            this.formErrors.message = 'Message must be at least 10 characters long';
          } else if (error.message.includes('2000 characters') || error.message.includes('exceed')) {
            this.formErrors.message = 'Message cannot exceed 2000 characters';
          } else if (error.message.includes('required')) {
            this.formErrors.message = 'Please enter a message';
          } else {
            // 其他错误才显示通知
            this.handleError(error, 'Failed to submit feedback');
          }
        } else {
          this.handleError(error, 'Failed to submit feedback');
        }
      } finally {
        this.submitting = false;
      }
    },
    
    resetForm() {
      this.form = {
        device: '',
        issueType: 'technical_support',
        message: ''
      };
      this.formErrors = {
        message: ''
      };
    },
    
    formatDate(timestamp) {
      return new Date(timestamp).toLocaleDateString('en-GB', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    },
    
    handleError(error, defaultMessage) {
      console.error('API Error:', error);
      
      if (error.apiError) {
        ElMessage.error(error.apiError.message);
        
        if (error.apiError.type === 'network') {
          ElMessage.warning('Please check if the backend server is running on port 8000');
        }
      } else {
        ElMessage.error(defaultMessage);
      }
    }
  }
}
</script>
<style scoped>
.feedback-page {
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

/* Form Section */
.form-section {
  margin-bottom: var(--space-8);
}

.form-title {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-family-heading);
}

.feedback-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-label {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
}

.form-select,
.form-input,
.form-textarea {
  padding: var(--space-3);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  font-size: var(--text-base);
  font-family: var(--font-family-base);
  transition: all 0.2s ease;
  background: var(--bg-primary);
}

.form-select:focus,
.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: var(--cardiff-red);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 120px;
}

.form-help {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  margin: var(--space-1) 0 0 0;
  line-height: 1.4;
}

/* Issue Type Buttons */
.issue-type-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: var(--space-2);
}

.issue-type-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-4);
  border: 1px solid var(--cardiff-gray-300);
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
}

.issue-type-btn:hover {
  border-color: var(--cardiff-red);
  background: var(--cardiff-red-50);
}

.issue-type-btn.active {
  border-color: var(--cardiff-red);
  background: var(--cardiff-red);
  color: var(--text-inverse);
}

.issue-icon {
  font-size: 1.5rem;
}

.issue-label {
  font-size: var(--text-sm);
  font-weight: 500;
}

/* Form Actions */
.form-actions {
  display: flex;
  gap: var(--space-3);
  flex-wrap: wrap;
}

/* Previous Feedback Section */
.previous-feedback-section {
  margin-bottom: var(--space-8);
}

.section-title {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-family-heading);
}

.feedback-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.feedback-item {
  padding: var(--space-4);
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-md);
  background: var(--bg-secondary);
}

.feedback-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--space-3);
  gap: var(--space-4);
}

.feedback-info {
  flex: 1;
}

.feedback-device {
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-1) 0;
  font-family: var(--font-family-heading);
}

.feedback-date {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

.feedback-status {
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--color-warning);
  color: var(--text-inverse);
  flex-shrink: 0;
}

.feedback-status.has-response {
  background: var(--color-success);
}

.feedback-message {
  font-size: var(--text-sm);
  color: var(--text-primary);
  line-height: 1.6;
  margin: 0 0 var(--space-3) 0;
}

.feedback-response {
  padding: var(--space-3);
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  border-left: 4px solid var(--cardiff-red);
}

.response-title {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--cardiff-red);
  margin: 0 0 var(--space-2) 0;
}

.response-text {
  font-size: var(--text-sm);
  color: var(--text-primary);
  line-height: 1.6;
  margin: 0;
}

/* Help Section */
.help-section {
  margin-bottom: var(--space-8);
}

.help-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.help-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-4);
  padding: var(--space-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
}

.help-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
  width: 48px;
  height: 48px;
  background: var(--cardiff-red-50);
  color: var(--cardiff-red);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
}

.help-text {
  flex: 1;
}

.help-text h4 {
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-1) 0;
  font-family: var(--font-family-heading);
}

.help-text p {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0;
}

.help-text a {
  color: var(--cardiff-red);
  text-decoration: none;
}

.help-text a:hover {
  text-decoration: underline;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: var(--space-3);
  opacity: 0.5;
}

.empty-text {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.6;
}

/* Responsive Design */
@media (max-width: 768px) {
  .page-title {
    font-size: var(--text-2xl);
  }
  
  .page-subtitle {
    font-size: var(--text-base);
  }
  
  .issue-type-buttons {
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: var(--space-1);
  }
  
  .issue-type-btn {
    padding: var(--space-3);
    gap: var(--space-1);
  }
  
  .issue-icon {
    font-size: 1.25rem;
  }
  
  .issue-label {
    font-size: var(--text-xs);
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .feedback-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
  
  .help-item {
    gap: var(--space-3);
  }
  
  .help-icon {
    width: 40px;
    height: 40px;
    font-size: 1.25rem;
  }
}

@media (max-width: 480px) {
  .issue-type-buttons {
    grid-template-columns: 1fr 1fr;
  }
  
  .help-item {
    flex-direction: column;
    text-align: center;
  }
}
</style>