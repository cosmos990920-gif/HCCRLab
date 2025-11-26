<template>
  <div class="login-page">
    <!-- Background Pattern -->
    <div class="login-background">
      <div class="pattern-overlay"></div>
    </div>

    <!-- Login Container -->
    <div class="login-container">
      <!-- Cardiff University Branding -->
      <div class="login-header">
        <h1 class="login-title">Equipment Portal</h1>
        <p class="login-subtitle">Sign in with your university credentials</p>
      </div>

      <!-- Login Card -->
      <div class="login-card">
        <div class="card-header">
          <h2 class="card-title">Welcome Back</h2>
          <p class="card-description">
            Enter your email and password to access your account
          </p>
        </div>

        <!-- Error Message -->
        <div v-if="error" class="error-message" role="alert">
          <BaseIcon name="alert-circle" :size="20" class="error-icon" />
          <span>{{ error }}</span>
          <button @click="clearError" class="error-close" aria-label="Dismiss error">
            <BaseIcon name="x" :size="16" />
          </button>
        </div>

        <!-- Login Form -->
        <BaseForm @submit="handleLogin" class="login-form">
          <BaseInput
            v-model="loginForm.email"
            type="email"
            label="Email Address"
            placeholder="Enter your email address"
            required
            :disabled="isLoading"
            :rules="[rules.required, rules.email]"
            autocomplete="email"
          />

          <BaseInput
            v-model="loginForm.password"
            type="password"
            label="Password"
            placeholder="Enter your password"
            required
            :disabled="isLoading"
            :rules="[rules.required]"
            autocomplete="current-password"
          />

          <div class="form-actions">
            <BaseButton
              type="submit"
              variant="primary"
              size="lg"
              :loading="isLoading"
              :disabled="!isFormValid"
              full-width
            >
              Sign In
            </BaseButton>

            <!-- Removed password reset functionality -->
          </div>
        </BaseForm>

        <!-- Registration functionality removed - users are created by administrators -->

        <!-- Additional Information -->
        <div class="login-footer">
          <div class="info-section">
            <div class="help-section">
              <h4 class="help-title">Need Help?</h4>
              <ul class="help-links">
                <li>
                  <a href="https://intranet.cardiff.ac.uk/students/it-support" 
                     target="_blank" 
                     rel="noopener noreferrer"
                     class="help-link">
                    IT Support for Students
                    <BaseIcon name="external-link" :size="14" class="external-icon" />
                  </a>
                </li>
                <li>
                  <a href="https://intranet.cardiff.ac.uk/staff/it-support" 
                     target="_blank" 
                     rel="noopener noreferrer"
                     class="help-link">
                    IT Support for Staff
                    <BaseIcon name="external-link" :size="14" class="external-icon" />
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- Footer -->
      <div class="login-page-footer">
        <p class="footer-text">
          © {{ currentYear }} Cardiff University. All rights reserved.
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'
import BaseForm from '@/components/ui/BaseForm.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { useAuth } from '@/composables/useAuth'

export default {
  name: 'Login',
  components: {
    BaseIcon,
    BaseForm,
    BaseInput,
    BaseButton
  },
  setup() {
    const { login, isLoading, error, clearError } = useAuth()

    // Form data
    const loginForm = ref({
      email: '',
      password: ''
    })

    // Validation rules
    const rules = {
      required: (value) => {
        if (!value || value.trim() === '') {
          return 'This field is required'
        }
        return true
      },
      email: (value) => {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
        if (!emailRegex.test(value)) {
          return 'Please enter a valid email address'
        }
        return true
      }
    }

    // Computed properties
    const currentYear = computed(() => new Date().getFullYear())
    
    const isFormValid = computed(() => {
      return loginForm.value.email.trim() !== '' && 
             loginForm.value.password.trim() !== '' &&
             rules.email(loginForm.value.email) === true
    })

    // Methods
    const handleLogin = async () => {
      if (!isFormValid.value) {
        return
      }

      try {
        await login({
          email: loginForm.value.email.trim(),
          password: loginForm.value.password
        })
      } catch (err) {
        // Error is handled by useAuth composable
        console.error('Login failed:', err)
      }
    }

    return {
      loginForm,
      rules,
      handleLogin,
      isLoading,
      error,
      clearError,
      currentYear,
      isFormValid
    }
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  padding: 2rem 1rem;
}

.login-background {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, var(--cardiff-red) 0%, #8B1538 100%);
  z-index: -2;
}

.pattern-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 25% 25%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 75% 75%, rgba(255, 255, 255, 0.05) 0%, transparent 50%);
  background-size: 100px 100px;
  z-index: -1;
}

.login-container {
  width: 100%;
  max-width: 28rem;
  z-index: 1;
}

.login-header {
  text-align: center;
  margin-bottom: 2rem;
}

.university-logo {
  height: 4rem;
  width: auto;
  margin-bottom: 1rem;
  filter: brightness(0) invert(1);
}

.login-title {
  font-size: 2rem;
  font-weight: 700;
  color: white;
  margin: 0 0 0.5rem 0;
  font-family: var(--font-heading);
}

.login-subtitle {
  font-size: 1.125rem;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
  line-height: 1.5;
}

.login-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  padding: 2rem;
  margin-bottom: 1.5rem;
}

.card-header {
  text-align: center;
  margin-bottom: 2rem;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 0.5rem 0;
  font-family: var(--font-heading);
}

.card-description {
  font-size: 1rem;
  color: var(--cardiff-gray-600);
  margin: 0;
  line-height: 1.5;
}

.error-message {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
  color: #DC2626;
}

.error-icon {
  flex-shrink: 0;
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

.login-form {
  margin-bottom: 1.5rem;
}

.form-actions {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 1.5rem;
}

.form-links {
  text-align: center;
}

.forgot-password-link {
  color: var(--cardiff-red);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
  transition: color 0.2s ease;
}

.forgot-password-link:hover {
  color: var(--cardiff-red-dark);
  text-decoration: underline;
}

.registration-section {
  text-align: center;
  padding: 1.5rem 0;
  border-top: 1px solid var(--cardiff-gray-200);
  margin-bottom: 1.5rem;
}

.registration-text {
  font-size: 0.875rem;
  color: var(--cardiff-gray-600);
  margin: 0;
}

.registration-link {
  color: var(--cardiff-red);
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s ease;
}

.registration-link:hover {
  color: var(--cardiff-red-dark);
  text-decoration: underline;
}

.login-footer {
  border-top: 1px solid var(--cardiff-gray-200);
  padding-top: 1.5rem;
}

.info-section {
  text-align: center;
}

.info-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 1rem 0;
}

.help-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.help-link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--cardiff-red);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
  transition: color 0.2s ease;
}

.help-link:hover {
  color: var(--cardiff-red-dark);
  text-decoration: underline;
}

.external-icon {
  flex-shrink: 0;
}

.test-accounts {
  background: #F8F9FA;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
  text-align: left;
}

.test-account {
  margin-bottom: 1rem;
}

.test-account:last-child {
  margin-bottom: 0;
}

.test-account strong {
  color: var(--cardiff-red);
  display: block;
  margin-bottom: 0.5rem;
}

.account-details {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  font-family: 'Courier New', monospace;
  font-size: 0.875rem;
  color: var(--cardiff-gray-700);
  background: white;
  padding: 0.5rem;
  border-radius: 4px;
  border: 1px solid var(--cardiff-gray-200);
}

.help-section {
  margin-top: 1.5rem;
}

.help-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--cardiff-black);
  margin: 0 0 0.75rem 0;
}

.login-page-footer {
  text-align: center;
}

.footer-text {
  font-size: 0.875rem;
  color: rgba(255, 255, 255, 0.8);
  margin: 0;
}

/* Responsive Design */
@media (max-width: 640px) {
  .login-page {
    padding: 1rem;
  }

  .login-card {
    padding: 1.5rem;
  }

  .login-title {
    font-size: 1.75rem;
  }

  .login-subtitle {
    font-size: 1rem;
  }

  .university-logo {
    height: 3rem;
  }

  .help-links {
    align-items: center;
  }
}

/* Focus styles for accessibility */
.help-link:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
  border-radius: 4px;
}

.error-close:focus {
  outline: 2px solid #DC2626;
  outline-offset: 2px;
}

.forgot-password-link:focus,
.registration-link:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
  border-radius: 4px;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .login-card {
    border: 2px solid var(--cardiff-black);
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .help-link {
    transition: none;
  }
  
  .forgot-password-link,
  .registration-link {
    transition: none;
  }
}
</style>
