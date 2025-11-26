<template>
  <div class="profile-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">Profile Settings</h1>
        <p class="page-description">
          Manage your account information and preferences
        </p>
      </div>
    </div>

    <!-- Profile Content -->
    <div class="profile-content">
      <!-- Profile Information Card -->
      <BaseCard class="profile-card">
        <template #header>
          <div class="card-header">
            <BaseIcon name="user" :size="24" class="header-icon" />
            <div class="header-text">
              <h2 class="card-title">Personal Information</h2>
              <p class="card-description">Update your basic profile information</p>
            </div>
          </div>
        </template>

        <!-- Loading State -->
        <div v-if="isLoading" class="loading-state">
          <BaseSkeleton height="60px" class="skeleton-field" />
          <BaseSkeleton height="60px" class="skeleton-field" />
          <BaseSkeleton height="60px" class="skeleton-field" />
          <BaseSkeleton height="40px" width="120px" class="skeleton-button" />
        </div>

        <!-- Error Message -->
        <div v-else-if="error" class="error-message" role="alert">
          <BaseIcon name="alert-circle" :size="20" class="error-icon" />
          <span>{{ error }}</span>
          <button @click="clearError" class="error-close" aria-label="Dismiss error">
            <BaseIcon name="x" :size="16" />
          </button>
        </div>

        <!-- Success Message -->
        <div v-if="updateSuccess" class="success-message" role="alert">
          <BaseIcon name="check-circle" :size="20" class="success-icon" />
          <span>Profile updated successfully!</span>
          <button @click="updateSuccess = false" class="success-close" aria-label="Dismiss success message">
            <BaseIcon name="x" :size="16" />
          </button>
        </div>

        <!-- Profile Form -->
        <BaseForm v-if="!isLoading" @submit="handleUpdateProfile" class="profile-form">
          <div class="form-row">
            <BaseInput
              v-model="profileForm.first_name"
              type="text"
              label="First Name"
              placeholder="Enter your first name"
              required
              :disabled="isUpdating"
              :rules="[rules.required, rules.name]"
              autocomplete="given-name"
            />

            <BaseInput
              v-model="profileForm.last_name"
              type="text"
              label="Last Name"
              placeholder="Enter your last name"
              required
              :disabled="isUpdating"
              :rules="[rules.required, rules.name]"
              autocomplete="family-name"
            />
          </div>

          <BaseInput
            v-model="profileForm.email"
            type="email"
            label="Email Address"
            placeholder="Enter your email address"
            required
            :disabled="isUpdating"
            :rules="[rules.required, rules.email]"
            autocomplete="email"
            help-text="Changing your email will require verification"
          />

          <BaseInput
            v-model="profileForm.student_id"
            type="text"
            label="Student ID"
            placeholder="Enter your student ID (optional)"
            :disabled="isUpdating"
            :rules="[rules.studentId]"
            autocomplete="off"
            help-text="Leave blank if you are staff or external user"
          />

          <div class="form-actions">
            <BaseButton
              type="submit"
              variant="primary"
              :loading="isUpdating"
              :disabled="!isFormValid || !hasChanges"
            >
              Update Profile
            </BaseButton>

            <BaseButton
              type="button"
              variant="secondary"
              :disabled="isUpdating"
              @click="resetForm"
            >
              Reset Changes
            </BaseButton>
          </div>
        </BaseForm>
      </BaseCard>

      <!-- Account Security Card -->
      <BaseCard class="security-card">
        <template #header>
          <div class="card-header">
            <BaseIcon name="shield" :size="24" class="header-icon" />
            <div class="header-text">
              <h2 class="card-title">Account Security</h2>
              <p class="card-description">Manage your password and security settings</p>
            </div>
          </div>
        </template>

        <div class="security-content">
          <div class="security-item">
            <div class="security-info">
              <h3 class="security-title">Password</h3>
              <p class="security-description">
                Last changed: {{ formatDate(user?.last_password_change) }}
              </p>
            </div>
            <BaseButton
              variant="outline"
              @click="navigateToChangePassword"
              :disabled="isUpdating"
            >
              Change Password
            </BaseButton>
          </div>

          <div class="security-item">
            <div class="security-info">
              <h3 class="security-title">Email Verification</h3>
              <p class="security-description">
                <span v-if="user?.email_verified" class="verified-status">
                  <BaseIcon name="check-circle" :size="16" class="verified-icon" />
                  Email verified
                </span>
                <span v-else class="unverified-status">
                  <BaseIcon name="alert-circle" :size="16" class="unverified-icon" />
                  Email not verified
                </span>
              </p>
            </div>
            <BaseButton
              v-if="!user?.email_verified"
              variant="outline"
              @click="resendVerificationEmail"
              :loading="isResendingVerification"
            >
              Resend Verification
            </BaseButton>
          </div>
        </div>
      </BaseCard>

      <!-- Account Information Card -->
      <BaseCard class="info-card">
        <template #header>
          <div class="card-header">
            <BaseIcon name="info" :size="24" class="header-icon" />
            <div class="header-text">
              <h2 class="card-title">Account Information</h2>
              <p class="card-description">View your account details and activity</p>
            </div>
          </div>
        </template>

        <div class="info-content">
          <div class="info-item">
            <span class="info-label">Account Created:</span>
            <span class="info-value">{{ formatDate(user?.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Last Login:</span>
            <span class="info-value">{{ formatDate(user?.last_login) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Account Status:</span>
            <span class="info-value">
              <span v-if="user?.is_active" class="status-active">
                <BaseIcon name="check-circle" :size="16" class="status-icon" />
                Active
              </span>
              <span v-else class="status-inactive">
                <BaseIcon name="x-circle" :size="16" class="status-icon" />
                Inactive
              </span>
            </span>
          </div>
        </div>
      </BaseCard>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseForm from '@/components/ui/BaseForm.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseSkeleton from '@/components/ui/BaseSkeleton.vue'
import { useAuth } from '@/composables/useAuth'
import { useToast } from '@/composables/useToast'
import { api } from '@/api/index.js'

export default {
  name: 'ProfilePage',
  components: {
    BaseCard,
    BaseIcon,
    BaseForm,
    BaseInput,
    BaseButton,
    BaseSkeleton
  },
  setup() {
    const router = useRouter()
    const { user, updateProfile } = useAuth()
    const { showToast } = useToast()

    // State
    const isLoading = ref(true)
    const isUpdating = ref(false)
    const isResendingVerification = ref(false)
    const error = ref(null)
    const updateSuccess = ref(false)
    const originalProfile = ref({})

    // Form data
    const profileForm = ref({
      first_name: '',
      last_name: '',
      email: '',
      student_id: ''
    })

    // Validation rules
    const rules = {
      required: (value) => {
        if (!value || value.trim() === '') {
          return 'This field is required'
        }
        return true
      },
      name: (value) => {
        if (value && value.length < 2) {
          return 'Name must be at least 2 characters long'
        }
        if (value && !/^[a-zA-Z\s'-]+$/.test(value)) {
          return 'Name can only contain letters, spaces, hyphens, and apostrophes'
        }
        return true
      },
      email: (value) => {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
        if (!emailRegex.test(value)) {
          return 'Please enter a valid email address'
        }
        return true
      },
      studentId: (value) => {
        if (value && value.trim() !== '') {
          if (!/^[a-zA-Z0-9]{6,20}$/.test(value)) {
            return 'Student ID should be 6-20 characters long and contain only letters and numbers'
          }
        }
        return true
      }
    }

    // Computed properties
    const isFormValid = computed(() => {
      const form = profileForm.value
      return form.first_name.trim() !== '' && 
             form.last_name.trim() !== '' &&
             form.email.trim() !== '' &&
             rules.name(form.first_name) === true &&
             rules.name(form.last_name) === true &&
             rules.email(form.email) === true &&
             rules.studentId(form.student_id) === true
    })

    const hasChanges = computed(() => {
      const form = profileForm.value
      const original = originalProfile.value
      return form.first_name !== original.first_name ||
             form.last_name !== original.last_name ||
             form.email !== original.email ||
             form.student_id !== original.student_id
    })

    // Methods
    const loadProfile = async () => {
      try {
        isLoading.value = true
        error.value = null

        const profileData = await api.users.getProfile()
        
        const profile = {
          first_name: profileData.first_name || '',
          last_name: profileData.last_name || '',
          email: profileData.email || '',
          student_id: profileData.student_id || ''
        }

        profileForm.value = { ...profile }
        originalProfile.value = { ...profile }

      } catch (err) {
        console.error('Failed to load profile:', err)
        error.value = 'Failed to load profile information'
        showToast('Failed to load profile information', 'error')
      } finally {
        isLoading.value = false
      }
    }

    const handleUpdateProfile = async () => {
      if (!isFormValid.value || !hasChanges.value) {
        return
      }

      try {
        isUpdating.value = true
        error.value = null
        updateSuccess.value = false

        const updateData = {
          first_name: profileForm.value.first_name.trim(),
          last_name: profileForm.value.last_name.trim(),
          email: profileForm.value.email.trim().toLowerCase(),
          student_id: profileForm.value.student_id.trim() || null
        }

        await updateProfile(updateData)
        
        // Update original profile to reflect changes
        originalProfile.value = { ...profileForm.value }
        updateSuccess.value = true
        
        showToast('Profile updated successfully!', 'success')

      } catch (err) {
        console.error('Profile update failed:', err)
        
        if (err.response?.data?.message) {
          error.value = err.response.data.message
        } else if (err.response?.data?.email) {
          error.value = 'This email address is already in use'
        } else if (err.response?.data?.student_id) {
          error.value = 'This student ID is already in use'
        } else {
          error.value = 'Failed to update profile. Please try again.'
        }
        
        showToast('Failed to update profile', 'error')
      } finally {
        isUpdating.value = false
      }
    }

    const resetForm = () => {
      profileForm.value = { ...originalProfile.value }
      error.value = null
      updateSuccess.value = false
    }

    const navigateToChangePassword = () => {
      router.push('/profile/change-password')
    }

    const resendVerificationEmail = async () => {
      try {
        isResendingVerification.value = true
        
        // Call API to resend verification email
        await api.auth.resendVerificationEmail()
        
        showToast('Verification email sent! Please check your inbox.', 'success')
        
      } catch (err) {
        console.error('Failed to resend verification email:', err)
        showToast('Failed to send verification email', 'error')
      } finally {
        isResendingVerification.value = false
      }
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'Not available'
      
      try {
        const date = new Date(dateString)
        return date.toLocaleDateString('en-US', {
          year: 'numeric',
          month: 'long',
          day: 'numeric',
          hour: '2-digit',
          minute: '2-digit'
        })
      } catch {
        return 'Not available'
      }
    }

    const clearError = () => {
      error.value = null
    }

    // Watch for user changes
    watch(user, (newUser) => {
      if (newUser && !isLoading.value) {
        loadProfile()
      }
    }, { immediate: true })

    // Load profile on mount
    onMounted(() => {
      if (user.value) {
        loadProfile()
      }
    })

    return {
      // State
      user,
      isLoading,
      isUpdating,
      isResendingVerification,
      error,
      updateSuccess,
      profileForm,
      rules,
      
      // Computed
      isFormValid,
      hasChanges,
      
      // Methods
      handleUpdateProfile,
      resetForm,
      navigateToChangePassword,
      resendVerificationEmail,
      formatDate,
      clearError
    }
  }
}
</script>

<style scoped>
.profile-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1rem;
}

.page-header {
  margin-bottom: 2rem;
}

.header-content {
  text-align: center;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--cardiff-black);
  margin: 0 0 0.5rem 0;
  font-family: var(--font-heading);
}

.page-description {
  font-size: 1.125rem;
  color: var(--cardiff-gray-600);
  margin: 0;
  line-height: 1.5;
}

.profile-content {
  display: grid;
  gap: 2rem;
  grid-template-columns: 1fr;
}

.profile-card,
.security-card,
.info-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header-icon {
  color: var(--cardiff-red);
  flex-shrink: 0;
}

.header-text {
  flex: 1;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 0.25rem 0;
  font-family: var(--font-heading);
}

.card-description {
  font-size: 0.875rem;
  color: var(--cardiff-gray-600);
  margin: 0;
  line-height: 1.4;
}

.loading-state {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.skeleton-field {
  border-radius: 8px;
}

.skeleton-button {
  border-radius: 8px;
  margin-top: 0.5rem;
}

.error-message,
.success-message {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
}

.error-message {
  background: #FEF2F2;
  border: 1px solid #FECACA;
  color: #DC2626;
}

.success-message {
  background: #F0FDF4;
  border: 1px solid #BBF7D0;
  color: #166534;
}

.error-icon,
.success-icon {
  flex-shrink: 0;
}

.error-close,
.success-close {
  margin-left: auto;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.error-close {
  color: #DC2626;
}

.error-close:hover {
  background: rgba(220, 38, 38, 0.1);
}

.success-close {
  color: #166534;
}

.success-close:hover {
  background: rgba(22, 101, 52, 0.1);
}

.profile-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

.security-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.security-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem;
  border: 1px solid var(--cardiff-gray-200);
  border-radius: 8px;
}

.security-info {
  flex: 1;
}

.security-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 0.25rem 0;
}

.security-description {
  font-size: 0.875rem;
  color: var(--cardiff-gray-600);
  margin: 0;
  line-height: 1.4;
}

.verified-status {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: #166534;
  font-weight: 500;
}

.verified-icon {
  color: #16A34A;
}

.unverified-status {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: #DC2626;
  font-weight: 500;
}

.unverified-icon {
  color: #DC2626;
}

.info-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 1px solid var(--cardiff-gray-100);
}

.info-item:last-child {
  border-bottom: none;
}

.info-label {
  font-weight: 500;
  color: var(--cardiff-gray-700);
}

.info-value {
  color: var(--cardiff-black);
}

.status-active {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: #166534;
  font-weight: 500;
}

.status-inactive {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: #DC2626;
  font-weight: 500;
}

.status-icon {
  flex-shrink: 0;
}

/* Responsive Design */
@media (max-width: 768px) {
  .profile-page {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.75rem;
  }

  .page-description {
    font-size: 1rem;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .form-actions {
    flex-direction: column;
  }

  .security-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }

  .info-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
}

/* Focus styles for accessibility */
.error-close:focus,
.success-close:focus {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .profile-card,
  .security-card,
  .info-card {
    border: 2px solid var(--cardiff-black);
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .error-close,
  .success-close {
    transition: none;
  }
}
</style>