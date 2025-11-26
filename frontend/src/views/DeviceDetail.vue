<template>
  <div class="device-detail">
    <!-- Loading State -->
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner">
        <svg class="animate-spin" width="48" height="48" viewBox="0 0 24 24">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" opacity="0.25"/>
          <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
        </svg>
      </div>
      <p>Loading device details...</p>
    </div>

    <!-- Device Content -->
    <div v-else class="device-content">
      <!-- Hero Section -->
      <div class="device-hero">
        <div class="hero-image">
          <img 
            :src="device.image || placeholderDataUrl" 
            :alt="device.name"
            class="device-image"
            @error="handleImageError"
          />
          <div class="status-overlay">
            <span :class="statusClasses">
              {{ statusText }}
            </span>
          </div>
        </div>
        
        <div class="hero-content">
          <div class="device-header">
            <h1 class="device-title">{{ device.name }}</h1>
            <div class="device-meta">
              <span class="device-category">{{ device.category || 'Equipment' }}</span>
              <span class="device-id">ID: {{ device.id }}</span>
            </div>
          </div>
          
          <p class="device-description">{{ device.description }}</p>
          
          <div class="device-stats">
            <div class="stat-item">
              <span class="stat-label">Status</span>
              <span :class="statusClasses">{{ statusText }}</span>
            </div>
            <div class="stat-item" v-if="device.location">
              <span class="stat-label">Location</span>
              <span class="stat-value">{{ device.location }}</span>
            </div>
            <div class="stat-item" v-if="device.model">
              <span class="stat-label">Model</span>
              <span class="stat-value">{{ device.model }}</span>
            </div>
          </div>

          <!-- Quick Actions -->
          <div class="hero-actions">
            <BaseButton 
              v-if="device.status === 'available'"
              variant="primary" 
              size="lg"
              @click="scrollToBooking"
            >
              <BaseIcon name="calendar" :size="16" />
              Book Now
            </BaseButton>
            <BaseButton 
              v-else-if="device.status === 'available' && device.requires_venue"
              variant="primary" 
              size="lg"
              @click="startEnhancedReservation"
            >
              <BaseIcon name="calendar-plus" :size="16" />
              Reserve (Select Venue)
            </BaseButton>
            <BaseButton 
              variant="ghost" 
              size="lg"
              @click="goBack"
            >
              ← Back to Browse
            </BaseButton>
          </div>
        </div>
      </div>

      <!-- Tabbed Interface -->
      <div class="device-tabs">
        <BaseCard>
          <div class="tabs-header">
            <button 
              v-for="tab in tabs" 
              :key="tab.id"
              :class="['tab-button', { active: activeTab === tab.id }]"
              @click="activeTab = tab.id"
            >
              {{ tab.label }}
            </button>
          </div>

          <div class="tab-content">
            <!-- Details Tab -->
            <div v-if="activeTab === 'details'" class="tab-panel">
              <div class="details-grid">
                <div class="detail-section">
                  <h3>Equipment Information</h3>
                  <div class="detail-list">
                    <div class="detail-item">
                      <span class="detail-label">Name</span>
                      <span class="detail-value">{{ device.name }}</span>
                    </div>
                    <div class="detail-item" v-if="device.model">
                      <span class="detail-label">Model</span>
                      <span class="detail-value">{{ device.model }}</span>
                    </div>
                    <div class="detail-item" v-if="device.category_name">
                      <span class="detail-label">Category</span>
                      <span class="detail-value">{{ device.category_name }}</span>
                    </div>
                    <div class="detail-item" v-if="device.location_name">
                      <span class="detail-label">Location</span>
                      <span class="detail-value">{{ device.location_name }}</span>
                    </div>
                    <div class="detail-item">
                      <span class="detail-label">Status</span>
                      <span :class="statusClasses">{{ statusText }}</span>
                    </div>
                  </div>
                </div>

                <div class="detail-section" v-if="device.description">
                  <h3>Description</h3>
                  <p class="description-text">{{ device.description }}</p>
                </div>
              </div>
            </div>

            <!-- Availability Tab -->
            <div v-if="activeTab === 'availability'" class="tab-panel">
              <div class="availability-section">
                <h3>Availability Calendar</h3>
                <div class="calendar-container">
                  <el-calendar v-model="calendarDate" class="availability-calendar">
                    <template #date-cell="{ data }">
                      <div class="calendar-day">
                        <span class="day-number">{{ data.day.split('-').pop() }}</span>
                        <div :class="['availability-indicator', isDayBooked(data.day) ? 'booked' : 'available']"></div>
                      </div>
                    </template>
                  </el-calendar>
                </div>
                <div class="availability-legend">
                  <div class="legend-item">
                    <div class="legend-color available"></div>
                    <span>Available</span>
                  </div>
                  <div class="legend-item">
                    <div class="legend-color booked"></div>
                    <span>Booked</span>
                  </div>
                  <div class="legend-item">
                    <div class="legend-color maintenance"></div>
                    <span>Maintenance</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </BaseCard>
      </div>

      <!-- Venue Selection Dialog -->
      <el-dialog
        v-model="showVenueModal"
        title="Select Venue"
        width="80%"
        center
      >
        <VenueSelectionStep
          v-model:selectedVenue="selectedVenue"
          :reservation-time="{ startTime: reservation.timeRange?.[0], endTime: reservation.timeRange?.[1] }"
          :location="null"
          @next="handleVenueNext"
          @previous="() => (showVenueModal = false)"
        />
      </el-dialog>

      <!-- Booking Section -->
      <div v-if="device.status === 'available'" id="booking-section" class="booking-section">
        <BaseCard title="Request Equipment Booking">
          <div class="booking-form">
            <el-form 
              ref="bookingForm"
              :model="reservation" 
              :rules="bookingRules"
              label-position="top"
              class="reservation-form"
            >
              <div class="form-grid">
                <div class="form-section">
                  <h3>Booking Details</h3>
                  
                          <el-form-item label="Select Date Range" prop="timeRange" required>
          <el-date-picker
            v-model="reservation.timeRange"
            type="datetimerange"
            range-separator="to"
            start-placeholder="Start date and time"
            end-placeholder="End date and time"
            class="full-width"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
          />
                    <div class="form-help">
                      Select your preferred start and end times for using this equipment.
                    </div>
                  </el-form-item>

                  <el-form-item label="Purpose of Booking" prop="purpose" required>
                    <el-input 
                      v-model="reservation.purpose"
                      type="textarea"
                      :rows="3"
                      placeholder="Please provide a brief description of how you plan to use this equipment. This helps with approval and scheduling."
                      maxlength="500"
                      show-word-limit
                      class="full-width"
                    />
                  </el-form-item>

                  <el-form-item label="Additional Notes (Optional)" prop="notes">
                    <el-input 
                      v-model="reservation.notes"
                      type="textarea"
                      :rows="2"
                      placeholder="Any additional notes or special requirements..."
                      maxlength="300"
                      show-word-limit
                      class="full-width"
                    />
                  </el-form-item>
                </div>

                <div class="form-section">
                  <h3>Booking Summary</h3>
                  <div class="booking-summary">
                    <div class="summary-item">
                      <span class="summary-label">Equipment</span>
                      <span class="summary-value">{{ device.name }}</span>
                    </div>
                    <div class="summary-item" v-if="bookingDuration">
                      <span class="summary-label">Duration</span>
                      <span class="summary-value">{{ bookingDuration }}</span>
                    </div>
                    <div class="summary-item" v-if="reservation.timeRange && reservation.timeRange.length === 2">
                      <span class="summary-label">Start Time</span>
                      <span class="summary-value">{{ reservation.timeRange[0] }}</span>
                    </div>
                    <div class="summary-item" v-if="reservation.timeRange && reservation.timeRange.length === 2">
                      <span class="summary-label">End Time</span>
                      <span class="summary-value">{{ reservation.timeRange[1] }}</span>
                    </div>
                  </div>

                  <div class="booking-notice">
                    <div class="notice-icon">
                      <BaseIcon name="warning" :size="24" variant="info" />
                    </div>
                    <div class="notice-content">
                      <p><strong>Please Note:</strong></p>
                      <ul>
                        <li>All bookings require approval</li>
                        <li>You'll receive email confirmation once approved</li>
                        <li>Equipment must be returned on time</li>
                        <li>Report any issues immediately</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>

              <div class="form-actions">
                <BaseButton 
                  variant="outline" 
                  size="lg"
                  @click="resetForm"
                >
                  Reset Form
                </BaseButton>
                <BaseButton 
                  variant="primary" 
                  size="lg"
                  :loading="submitting"
                  @click="makeReservation"
                >
                  {{ submitting ? 'Submitting...' : 'Submit Booking Request' }}
                </BaseButton>
              </div>
            </el-form>
          </div>
        </BaseCard>
      </div>

      <!-- Unavailable Notice -->
      <div v-else-if="device.status !== 'available'" class="unavailable-notice">
        <BaseCard>
          <div class="notice-content">
            <div class="notice-icon">
              <BaseIcon 
                v-if="device.status === 'maintenance'" 
                name="settings" 
                :size="48" 
                variant="warning" 
              />
              <BaseIcon 
                v-else-if="device.status === 'booked'" 
                name="calendar" 
                :size="48" 
                variant="warning" 
              />
              <BaseIcon 
                v-else 
                name="warning" 
                :size="48" 
                variant="warning" 
              />
            </div>
            <div class="notice-text">
              <h3>Equipment Currently Unavailable</h3>
              <p v-if="device.status === 'maintenance'">
                This equipment is currently under maintenance. Please check back later or contact support for more information.
              </p>
              <p v-else-if="device.status === 'booked'">
                This equipment is currently booked by another user. You can check the availability calendar above to see when it becomes available.
              </p>
              <p v-else>
                This equipment is currently unavailable. Please contact support for more information.
              </p>
            </div>
          </div>
        </BaseCard>
      </div>

      <!-- Enhanced Reservation Modal for venue-required devices -->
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
              Complete your equipment reservation by selecting a venue
            </p>
            <BaseButton 
              variant="ghost" 
              size="sm" 
              @click="closeEnhancedReservation"
              aria-label="Close reservation flow"
            >
              <BaseIcon name="close" :size="20" aria-hidden="true" />
            </BaseButton>
          </div>
          <div class="modal-content">
            <EnhancedReservationFlow
              :initial-device="device"
              :auto-start="true"
              @reservation-created="onEnhancedReservationCreated"
              @flow-cancelled="closeEnhancedReservation"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { api } from '@/api';
import { ElMessage } from 'element-plus';
import BaseButton from '@/components/ui/BaseButton.vue';
import BaseCard from '@/components/ui/BaseCard.vue';
import BaseIcon from '@/components/ui/BaseIcon.vue';
import VenueSelectionStep from '@/components/reservations/steps/VenueSelectionStep.vue';
import { enhancedReservationAPI } from '@/api/enhancedReservations'
// Keep classic flow; venue selection will be appended at submit time

export default {
  name: 'DeviceDetail',
  components: {
    BaseButton,
    BaseIcon,
    BaseCard,
    VenueSelectionStep
  },
  data() {
    return {
      device: {},
      loading: false,
      submitting: false,
      activeTab: 'details',
      calendarDate: new Date(),
      bookedDateSet: new Set(),
      hasMonthlyBookings: false,
      reservation: {
        timeRange: [],
        purpose: '',
        notes: ''
      },
      tabs: [
        { id: 'details', label: 'Details' },
        { id: 'availability', label: 'Availability' }
      ],
      bookingRules: {
        timeRange: [
          { required: true, message: 'Please select a time range', trigger: 'change' }
        ],
        purpose: [
          { required: true, message: 'Please provide a purpose for booking', trigger: 'blur' },
          { min: 10, message: 'Purpose should be at least 10 characters', trigger: 'blur' }
        ],
        notes: [
          { max: 300, message: 'Notes should not exceed 300 characters', trigger: 'blur' }
        ]
      },
      // Inline SVG placeholder data URL to avoid 404 image requests
      placeholderDataUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNDAwIiBoZWlnaHQ9IjMwMCIgdmlld0JveD0iMCAwIDQwMCAzMDAiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9IiNmMmYyZjIiLz48dGV4dCB4PSIxOTgiIHk9IjE1NSIgZmlsbD0iIzk1OTU5NSIgZm9udC1zaXplPSIxNnB4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIj5ObyBJbWFnZTwvdGV4dD48L3N2Zz4=',
      showVenueModal: false,
      selectedVenue: null
    };
  },
  computed: {
    statusClasses() {
      const baseClasses = ['status-badge'];
      switch (this.device.status) {
        case 'available':
          baseClasses.push('status-available');
          break;
        case 'booked':
          baseClasses.push('status-booked');
          break;
        case 'maintenance':
          baseClasses.push('status-maintenance');
          break;
        default:
          baseClasses.push('status-unavailable');
      }
      if (this.hasMonthlyBookings && this.device.status === 'available') {
        baseClasses.push('status-warning');
      }
      return baseClasses;
    },
    statusText() {
      switch (this.device.status) {
        case 'available':
          return this.hasMonthlyBookings ? 'Available (booked this month)' : 'Available';
        case 'booked':
          return 'Currently Booked';
        case 'maintenance':
          return 'Under Maintenance';
        default:
          return 'Unavailable';
      }
    },
    bookingDuration() {
      if (!this.reservation.timeRange || this.reservation.timeRange.length !== 2) {
        return null;
      }
      
      const [startDt, endDt] = this.reservation.timeRange;
      if (!startDt || !endDt) return null;
      const start = new Date(startDt);
      const end = new Date(endDt);
      const diffMs = end - start;
      if (diffMs <= 0) return null;
      const totalMinutes = Math.floor(diffMs / 60000);
      const hours = Math.floor(totalMinutes / 60);
      const minutes = totalMinutes % 60;
      
      if (hours > 0) {
        return minutes > 0 ? `${hours} hours ${minutes} minutes` : `${hours} hours`;
      }
      return `${minutes} minutes`;
    }
  },
  watch: {
    activeTab(newVal) {
      if (newVal === 'availability') {
        this.updateCalendarAvailability();
      }
    },
    calendarDate() {
      if (this.activeTab === 'availability') {
        this.updateCalendarAvailability();
      }
    }
  },
  created() {
    this.fetchDevice();
  },
  methods: {
    isDayBooked(yyyyMmDd) {
      return this.bookedDateSet.has(yyyyMmDd);
    },
    async updateCalendarAvailability() {
      try {
        if (!this.device?.id) return;
        // Compute current calendar month range
        const d = new Date(this.calendarDate);
        const start = new Date(d.getFullYear(), d.getMonth(), 1, 0, 0, 0);
        const end = new Date(d.getFullYear(), d.getMonth() + 1, 0, 23, 59, 59);
        const toIso = (dt) => new Date(dt).toISOString().slice(0, 19);
        const resp = await api.devices.checkAvailability(this.device.id, toIso(start), toIso(end));
        const reservations = resp?.data?.reservations || [];
        const set = new Set();
        // Fill booked days within the current month
        reservations.forEach(r => {
          const rs = new Date(r.start_time);
          const re = new Date(r.end_time);
          const rangeStart = rs > start ? rs : start;
          const rangeEnd = re < end ? re : end;
          for (let cur = new Date(rangeStart); cur <= rangeEnd; cur.setDate(cur.getDate() + 1)) {
            const day = cur.toISOString().slice(0, 10);
            set.add(day);
          }
        });
        this.bookedDateSet = set;
        this.hasMonthlyBookings = set.size > 0;
      } catch (e) {
        // Non-blocking
        console.debug('Failed to load availability calendar:', e?.response?.data || e?.message);
        this.bookedDateSet = new Set();
        this.hasMonthlyBookings = false;
      }
    },
    async handleVenueNext() {
      if (!this.selectedVenue) return;
      
      // Prevent duplicate submissions
      if (this.submitting) {
        console.log('[DEBUG] Already submitting venue reservation, ignoring duplicate call');
        return;
      }
      
      try {
        this.submitting = true;
        const [startDt, endDt] = this.reservation.timeRange;
        const payload = {
          device: this.device.id,
          start_time: startDt,
          end_time: endDt,
          purpose: this.reservation.purpose,
          notes: this.reservation.notes,
          venue: this.selectedVenue.id
        };
        await enhancedReservationAPI.create(payload);
        ElMessage.success('Reservation submitted successfully! Pending approval.');
        this.showVenueModal = false;
        this.$router.push('/my-reservations');
      } catch (error) {
        this.handleError(error, 'Failed to submit reservation');
      } finally {
        this.submitting = false;
      }
    },
    async fetchDevice() {
      this.loading = true;
      try {
        this.device = await api.devices.getById(this.$route.params.id);
      } catch (error) {
        this.handleError(error, 'Failed to load device details');
      } finally {
        this.loading = false;
      }
    },
    async makeReservation() {
      // Prevent duplicate submissions
      if (this.submitting) {
        console.log('[DEBUG] Already submitting, ignoring duplicate call');
        return;
      }
      
      // Validate form first
      try {
        await this.$refs.bookingForm.validate();
      } catch (error) {
        ElMessage.error('Please fill in all required fields correctly');
        return;
      }

      if (!this.reservation.timeRange || this.reservation.timeRange.length !== 2) {
        ElMessage.error('Please select a valid time range');
        return;
      }

      const [startDt, endDt] = this.reservation.timeRange;
      if (!startDt || !endDt) {
        ElMessage.error('Please select complete time range');
        return;
      }

      this.submitting = true;
      try {
        // Pre-check time conflicts for device
        try {
          const resp = await api.devices.checkAvailability(this.device.id, startDt, endDt);
          const unavailable = resp?.data && (resp.data.is_available === false || resp.data.has_conflicts === true);
          if (unavailable) {
            const msg = resp.data.message || 'Selected time conflicts with existing reservations. Please choose another time.';
            ElMessage.error(msg);
            this.submitting = false;
            return;
          }
        } catch (e) {
          // If API indicates conflict via error format
          const data = e?.response?.data;
          if (data?.field_errors || data?.details || data?.message) {
            this.handleError(e, 'Selected time is not available');
            this.submitting = false;
            return;
          }
          // Network or unknown errors - allow proceed to let backend validate
        }

        if (this.device.requires_venue) {
          this.showVenueModal = true;
          return;
        }

        const reservationData = {
          device: this.device.id,
          start_time: startDt,
          end_time: endDt,
          purpose: this.reservation.purpose,
          notes: this.reservation.notes,
          // Pass venue if already selected (e.g., user opened dialog and picked one)
          venue: this.selectedVenue?.id || undefined
        };

        console.log('[DEBUG] Creating reservation:', reservationData);
        await api.reservations.create(reservationData);
        console.log('[DEBUG] Reservation created successfully');
        ElMessage.success('Reservation request submitted successfully! You will receive confirmation once approved.');
        this.$router.push('/my-reservations');
      } catch (error) {
        this.handleError(error, 'Failed to submit reservation');
      } finally {
        this.submitting = false;
      }
    },
    resetForm() {
      this.reservation = {
        timeRange: [],
        purpose: '',
        notes: ''
      };
      this.$refs.bookingForm?.clearValidate();
    },
    scrollToBooking() {
      const bookingSection = document.getElementById('booking-section');
      if (bookingSection) {
        bookingSection.scrollIntoView({ behavior: 'smooth' });
      }
    },
    goBack() {
      this.$router.push('/devices');
    },
    handleImageError(event) {
      // Set a default placeholder image if the device image fails to load
      event.target.src = this.placeholderDataUrl;
    },
    disabledDate(date) {
      // Disable past dates
      return date < new Date().setHours(0, 0, 0, 0);
    },
    formatDateTime(dateString) {
      if (!dateString) return '';
      const date = new Date(dateString);
      return date.toLocaleString('en-GB', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    },
    handleError(error, defaultMessage) {
      console.error('API Error:', error);

      const data = error?.response?.data || {};
      const extractConflictMessage = (messages) => {
        if (!Array.isArray(messages) || messages.length === 0) return null;
        const text = String(messages[0]);
        const match = text.match(/from\s+([^\s]+\s+[^\s]+)\+?\d*:?\d*\s+to\s+([^\s]+\s+[^\s]+)\+?\d*:?\d*/i);
        if (match) {
          const start = new Date(match[1] + 'Z');
          const end = new Date(match[2] + 'Z');
          const fmt = (d) => d.toLocaleString('en-GB', { year: 'numeric', month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' });
          return `Selected time overlaps with an existing booking: ${fmt(start)} - ${fmt(end)}. Please choose a different date range or device.`;
        }
        return 'Selected time conflicts with existing reservations. Please choose a different date range or device.';
      };
      if (data.field_errors) {
        const nfe = data.field_errors.non_field_errors;
        const friendly = extractConflictMessage(nfe);
        if (friendly) { ElMessage.error(friendly); return; }
        const firstField = Object.keys(data.field_errors)[0];
        const firstMsg = Array.isArray(data.field_errors[firstField]) ? data.field_errors[firstField][0] : data.field_errors[firstField];
        ElMessage.error(`${firstMsg}`);
        return;
      }
      if (data.details?.non_field_errors?.length) {
        const friendly = extractConflictMessage(data.details.non_field_errors);
        ElMessage.error(friendly || `${data.details.non_field_errors[0]}`);
        return;
      }
      if (typeof data.message === 'string' && data.message.trim()) {
        ElMessage.error(data.message);
        return;
      }
      ElMessage.error(defaultMessage);
    }
  }
}
</script>

<style scoped>
.device-detail {
  min-height: 100vh;
  background-color: var(--bg-secondary);
}

/* Loading State */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: var(--space-4);
}

.loading-spinner {
  color: var(--cardiff-red);
}

.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Device Content */
.device-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--space-6);
  display: flex;
  flex-direction: column;
  gap: var(--space-8);
}

/* Hero Section */
.device-hero {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: var(--space-8);
  background: white;
  border-radius: var(--radius-xl);
  padding: var(--space-8);
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--cardiff-gray-200);
}

.hero-image {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--cardiff-gray-100);
  aspect-ratio: 4/3;
}

.device-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.device-image:hover {
  transform: scale(1.02);
}

.status-overlay {
  position: absolute;
  top: var(--space-4);
  right: var(--space-4);
}

.hero-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.device-header {
  border-bottom: 1px solid var(--cardiff-gray-200);
  padding-bottom: var(--space-4);
}

.device-title {
  font-family: var(--font-family-heading);
  font-size: var(--text-4xl);
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
  line-height: 1.2;
}

.device-meta {
  display: flex;
  gap: var(--space-4);
  align-items: center;
}

.device-category {
  background: var(--cardiff-red-100);
  color: var(--cardiff-red-700);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 500;
}

.device-id {
  color: var(--text-tertiary);
  font-size: var(--text-sm);
  font-family: monospace;
}

.device-description {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

.device-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: var(--space-4);
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.stat-label {
  font-size: var(--text-sm);
  color: var(--text-tertiary);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.stat-value {
  font-size: var(--text-base);
  color: var(--text-primary);
  font-weight: 600;
}

.hero-actions {
  display: flex;
  gap: var(--space-4);
  flex-wrap: wrap;
}

/* Status Badges */
.status-badge {
  display: inline-flex;
  align-items: center;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-available {
  background: var(--color-success);
  color: white;
}

.status-booked {
  background: var(--color-warning);
  color: white;
}

.status-maintenance {
  background: var(--cardiff-gray-600);
  color: white;
}

.status-unavailable {
  background: var(--color-error);
  color: white;
}

/* Add a warning accent when there are bookings this month while status is available */
.status-warning {
  box-shadow: inset 0 0 0 2px rgba(245, 158, 11, 0.45);
}

/* Tabbed Interface */
.device-tabs {
  background: white;
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--cardiff-gray-200);
}

.tabs-header {
  display: flex;
  background: var(--cardiff-gray-50);
  border-bottom: 1px solid var(--cardiff-gray-200);
}

.tab-button {
  flex: 1;
  padding: var(--space-4) var(--space-6);
  background: none;
  border: none;
  font-family: var(--font-family-base);
  font-size: var(--text-base);
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
  border-bottom: 3px solid transparent;
}

.tab-button:hover {
  background: var(--cardiff-gray-100);
  color: var(--text-primary);
}

.tab-button.active {
  background: white;
  color: var(--cardiff-red);
  border-bottom-color: var(--cardiff-red);
}

.tab-content {
  padding: var(--space-8);
}

.tab-panel {
  min-height: 300px;
}

/* Details Tab */
.details-grid {
  display: grid;
  gap: var(--space-8);
}

.detail-section h3 {
  font-family: var(--font-family-heading);
  font-size: var(--text-2xl);
  color: var(--text-primary);
  margin-bottom: var(--space-4);
  border-bottom: 2px solid var(--cardiff-red-200);
  padding-bottom: var(--space-2);
}

.detail-list {
  display: grid;
  gap: var(--space-3);
}

.detail-item {
  display: grid;
  grid-template-columns: 150px 1fr;
  gap: var(--space-4);
  padding: var(--space-3);
  border-radius: var(--radius-md);
  background: var(--cardiff-gray-50);
}

.detail-label {
  font-weight: 600;
  color: var(--text-secondary);
}

.detail-value {
  color: var(--text-primary);
}

.description-text {
  font-size: var(--text-base);
  line-height: 1.6;
  color: var(--text-secondary);
  margin: 0;
}

/* Availability Tab */
.availability-section h3 {
  font-family: var(--font-family-heading);
  font-size: var(--text-2xl);
  color: var(--text-primary);
  margin-bottom: var(--space-4);
  border-bottom: 2px solid var(--cardiff-red-200);
  padding-bottom: var(--space-2);
}

.calendar-container {
  margin-bottom: var(--space-6);
}

.availability-calendar {
  width: 100%;
  border: 1px solid var(--cardiff-gray-200);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.calendar-day {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2);
}

.day-number {
  font-weight: 600;
  color: var(--text-primary);
}

.availability-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.availability-indicator.available {
  background: var(--color-success);
}

.availability-indicator.booked {
  background: var(--color-warning);
}

.availability-indicator.maintenance {
  background: var(--color-error);
}

.availability-legend {
  display: flex;
  justify-content: center;
  gap: var(--space-6);
  padding: var(--space-4);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.legend-color.available {
  background: var(--color-success);
}

.legend-color.booked {
  background: var(--color-warning);
}

.legend-color.maintenance {
  background: var(--color-error);
}

/* Booking Section */
.booking-section {
  background: white;
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--cardiff-gray-200);
}

.booking-form {
  padding: var(--space-8);
}

.reservation-form {
  max-width: none;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: var(--space-8);
}

.form-section h3 {
  font-family: var(--font-family-heading);
  font-size: var(--text-2xl);
  color: var(--text-primary);
  margin-bottom: var(--space-6);
  border-bottom: 2px solid var(--cardiff-red-200);
  padding-bottom: var(--space-2);
}

.full-width {
  width: 100%;
}

.form-help {
  font-size: var(--text-sm);
  color: var(--text-tertiary);
  margin-top: var(--space-2);
  line-height: 1.4;
}

/* Booking Summary */
.booking-summary {
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  margin-bottom: var(--space-6);
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-3) 0;
  border-bottom: 1px solid var(--cardiff-gray-200);
}

.summary-item:last-child {
  border-bottom: none;
}

.summary-label {
  font-weight: 600;
  color: var(--text-secondary);
}

.summary-value {
  color: var(--text-primary);
  font-weight: 500;
}

/* Booking Notice */
.booking-notice {
  display: flex;
  gap: var(--space-4);
  padding: var(--space-4);
  background: var(--cardiff-red-50);
  border: 1px solid var(--cardiff-red-200);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-6);
}

.notice-icon {
  font-size: var(--text-xl);
  flex-shrink: 0;
}

.notice-content p {
  margin: 0 0 var(--space-2) 0;
  font-weight: 600;
  color: var(--text-primary);
}

.notice-content ul {
  margin: 0;
  padding-left: var(--space-4);
  color: var(--text-secondary);
}

.notice-content li {
  margin-bottom: var(--space-1);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-4);
  padding-top: var(--space-6);
  border-top: 1px solid var(--cardiff-gray-200);
}

/* Unavailable Notice */
.unavailable-notice {
  background: white;
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--cardiff-gray-200);
}

.unavailable-notice .notice-content {
  display: flex;
  align-items: center;
  gap: var(--space-6);
  padding: var(--space-8);
}

.unavailable-notice .notice-icon {
  font-size: 3rem;
  flex-shrink: 0;
}

.unavailable-notice .notice-text h3 {
  font-family: var(--font-family-heading);
  font-size: var(--text-2xl);
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
}

.unavailable-notice .notice-text p {
  font-size: var(--text-base);
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

/* Enhanced Reservation Modal */
.reservation-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.reservation-modal {
  background: white;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  width: 90%;
  max-width: 800px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid var(--cardiff-gray-200);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-6);
  border-bottom: 1px solid var(--cardiff-gray-200);
  background: var(--cardiff-gray-50);
}

.modal-header h2 {
  font-family: var(--font-family-heading);
  font-size: var(--text-2xl);
  color: var(--text-primary);
  margin: 0;
}

.modal-content {
  flex-grow: 1;
  overflow-y: auto;
  padding: var(--space-6);
}

/* Responsive Design */
@media (max-width: 1024px) {
  .device-hero {
    grid-template-columns: 1fr;
    gap: var(--space-6);
  }
  
  .form-grid {
    grid-template-columns: 1fr;
    gap: var(--space-6);
  }
  
  .device-content {
    padding: var(--space-4);
    gap: var(--space-6);
  }
}

@media (max-width: 768px) {
  .device-title {
    font-size: var(--text-3xl);
  }
  
  .device-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-2);
  }
  
  .hero-actions {
    flex-direction: column;
  }
  
  .tabs-header {
    flex-direction: column;
  }
  
  .tab-button {
    text-align: left;
    border-bottom: none;
    border-left: 3px solid transparent;
  }
  
  .tab-button.active {
    border-left-color: var(--cardiff-red);
    border-bottom: none;
  }
  
  .detail-item {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .unavailable-notice .notice-content {
    flex-direction: column;
    text-align: center;
    gap: var(--space-4);
  }
}

@media (max-width: 480px) {
  .device-content {
    padding: var(--space-3);
    gap: var(--space-4);
  }
  
  .device-hero,
  .tab-content,
  .booking-form {
    padding: var(--space-4);
  }
  
  .device-stats {
    grid-template-columns: 1fr;
  }
  
  .availability-legend {
    flex-direction: column;
    gap: var(--space-3);
  }
}

/* Element Plus Overrides */
:deep(.el-form-item__label) {
  font-weight: 600 !important;
  color: var(--text-primary) !important;
  margin-bottom: var(--space-2) !important;
}

:deep(.el-date-editor) {
  width: 100% !important;
}

:deep(.el-calendar) {
  border: none !important;
}

:deep(.el-calendar__header) {
  background: var(--cardiff-gray-50) !important;
  border-bottom: 1px solid var(--cardiff-gray-200) !important;
  padding: var(--space-4) !important;
}

:deep(.el-calendar__title) {
  color: var(--text-primary) !important;
  font-weight: 600 !important;
}

:deep(.el-calendar-day) {
  border: 1px solid var(--cardiff-gray-100) !important;
}

:deep(.el-calendar-day:hover) {
  background: var(--cardiff-red-50) !important;
}
</style>