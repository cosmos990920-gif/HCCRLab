<template>
  <div class="change-password-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-content">
        <BaseButton
          variant="ghost"
          @click="goBack"
          class="back-button"
          aria-label="Go back to profile"
        >
          <BaseIcon name="arrow-left" :size="20" />
          Back to Profile
        </BaseButton>
        
        <h1 class="page-title">Change Password</h1>
        <p class="page-description">
          Update your password to keep your account secure
        </p>
      </div>
    </div>

    <!-- Change Password Content -->
    <div class="password-content">
      <BaseCard class="password-card">
        <template #header>
          <div class="card-header">
            <BaseIcon name="lock" :size="24" class="header-icon" />
            <div class="header-text">
              <h2 class="card-title">Update Password</h2>
              <p class="card-description">Enter your current password and choose a new one</p>
            </div>
          </div>
        </template>

        <!-- Error Message -->
        <div v-if="error" class="error-message" role="alert">
          <BaseIcon name="alert-circle" :size="20" class="error-icon" />
          <span>{{ error }}</span>
          <button @click="clearError" class="error-close" aria-label="Dismiss error">
            <BaseIcon name="x" :size="16" />
          </button>
        </div>

        <!-- Success Message -->
        <div v-if="changeSuccess" class="success-message" role="alert">
          <BaseIcon name="check-circle" :size="20" class="success-icon" />
          <div class="success-content">
            <h3 class="success-title">Password Changed Successfully!</h3>
            <p class="success-text">
              Your password has been updated. You can now use your new password to sign in.
            </p>
          </div>
        </div>

        <!-- Password Change Form -->
        <BaseForm v-if="!changeSuccess" @submit="handleChangePassword" class="password-form">
          <BaseInput
            v-model="passwordForm.current_password"
            type="password"
            label="Current Password"
            placeholder="Enter your current password"
            required
            :disabled="isChanging"
            :rules="[rules.required]"
            autocomplete="current-password"
            help-text="Enter the password you currently use to sign in"
          />

          <BaseInput
            v-model="passwordForm.new_password"
            type="password"
            label="New Password"
            placeholder="Create a strong new password"
            required
            :disabled="isChanging"
            :rules="[rules.required, rules.password]"
            autocomplete="new-password"
            help-text="At least 8 characters with uppercase, lowercase, number, and special character"
          />

          <BaseInput
            v-model="passwordForm.confirm_password"
            type="password"
            label="Confirm New Password"
            placeholder="Confirm your new password"
            required
            :disabled="isChanging"
            :rules="[rules.required, rules.confirmPassword]"
            autocomplete="new-password"
          />

          <!-- Password Strength Indicator -->
          <div v-if="passwordForm.new_password" class="password-strength">
            <div class="strength-header">
              <span class="strength-label">Password Strength:</span>
              <span :class="['strength-level', `strength-${passwordStrength.level}`]">
                {{ passwordStrength.text }}
              </span>
            </div>
            <div class="strength-bar">
              <div 
                :class="['strength-fill', `strength-${passwordStrength.level}`]"
                :style="{ width: `${passwordStrength.percentage}%` }"
              ></div>
            </div>
            <ul class="strength-requirements">
              <li :class="{ 'requirement-met': passwordChecks.length }">
                <BaseIcon :name="passwordChecks.length ? 'check' : 'x'" :size="14" />
                At least 8 characters
              </li>
              <li :class="{ 'requirement-met': passwordChecks.uppercase }">
                <BaseIcon :name="passwordChecks.uppercase ? 'check' : 'x'" :size="14" />
                One uppercase letter
              </li>
              <li :class="{ 'requirement-met': passwordChecks.lowercase }">
                <BaseIcon :name="passwordChecks.lowercase ? 'check' : 'x'" :size="14" />
                One lowercase letter
              </li>
              <li :class="{ 'requirement-met': passwordChecks.number }">
                <BaseIcon :name="passwordChecks.number ? 'check' : 'x'" :size="14" />
                One number
              </li>
              <li :class="{ 'requirement-met': passwordChecks.special }">
                <BaseIcon :name="passwordChecks.special ? 'check' : 'x'" :size="14" />
                One special character
              </li>
            </ul>
          </div>

          <div class="form-actions">
            <BaseButton
              type="submit"
              variant="primary"
              :loading="isChanging"
              :disabled="!isFormValid"
            >
              Change Password
            </BaseButton>

            <BaseButton
              type="button"
              variant="secondary"
              :disabled="isChanging"
              @click="resetForm"
            >
              Clear Form
            </BaseButton>
          </div>
        </BaseForm>

        <!-- Success Actions -->
        <div v-if="changeSuccess" class="success-actions">
          <BaseButton
            variant="primary"
            @click="goBack"
          >
            Return to Profile
          </BaseButton>
        </div>
      </BaseCard>

      <!-- Security Tips Card -->
      <BaseCard class="tips-card">
        <template #header>
          <div class="card-header">
            <BaseIcon name="shield-check" :size="24" class="header-icon" />
            <div class="header-text">
              <h2 class="card-title">Password Security Tips</h2>
              <p class="card-description">Keep your account secure with these best practices</p>
            </div>
          </div>
        </template>

        <div class="tips-content">
          <div class="tip-item">
            <BaseIcon name="check-circle" :size="20" class="tip-icon" />
            <div class="tip-text">
              <h3 class="tip-title">Use a Strong Password</h3>
              <p class="tip-description">
                Combine uppercase and lowercase letters, numbers, and special characters
              </p>
            </div>
          </div>

          <div class="tip-item">
            <BaseIcon name="check-circle" :size="20" class="tip-icon" />
            <div class="tip-text">
              <h3 class="tip-title">Make it Unique</h3>
              <p class="tip-description">
                Don't reuse passwords from other accounts or services
              </p>
            </div>
          </div>

          <div class="tip-item">
            <BaseIcon name="check-circle" :size="20" class="tip-icon" />
            <div class="tip-text">
              <h3 class="tip-title">Keep it Private</h3>
              <p class="tip-description">
                Never share your password or write it down where others can see it
              </p>
            </div>
          </div>

          <div class="tip-item">
            <BaseIcon name="check-circle" :size="20" class="tip-icon" />
            <div class="tip-text">
              <h3 class="tip-title">Update Regularly</h3>
              <p class="tip-description">
                Change your password periodically, especially if you suspect it may be compromised
              </p>
            </div>
          </div>
        </div>
      </BaseCard>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseForm from '@/components/ui/BaseForm.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { useAuth } from '@/composables/useAuth'
import { useToast } from '@/composables/useToast'

export default {
  name: 'ChangePasswordPage',
  components: {
    BaseCard,
    BaseIcon,
    BaseForm,
    BaseInput,
    BaseButton
  },
  setup() {
    const router = useRouter()
    const { changePassword } = useAuth()
    const { showToast } = useToast()

    // State
    const isChanging = ref(false)
    const error = ref(null)
    const changeSuccess = ref(false)

    // Form data
    const passwordForm = ref({
      current_password: '',
      new_password: '',
      confirm_password: ''
    })

    // Validation rules
    const rules = {
      required: (value) => {
        if (!value || value.trim() === '') {
          return 'This field is required'
        }
        return true
      },
      password: (value) => {
        if (value.length < 8) {
          return 'Password must be at least 8 characters long'
        }
        if (!/(?=.*[a-z])/.test(value)) {
          return 'Password must contain at least one lowercase letter'
        }
        if (!/(?=.*[A-Z])/.test(value)) {
          return 'Password must contain at least one uppercase letter'
        }
        if (!/(?=.*\d)/.test(value)) {
          return 'Password must contain at least one number'
        }
        if (!/(?=.*[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?])/.test(value)) {
          return 'Password must contain at least one special character'
        }
        return true
      },
      confirmPassword: (value) => {
        if (value !== passwordForm.value.new_password) {
          return 'Passwords do not match'
        }
        return true
      }
    }

    // Password strength checking
    const passwordChecks = computed(() => {
      const password = passwordForm.value.new_password
      return {
        length: password.length >= 8,
        uppercase: /(?=.*[A-Z])/.test(password),
        lowercase: /(?=.*[a-z])/.test(password),
        number: /(?=.*\d)/.test(password),
        special: /(?=.*[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?])/.test(password)
      }
    })

    const passwordStrength = computed(() => {
      const checks = passwordChecks.value
      const score = Object.values(checks).filter(Boolean).length
      
      if (score === 0) {
        return { level: 'none', text: 'No password', percentage: 0 }
      } else if (score <= 2) {
        return { level: 'weak', text: 'Weak', percentage: 25 }
      } else if (score <= 3) {
        return { level: 'fair', text: 'Fair', percentage: 50 }
      } else if (score <= 4) {
        return { level: 'good', text: 'Good', percentage: 75 }
      } else {
        return { level: 'strong', text: 'Strong', percentage: 100 }
      }
    })

    // Computed properties
    const isFormValid = computed(() => {
      const form = passwordForm.value
      return form.current_password.trim() !== '' && 
             form.new_password.trim() !== '' &&
             form.confirm_password.trim() !== '' &&
             rules.password(form.new_password) === true &&
             rules.confirmPassword(form.confirm_password) === true
    })

    // Methods
    const handleChangePassword = async () => {
      if (!isFormValid.value) {
        return
      }

      try {
        isChanging.value = true
        error.value = null

        const passwordData = {
          current_password: passwordForm.value.current_password,
          new_password: passwordForm.value.new_password
        }

        await changePassword(passwordData)
        
        changeSuccess.value = true
        showToast('Password changed successfully!', 'success')

      } catch (err) {
        console.error('Password change failed:', err)
        
        if (err.response?.data?.message) {
          error.value = err.response.data.message
        } else if (err.response?.data?.current_password) {
          error.value = 'Current password is incorrect'
        } else if (err.response?.data?.new_password) {
          error.value = 'New password does not meet requirements'
        } else {
          error.value = 'Failed to change password. Please try again.'
        }
        
        showToast('Failed to change password', 'error')
      } finally {
        isChanging.value = false
      }
    }

    const resetForm = () => {
      passwordForm.value = {
        current_password: '',
        new_password: '',
        confirm_password: ''
      }
      error.value = null
    }

    const goBack = () => {
      router.push('/profile')
    }

    const clearError = () => {
      error.value = null
    }

    return {
      // State
      isChanging,
      error,
      changeSuccess,
      passwordForm,
      rules,
      
      // Computed
      isFormValid,
      passwordChecks,
      passwordStrength,
      
      // Methods
      handleChangePassword,
      resetForm,
      goBack,
      clearError
    }
  }
}
</script>

<style scoped>
.change-password-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 2rem 1rem;
}

.page-header {
  margin-bottom: 2rem;
}

.header-content {
  text-align: center;
}

.back-button {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
  color: var(--cardiff-red);
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s ease;
}

.back-button:hover {
  color: var(--cardiff-red-dark);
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

.password-content {
  display: grid;
  gap: 2rem;
  grid-template-columns: 1fr;
}

.password-card,
.tips-card {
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

.error-message,
.success-message {
  display: flex;
  align-items: flex-start;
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
  margin-top: 0.125rem;
}

.success-content {
  flex: 1;
}

.success-title {
  font-size: 1rem;
  font-weight: 600;
  margin: 0 0 0.5rem 0;
  color: #166534;
}

.success-text {
  font-size: 0.875rem;
  margin: 0;
  line-height: 1.4;
  color: #166534;
}

.error-close {
  margin-left: auto;
  background: none;
  border: none;
  color: #DC2626;
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.error-close:hover {
  background: rgba(220, 38, 38, 0.1);
}

.password-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.password-strength {
  margin-top: -0.5rem;
  padding: 1rem;
  background: var(--cardiff-gray-50);
  border-radius: 8px;
  border: 1px solid var(--cardiff-gray-200);
}

.strength-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.strength-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--cardiff-gray-700);
}

.strength-level {
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
}

.strength-level.strength-weak {
  color: #DC2626;
}

.strength-level.strength-fair {
  color: #F59E0B;
}

.strength-level.strength-good {
  color: #3B82F6;
}

.strength-level.strength-strong {
  color: #10B981;
}

.strength-bar {
  height: 4px;
  background: var(--cardiff-gray-200);
  border-radius: 2px;
  overflow: hidden;
  margin-bottom: 1rem;
}

.strength-fill {
  height: 100%;
  transition: width 0.3s ease, background-color 0.3s ease;
}

.strength-fill.strength-weak {
  background: #DC2626;
}

.strength-fill.strength-fair {
  background: #F59E0B;
}

.strength-fill.strength-good {
  background: #3B82F6;
}

.strength-fill.strength-strong {
  background: #10B981;
}

.strength-requirements {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 0.5rem;
}

.strength-requirements li {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  color: var(--cardiff-gray-600);
  transition: color 0.2s ease;
}

.strength-requirements li.requirement-met {
  color: #10B981;
}

.form-actions,
.success-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

.tips-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.tip-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.tip-icon {
  color: #10B981;
  flex-shrink: 0;
  margin-top: 0.125rem;
}

.tip-text {
  flex: 1;
}

.tip-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 0.25rem 0;
}

.tip-description {
  font-size: 0.875rem;
  color: var(--cardiff-gray-600);
  margin: 0;
  line-height: 1.4;
}

/* Responsive Design */
@media (max-width: 768px) {
  .change-password-page {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.75rem;
  }

  .page-description {
    font-size: 1rem;
  }

  .form-actions,
  .success-actions {
    flex-direction: column;
  }

  .strength-requirements {
    grid-template-columns: 1fr;
  }
}

/* Focus styles for accessibility */
.back-button:focus,
.error-close:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
  border-radius: 4px;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .password-card,
  .tips-card {
    border: 2px solid var(--cardiff-black);
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .back-button,
  .error-close,
  .strength-fill {
    transition: none;
  }
}
</style>