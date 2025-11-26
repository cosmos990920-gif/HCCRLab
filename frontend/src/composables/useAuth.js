import { ref, computed, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from './useToast'
import { TokenManager } from '@/api/index.js'

// Global authentication state
const authState = reactive({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
  tokenRefreshInProgress: false,
  lastActivity: null
})

export function useAuth() {
  const router = useRouter()
  const { showToast } = useToast()

  // Computed properties
  const user = computed(() => authState.user)
  const isAuthenticated = computed(() => authState.isAuthenticated)
  const isLoading = computed(() => authState.isLoading)
  const error = computed(() => authState.error)

  // Initialize authentication state
  const initAuth = async () => {
    try {
      authState.isLoading = true
      
      const accessToken = TokenManager.getAccessToken()
      const refreshToken = TokenManager.getRefreshToken()
      
      if (!accessToken && !refreshToken) {
        // No tokens available
        authState.isAuthenticated = false
        authState.user = null
        return
      }

      // Check if access token is valid
      if (accessToken && !TokenManager.isTokenExpired(accessToken)) {
        // Token is valid, fetch user data
        await fetchCurrentUser()
        return
      }

      // Try to refresh the token
      if (refreshToken && !TokenManager.isTokenExpired(refreshToken)) {
        try {
          await refreshAccessToken()
          await fetchCurrentUser()
          return
        } catch (error) {
          console.error('Token refresh failed:', error)
        }
      }

      // All tokens are invalid, clear auth state
      await logout(false)
      
    } catch (error) {
      console.error('Auth initialization failed:', error)
      authState.error = 'Failed to initialize authentication'
    } finally {
      authState.isLoading = false
    }
  }

  // Fetch current user data
  const fetchCurrentUser = async () => {
    try {
      // Import API dynamically to avoid circular dependencies
      const { api } = await import('@/api/index.js')
      const userData = await api.auth.getCurrentUser()
      
      authState.user = userData
      authState.isAuthenticated = true
      authState.error = null
      authState.lastActivity = new Date()
      
    } catch (error) {
      console.error('Failed to fetch current user:', error)
      authState.user = null
      authState.isAuthenticated = false
      throw error
    }
  }

  // Login function - Standard email/password authentication
  const login = async (credentials) => {
    try {
      authState.isLoading = true
      authState.error = null
      
      if (!credentials || !credentials.email || !credentials.password) {
        throw new Error('Email and password are required')
      }
      
      // Call login API
      const { api } = await import('@/api/index.js')
      const response = await api.auth.login(credentials)
      
      // Store tokens
      TokenManager.setTokens(response.access, response.refresh)
      
      // Fetch user data
      await fetchCurrentUser()
      
      showToast('Successfully signed in!', 'success')
      
      // Redirect to intended page or home
      const redirectTo = sessionStorage.getItem('auth_redirect') || '/'
      sessionStorage.removeItem('auth_redirect')
      router.push(redirectTo)
      
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Failed to sign in'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }



  // Refresh access token
  const refreshAccessToken = async () => {
    if (authState.tokenRefreshInProgress) {
      // Wait for ongoing refresh to complete
      return new Promise((resolve, reject) => {
        const checkRefresh = () => {
          if (!authState.tokenRefreshInProgress) {
            if (authState.isAuthenticated) {
              resolve()
            } else {
              reject(new Error('Token refresh failed'))
            }
          } else {
            setTimeout(checkRefresh, 100)
          }
        }
        checkRefresh()
      })
    }

    try {
      authState.tokenRefreshInProgress = true
      
      const newAccessToken = await TokenManager.refreshAccessToken()
      
      // Update user data if needed
      if (authState.isAuthenticated) {
        await fetchCurrentUser()
      }
      
      return newAccessToken
      
    } catch (error) {
      console.error('Token refresh failed:', error)
      await logout(false)
      throw error
    } finally {
      authState.tokenRefreshInProgress = false
    }
  }

  // Logout function
  const logout = async (showConfirmation = true) => {
    try {
      if (showConfirmation) {
        const confirmed = window.confirm('Are you sure you want to sign out?')
        if (!confirmed) return
      }

      authState.isLoading = true
      
      // Call logout API if authenticated
      if (authState.isAuthenticated) {
        try {
          const { api } = await import('@/api/index.js')
          await api.auth.logout()
        } catch (error) {
          console.error('Logout API call failed:', error)
          // Continue with local logout even if API call fails
        }
      }
      
      // Clear tokens and state
      TokenManager.clearTokens()
      authState.user = null
      authState.isAuthenticated = false
      authState.error = null
      authState.lastActivity = null

      // Clear any cached data
      const { getGlobalOfflineSync } = await import('./useOfflineSync.js')
      const offlineSync = getGlobalOfflineSync()
      offlineSync.clearAllOfflineData()

      if (showConfirmation) {
        showToast('Successfully signed out', 'info')
      }
      
      // Redirect to login page
      router.push('/login')
      
    } catch (err) {
      console.error('Logout error:', err)
      showToast('Error during sign out', 'error')
    } finally {
      authState.isLoading = false
    }
  }

  // Update user profile
  const updateProfile = async (profileData) => {
    try {
      const { api } = await import('@/api/index.js')
      const updatedUser = await api.users.updateProfile(profileData)
      
      // Update local user state
      authState.user = { ...authState.user, ...updatedUser }
      
      return updatedUser
    } catch (error) {
      console.error('Profile update failed:', error)
      throw error
    }
  }

  // Register new user
  const register = async (userData) => {
    try {
      authState.isLoading = true
      authState.error = null
      
      const { api } = await import('@/api/index.js')
      const response = await api.auth.register(userData)
      
      showToast('Registration successful! Please check your email to verify your account.', 'success')
      
      // Redirect to login page
      router.push('/login')
      
      return response
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Registration failed'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }

  // Request password reset
  const requestPasswordReset = async (email) => {
    try {
      authState.isLoading = true
      authState.error = null
      
      const { api } = await import('@/api/index.js')
      await api.auth.resetPassword(email)
      
      showToast('Password reset instructions have been sent to your email.', 'success')
      
      return true
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Failed to send password reset email'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }

  // Confirm password reset
  const confirmPasswordReset = async (token, newPassword) => {
    try {
      authState.isLoading = true
      authState.error = null
      
      const { api } = await import('@/api/index.js')
      await api.auth.confirmPasswordReset(token, newPassword)
      
      showToast('Password reset successfully! You can now sign in with your new password.', 'success')
      
      // Redirect to login page
      router.push('/login')
      
      return true
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Failed to reset password'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }

  // Verify email
  const verifyEmail = async (token) => {
    try {
      authState.isLoading = true
      authState.error = null
      
      const { api } = await import('@/api/index.js')
      await api.auth.verifyEmail(token)
      
      showToast('Email verified successfully! You can now sign in.', 'success')
      
      // Redirect to login page
      router.push('/login')
      
      return true
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Email verification failed'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }

  // Resend verification email
  const resendVerificationEmail = async () => {
    try {
      authState.isLoading = true
      authState.error = null
      
      const { api } = await import('@/api/index.js')
      await api.auth.resendVerificationEmail()
      
      showToast('Verification email sent! Please check your inbox.', 'success')
      
      return true
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Failed to send verification email'
      authState.error = errorMessage
      showToast(errorMessage, 'error')
      throw err
    } finally {
      authState.isLoading = false
    }
  }

  // Change password
  const changePassword = async (passwordData) => {
    try {
      const { api } = await import('@/api/index.js')
      await api.users.changePassword(passwordData)
      
      showToast('Password changed successfully', 'success')
    } catch (error) {
      console.error('Password change failed:', error)
      throw error
    }
  }

  // Check if user has specific permissions
  const hasPermission = (permission) => {
    if (!authState.isAuthenticated || !authState.user) return false
    
    switch (permission) {
      case 'admin':
        return authState.user.is_staff || authState.user.is_superuser
      case 'staff':
        return authState.user.is_staff
      case 'active':
        return authState.user.is_active
      default:
        return true
    }
  }

  // Check if user has any of the specified roles
  const hasAnyRole = (roles) => {
    if (!Array.isArray(roles)) roles = [roles]
    return roles.some(role => hasPermission(role))
  }

  // Require authentication for protected routes
  const requireAuth = (redirectTo = null) => {
    if (!authState.isAuthenticated) {
      // Store intended destination
      if (redirectTo) {
        sessionStorage.setItem('auth_redirect', redirectTo)
      }
      
      router.push('/login')
      return false
    }
    return true
  }

  // Require specific permission
  const requirePermission = (permission, redirectTo = '/') => {
    if (!requireAuth()) return false
    
    if (!hasPermission(permission)) {
      showToast('You do not have permission to access this resource', 'error')
      router.push(redirectTo)
      return false
    }
    
    return true
  }

  // Update last activity timestamp
  const updateActivity = () => {
    if (authState.isAuthenticated) {
      authState.lastActivity = new Date()
    }
  }

  // Check for session timeout
  const checkSessionTimeout = () => {
    if (!authState.isAuthenticated || !authState.lastActivity) return false
    
    const sessionTimeout = 30 * 60 * 1000 // 30 minutes
    const timeSinceActivity = Date.now() - authState.lastActivity.getTime()
    
    if (timeSinceActivity > sessionTimeout) {
      showToast('Your session has expired. Please sign in again.', 'warning')
      logout(false)
      return true
    }
    
    return false
  }

  // Clear error state
  const clearError = () => {
    authState.error = null
  }

  // Set up activity tracking
  const setupActivityTracking = () => {
    const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click']
    
    const activityHandler = () => {
      updateActivity()
    }
    
    events.forEach(event => {
      document.addEventListener(event, activityHandler, true)
    })
    
    // Check for session timeout every minute
    const timeoutInterval = setInterval(() => {
      checkSessionTimeout()
    }, 60000)
    
    return () => {
      events.forEach(event => {
        document.removeEventListener(event, activityHandler, true)
      })
      clearInterval(timeoutInterval)
    }
  }

  // Watch for authentication state changes
  watch(
    () => authState.isAuthenticated,
    (isAuth) => {
      if (isAuth) {
        updateActivity()
      }
    }
  )

  return {
    // State
    user,
    isAuthenticated,
    isLoading,
    error,
    lastActivity: computed(() => authState.lastActivity),
    
    // Authentication Methods
    initAuth,
    login,
    register,
    logout,
    requestPasswordReset,
    confirmPasswordReset,
    verifyEmail,
    resendVerificationEmail,
    
    // Token Management
    refreshAccessToken,
    
    // Profile Management
    updateProfile,
    changePassword,
    
    // Authorization
    hasPermission,
    hasAnyRole,
    requireAuth,
    requirePermission,
    
    // Session Management
    updateActivity,
    checkSessionTimeout,
    setupActivityTracking,
    clearError,
    
    // Utilities
    fetchCurrentUser
  }
}