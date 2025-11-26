<template>
  <div class="final-confirmation-step">
    <!-- Reservation Summary -->
    <div class="reservation-summary">
      <el-card class="summary-card">
        <template #header>
          <h3>Reservation Summary</h3>
        </template>
        
        <div class="summary-content">
          <!-- Device Information -->
          <div class="summary-section">
            <h4>Device</h4>
            <div class="device-summary">
              <el-row :gutter="20">
                <el-col :span="4">
                  <div class="device-image">
                    <img 
                      v-if="reservationData.device?.image" 
                      :src="reservationData.device.image" 
                      :alt="reservationData.device.name"
                    />
                    <div v-else class="no-image">
                      <el-icon size="40"><Monitor /></el-icon>
                    </div>
                  </div>
                </el-col>
                <el-col :span="20">
                  <div class="device-info">
                    <h5>{{ reservationData.device?.name }}</h5>
                    <p>{{ reservationData.device?.description }}</p>
                    <div class="device-meta">
                      <el-tag type="info">{{ reservationData.device?.category_name }}</el-tag>
                      <el-tag type="info">{{ reservationData.device?.location_name }}</el-tag>
                      <el-tag 
                        v-if="reservationData.device?.requires_training" 
                        type="warning"
                      >
                        Training Required
                      </el-tag>
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>
          </div>

          <!-- Time Information -->
          <div class="summary-section">
            <h4>Reservation Time</h4>
            <div class="time-summary">
              <el-row :gutter="20">
                <el-col :span="12">
                  <div class="time-item">
                    <label>Start Time:</label>
                    <div class="time-value">{{ formatDateTime(reservationData.startTime) }}</div>
                  </div>
                </el-col>
                <el-col :span="12">
                  <div class="time-item">
                    <label>End Time:</label>
                    <div class="time-value">{{ formatDateTime(reservationData.endTime) }}</div>
                  </div>
                </el-col>
              </el-row>
              <div class="duration-info">
                <el-tag type="info" size="large">
                  Duration: {{ formatDuration(duration) }}
                </el-tag>
                <el-tag 
                  :type="reservationData.createdWithin24h ? 'success' : 'warning'"
                  size="large"
                >
                  {{ reservationData.createdWithin24h ? 'Within 24-hour limit' : 'Beyond 24-hour limit' }}
                </el-tag>
              </div>
            </div>
          </div>

          <!-- Venue Information -->
          <div v-if="reservationData.venue" class="summary-section">
            <h4>Venue</h4>
            <div class="venue-summary">
              <div class="venue-info">
                <h5>{{ reservationData.venue.name }}</h5>
                <p v-if="reservationData.venue.description">{{ reservationData.venue.description }}</p>
                <div class="venue-stats">
                  <el-row :gutter="20">
                    <el-col :span="8">
                      <div class="stat">
                        <div class="stat-value">{{ reservationData.venue.capacity }}</div>
                        <div class="stat-label">Capacity</div>
                      </div>
                    </el-col>
                    <el-col :span="8">
                      <div class="stat">
                        <div class="stat-value">{{ reservationData.venue.location_name }}</div>
                        <div class="stat-label">Location</div>
                      </div>
                    </el-col>
                    <el-col :span="8">
                      <div class="stat">
                        <div class="stat-value">{{ Math.round(reservationData.venue.usage_percentage || 0) }}%</div>
                        <div class="stat-label">Usage Rate</div>
                      </div>
                    </el-col>
                  </el-row>
                </div>
              </div>
            </div>
          </div>

          <!-- Purpose and Details -->
          <div class="summary-section">
            <h4>Purpose & Details</h4>
            <div class="details-summary">
              <div class="detail-item">
                <label>Purpose:</label>
                <div class="detail-value">{{ reservationData.purpose }}</div>
              </div>
              
              <div v-if="reservationData.notes" class="detail-item">
                <label>Additional Notes:</label>
                <div class="detail-value">{{ reservationData.notes }}</div>
              </div>
              
              <div class="detail-item">
                <label>Priority:</label>
                <div class="detail-value">
                  <el-tag :type="getPriorityTagType(reservationData.priority)">
                    {{ getPriorityText(reservationData.priority) }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Important Notices -->
    <div class="notices-section">
      <el-alert
        title="Important Information"
        type="info"
        :closable="false"
        show-icon
      >
        <ul class="notice-list">
          <li>Your reservation will be submitted for approval by lab staff</li>
          <li>You will receive an email notification once your reservation is approved or rejected</li>
          <li>Please arrive on time for your reservation</li>
          <li v-if="reservationData.device?.requires_training">
            This device requires special training - ensure you have completed the required training
          </li>
          <li>Cancellations must be made at least 2 hours before the start time</li>
        </ul>
      </el-alert>

      <el-alert
        v-if="!reservationData.createdWithin24h"
        title="24-Hour Limit Notice"
        description="This reservation is beyond the 24-hour limit and may require additional approval time."
        type="warning"
        :closable="false"
        show-icon
      />
    </div>

    <!-- Terms and Conditions -->
    <div class="terms-section">
      <el-card>
        <template #header>
          <h4>Terms and Conditions</h4>
        </template>
        
        <div class="terms-content">
          <el-checkbox v-model="termsAccepted" size="large">
            I agree to the terms and conditions of equipment use
          </el-checkbox>
          
          <div class="terms-details">
            <ul>
              <li>I will use the equipment responsibly and follow all safety guidelines</li>
              <li>I will report any damage or issues immediately to lab staff</li>
              <li>I understand that misuse of equipment may result in loss of access privileges</li>
              <li>I will clean up my workspace after use</li>
              <li>I will not share access with unauthorized individuals</li>
            </ul>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Submission Status -->
    <div v-if="submissionStatus" class="submission-status">
      <el-alert
        :title="submissionStatus.title"
        :description="submissionStatus.message"
        :type="submissionStatus.type"
        :closable="false"
        show-icon
      />
    </div>

    <!-- Action Buttons -->
    <div class="actions-section">
      <el-button @click="handlePrevious" :disabled="isSubmitting">
        <el-icon><ArrowLeft /></el-icon>
        Previous
      </el-button>
      
      <div class="submit-actions">
        <el-button @click="handleSaveDraft" :disabled="isSubmitting">
          <el-icon><Document /></el-icon>
          Save as Draft
        </el-button>
        
        <el-button 
          type="primary" 
          size="large"
          :loading="isSubmitting"
          :disabled="!canSubmit"
          @click="handleSubmit"
        >
          <el-icon><Check /></el-icon>
          Submit Reservation
        </el-button>
      </div>
    </div>

    <!-- Confirmation Dialog -->
    <el-dialog
      v-model="showConfirmDialog"
      title="Confirm Reservation Submission"
      width="500px"
      center
    >
      <div class="confirm-content">
        <p>Are you sure you want to submit this reservation?</p>
        <div class="confirm-summary">
          <p><strong>Device:</strong> {{ reservationData.device?.name }}</p>
          <p><strong>Time:</strong> {{ formatDateTime(reservationData.startTime) }} - {{ formatDateTime(reservationData.endTime) }}</p>
          <p v-if="reservationData.venue"><strong>Venue:</strong> {{ reservationData.venue.name }}</p>
        </div>
        <p class="confirm-note">
          Once submitted, your reservation will be reviewed by lab staff. You will receive an email notification with the approval status.
        </p>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showConfirmDialog = false">Cancel</el-button>
          <el-button type="primary" @click="confirmSubmission" :loading="isSubmitting">
            Confirm & Submit
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Monitor, ArrowLeft, Check, Document 
} from '@element-plus/icons-vue'

export default {
  name: 'FinalConfirmationStep',
  components: {
    Monitor,
    ArrowLeft,
    Check,
    Document
  },
  props: {
    reservationData: {
      type: Object,
      required: true
    },
    isSubmitting: {
      type: Boolean,
      default: false
    }
  },
  emits: ['submit', 'previous', 'save-draft'],
  setup(props, { emit }) {
    // Reactive state
    const termsAccepted = ref(false)
    const showConfirmDialog = ref(false)
    const submissionStatus = ref(null)

    // Computed properties
    const duration = computed(() => {
      if (!props.reservationData.startTime || !props.reservationData.endTime) {
        return 0
      }
      
      const start = new Date(props.reservationData.startTime)
      const end = new Date(props.reservationData.endTime)
      return end - start
    })

    const canSubmit = computed(() => {
      return !!(
        termsAccepted.value &&
        props.reservationData.device &&
        props.reservationData.startTime &&
        props.reservationData.endTime &&
        props.reservationData.purpose &&
        !props.isSubmitting
      )
    })

    // Methods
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

    const formatDuration = (milliseconds) => {
      const hours = Math.floor(milliseconds / (1000 * 60 * 60))
      const minutes = Math.floor((milliseconds % (1000 * 60 * 60)) / (1000 * 60))
      
      if (hours > 0 && minutes > 0) {
        return `${hours}h ${minutes}m`
      } else if (hours > 0) {
        return `${hours}h`
      } else {
        return `${minutes}m`
      }
    }

    const getPriorityTagType = (priority) => {
      const types = {
        'low': 'info',
        'normal': 'success',
        'high': 'warning',
        'urgent': 'danger'
      }
      return types[priority] || 'info'
    }

    const getPriorityText = (priority) => {
      const texts = {
        'low': 'Low Priority',
        'normal': 'Normal Priority',
        'high': 'High Priority',
        'urgent': 'Urgent'
      }
      return texts[priority] || 'Normal Priority'
    }

    const handleSubmit = () => {
      if (!canSubmit.value) {
        ElMessage.error('Please accept the terms and conditions to proceed')
        return
      }
      
      showConfirmDialog.value = true
    }

    const confirmSubmission = () => {
      showConfirmDialog.value = false
      submissionStatus.value = {
        title: 'Submitting Reservation...',
        message: 'Please wait while we process your reservation.',
        type: 'info'
      }
      
      emit('submit', {
        ...props.reservationData,
        termsAccepted: termsAccepted.value
      })
    }

    const handlePrevious = () => {
      emit('previous')
    }

    const handleSaveDraft = async () => {
      try {
        await ElMessageBox.confirm(
          'Save this reservation as a draft? You can complete it later.',
          'Save Draft',
          {
            confirmButtonText: 'Save Draft',
            cancelButtonText: 'Cancel',
            type: 'info'
          }
        )
        
        emit('save-draft', props.reservationData)
        ElMessage.success('Reservation saved as draft')
        
      } catch {
        // User cancelled
      }
    }

    return {
      // State
      termsAccepted,
      showConfirmDialog,
      submissionStatus,
      
      // Computed
      duration,
      canSubmit,
      
      // Methods
      formatDateTime,
      formatDuration,
      getPriorityTagType,
      getPriorityText,
      handleSubmit,
      confirmSubmission,
      handlePrevious,
      handleSaveDraft
    }
  }
}
</script>

<style scoped>
.final-confirmation-step {
  padding: 20px 0;
}

.reservation-summary {
  margin-bottom: 30px;
}

.summary-card {
  border-left: 4px solid #D82027;
}

.summary-content {
  padding: 10px 0;
}

.summary-section {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.summary-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.summary-section h4 {
  margin: 0 0 15px 0;
  color: #D82027;
  font-size: 1.1em;
  font-weight: 600;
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
  margin: 0 auto;
}

.device-info h5,
.venue-info h5 {
  margin: 0 0 8px 0;
  color: #374151;
  font-size: 1.2em;
}

.device-info p,
.venue-info p {
  margin: 0 0 12px 0;
  color: #6b7280;
  line-height: 1.4;
}

.device-meta .el-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}

.time-item {
  margin-bottom: 15px;
}

.time-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.time-value {
  font-size: 1.1em;
  color: #374151;
  font-weight: 500;
}

.duration-info {
  margin-top: 20px;
  text-align: center;
}

.duration-info .el-tag {
  margin: 0 8px 8px 0;
}

.venue-stats {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 6px;
  margin-top: 15px;
}

.stat {
  text-align: center;
}

.stat-value {
  font-size: 1.1em;
  font-weight: 600;
  color: #374151;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.85em;
  color: #6b7280;
}

.detail-item {
  margin-bottom: 15px;
}

.detail-item label {
  font-weight: 500;
  color: #6b7280;
  display: block;
  margin-bottom: 4px;
}

.detail-value {
  color: #374151;
  line-height: 1.4;
}

.notices-section {
  margin-bottom: 30px;
}

.notices-section .el-alert {
  margin-bottom: 15px;
}

.notice-list {
  margin: 10px 0 0 0;
  padding-left: 20px;
}

.notice-list li {
  margin-bottom: 8px;
  line-height: 1.4;
}

.terms-section {
  margin-bottom: 30px;
}

.terms-content {
  padding: 10px 0;
}

.terms-details {
  margin-top: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 6px;
}

.terms-details ul {
  margin: 0;
  padding-left: 20px;
}

.terms-details li {
  margin-bottom: 8px;
  line-height: 1.4;
  color: #6b7280;
}

.submission-status {
  margin-bottom: 20px;
}

.actions-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.submit-actions {
  display: flex;
  gap: 15px;
}

.confirm-content {
  text-align: center;
}

.confirm-summary {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 6px;
  margin: 15px 0;
  text-align: left;
}

.confirm-summary p {
  margin: 5px 0;
}

.confirm-note {
  font-size: 0.9em;
  color: #6b7280;
  margin-top: 15px;
}

/* Responsive Design */
@media (max-width: 768px) {
  .actions-section {
    flex-direction: column;
    gap: 15px;
  }
  
  .submit-actions {
    width: 100%;
    flex-direction: column;
  }
  
  .submit-actions .el-button {
    width: 100%;
  }
  
  .device-summary .el-col:first-child {
    margin-bottom: 15px;
  }
  
  .venue-stats .el-col {
    margin-bottom: 15px;
  }
  
  .duration-info .el-tag {
    display: block;
    margin: 8px 0;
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

.el-checkbox {
  --el-checkbox-checked-bg-color: #D82027;
  --el-checkbox-checked-border-color: #D82027;
}

/* Loading states */
.is-submitting {
  opacity: 0.7;
  pointer-events: none;
}

/* Animations */
.summary-section {
  animation: fadeInUp 0.3s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>