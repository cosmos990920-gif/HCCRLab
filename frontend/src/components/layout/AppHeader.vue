<template>
  <header class="app-header" role="banner">
    <div class="header-container">
      <!-- Logo and Brand -->
      <div class="header-brand">
        <router-link to="/" class="brand-link" aria-label="Cardiff University - Go to homepage">
          <img 
            src="/cardiff-logo.png" 
            alt="Cardiff University" 
            class="brand-logo"
          />
        </router-link>
      </div>

      <!-- Main Navigation -->
      <nav 
        id="main-navigation"
        class="header-nav" 
        :class="{ 'nav-open': mobileMenuOpen }"
        role="navigation"
        :aria-label="mobileMenuOpen ? 'Main navigation (expanded)' : 'Main navigation'"
      >
        <ul class="nav-list" role="menubar">
          <li class="nav-item" role="none">
            <router-link 
              to="/" 
              class="nav-link" 
              role="menuitem"
              :aria-current="$route.path === '/' ? 'page' : null"
              @click="closeMobileMenu"
            >
              <BaseIcon name="home" :size="18" class="nav-icon" aria-hidden="true" />
              <span class="nav-text">Home</span>
            </router-link>
          </li>
          <li class="nav-item" role="none">
            <router-link 
              to="/devices" 
              class="nav-link" 
              role="menuitem"
              :aria-current="$route.path === '/devices' ? 'page' : null"
              @click="closeMobileMenu"
            >
              <BaseIcon name="search" :size="18" class="nav-icon" aria-hidden="true" />
              <span class="nav-text">Browse Equipment</span>
            </router-link>
          </li>
          <li class="nav-item" role="none">
            <router-link 
              to="/my-reservations" 
              class="nav-link" 
              role="menuitem"
              :aria-current="$route.path === '/my-reservations' ? 'page' : null"
              @click="closeMobileMenu"
            >
              <BaseIcon name="calendar" :size="18" class="nav-icon" aria-hidden="true" />
              <span class="nav-text">My Bookings</span>
            </router-link>
          </li>
          <li class="nav-item" role="none">
            <router-link 
              to="/feedback" 
              class="nav-link" 
              role="menuitem"
              :aria-current="$route.path === '/feedback' ? 'page' : null"
              @click="closeMobileMenu"
            >
              <BaseIcon name="message" :size="18" class="nav-icon" aria-hidden="true" />
              <span class="nav-text">Report Issue</span>
            </router-link>
          </li>
        </ul>
      </nav>

      <!-- User Actions -->
      <div class="header-actions">
        <!-- Notifications -->
        <div class="notification-dropdown" v-if="isAuthenticated && user">
          <button 
            class="notification-btn" 
            @click="toggleNotifications"
            :aria-expanded="showNotifications"
            aria-haspopup="true"
            :aria-label="`Notifications${unreadCount > 0 ? ` (${unreadCount} unread)` : ''}`"
          >
            <BaseIcon name="bell" :size="20" class="notification-icon" aria-hidden="true" />
            <span v-if="unreadCount > 0" class="notification-badge" aria-hidden="true">{{ unreadCount }}</span>
          </button>
          
          <div 
            v-if="showNotifications" 
            class="notification-panel"
            role="menu"
            aria-label="Notifications menu"
          >
            <div class="notification-header">
              <h3 id="notifications-title">Notifications</h3>
              <button 
                @click="markAllAsRead" 
                class="mark-all-read"
                :disabled="unreadCount === 0"
                aria-label="Mark all notifications as read"
              >
                Mark all read
              </button>
            </div>
            <div class="notification-list" role="group" aria-labelledby="notifications-title">
              <div 
                v-for="notification in notifications" 
                :key="notification.id"
                class="notification-item"
                :class="{ 'unread': !notification.is_read }"
                role="menuitem"
                tabindex="0"
              >
                <p class="notification-message">{{ notification.message }}</p>
                <span class="notification-time">{{ formatTime(notification.created_at) }}</span>
              </div>
              <div v-if="notifications.length === 0" class="no-notifications" role="menuitem">
                No new notifications
              </div>
            </div>
          </div>
        </div>

        <!-- User Menu -->
        <div class="user-dropdown" v-if="user && user.username">
          <button 
            class="user-btn" 
            @click="toggleUserMenu"
            :aria-expanded="showUserMenu"
            aria-haspopup="true"
            :aria-label="`User menu for ${user.username}`"
          >
            <div class="user-avatar" aria-hidden="true">
              {{ user.username.charAt(0).toUpperCase() }}
            </div>
            <span class="user-name">{{ user.username }}</span>
            <span class="dropdown-arrow" aria-hidden="true">▼</span>
          </button>
          
          <div 
            v-if="showUserMenu" 
            class="user-menu"
            role="menu"
            aria-label="User account menu"
          >
            <div class="user-info" role="menuitem">
              <div class="user-name-full">{{ user.username }}</div>
              <div class="user-role">Student</div>
            </div>
            <hr class="menu-divider" role="separator">
            <button 
              class="menu-item" 
              @click="authLogout"
              role="menuitem"
              aria-label="Sign out of your account"
            >
              <BaseIcon name="logout" :size="16" class="menu-icon" aria-hidden="true" />
              Sign Out
            </button>
          </div>
        </div>

        <!-- Login Button -->
        <router-link v-else to="/login" class="login-btn">
          Sign In
        </router-link>

        <!-- Mobile Menu Toggle -->
        <button 
          class="mobile-menu-btn"
          @click="toggleMobileMenu"
          :aria-expanded="mobileMenuOpen"
          :aria-label="mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'"
          :class="{ 'menu-open': mobileMenuOpen }"
        >
          <span class="hamburger-line" :class="{ 'line-1': mobileMenuOpen }"></span>
          <span class="hamburger-line" :class="{ 'line-2': mobileMenuOpen }"></span>
          <span class="hamburger-line" :class="{ 'line-3': mobileMenuOpen }"></span>
          <span class="sr-only">{{ mobileMenuOpen ? 'Close' : 'Open' }} navigation menu</span>
        </button>
      </div>
    </div>

    <!-- Mobile Menu Overlay -->
    <div 
      v-if="mobileMenuOpen" 
      class="mobile-overlay" 
      @click="closeMobileMenu"
    ></div>
  </header>
</template>

<script>
import BaseIcon from '@/components/ui/BaseIcon.vue'
import { getCurrentInstance } from 'vue'
import { useKeyboardNavigation, useAnnouncements } from '@/composables/useAccessibility'
import { useAuth } from '@/composables/useAuth'

export default {
  name: 'AppHeader',
  components: {
    BaseIcon
  },
  data() {
    return {
      mobileMenuOpen: false,
      showNotifications: false,
      showUserMenu: false,
      notifications: [],
      unreadCount: 0
    }
  },
  setup() {
    const { announce } = useAnnouncements()
    const { user, isAuthenticated, logout } = useAuth()
    
    const handleLogout = async () => {
      // Close user menu first
      const instance = getCurrentInstance()
      if (instance) {
        instance.proxy.showUserMenu = false
      }
      // Call the auth logout function
      await logout(true)
    }

    return { 
      announce,
      user,
      isAuthenticated,
      authLogout: handleLogout
    }
  },
  mounted() {
    // Close dropdowns when clicking outside
    document.addEventListener('click', this.handleOutsideClick)
    document.addEventListener('keydown', this.handleGlobalKeydown)
    // 仅在已登录时加载通知，避免未授权时触发401导致的处理链错误
    try {
      const { useAuth } = require('@/composables/useAuth')
      const { isAuthenticated } = useAuth()
      if (isAuthenticated && isAuthenticated.value) {
        this.loadNotifications()
      }
    } catch (_) {
      // ignore
    }
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleOutsideClick)
    document.removeEventListener('keydown', this.handleGlobalKeydown)
  },
  methods: {
    toggleMobileMenu() {
      this.mobileMenuOpen = !this.mobileMenuOpen
      if (this.mobileMenuOpen) {
        document.body.style.overflow = 'hidden'
      } else {
        document.body.style.overflow = ''
      }
    },
    closeMobileMenu() {
      this.mobileMenuOpen = false
      document.body.style.overflow = ''
    },
    toggleNotifications() {
      this.showNotifications = !this.showNotifications
      this.showUserMenu = false
    },
    toggleUserMenu() {
      this.showUserMenu = !this.showUserMenu
      this.showNotifications = false
    },
    handleOutsideClick(event) {
      if (!event.target.closest('.notification-dropdown')) {
        this.showNotifications = false
      }
      if (!event.target.closest('.user-dropdown')) {
        this.showUserMenu = false
      }
    },
    async loadNotifications() {
      try {
        const { useNotificationService } = await import('@/api/services/notificationService')
        this.notificationService = useNotificationService()
        // 初始加载未读数量与最近通知
        const [unread, recent] = await Promise.all([
          this.notificationService.getUnreadCount({ showErrorToast: false }),
          this.notificationService.getRecentNotifications(24, { showErrorToast: false })
        ])
        this.unreadCount = unread.count || unread || 0
        this.notifications = recent.results || recent || []
      } catch (e) {
        console.error('Failed to load notifications from API:', e)
        this.unreadCount = 0
        this.notifications = []
      }
    },
    async markAllAsRead() {
      try {
        if (!this.notificationService) {
          const { useNotificationService } = await import('@/api/services/notificationService')
          this.notificationService = useNotificationService()
        }
        await this.notificationService.markAllAsRead({ showSuccessToast: false })
        this.notifications = (this.notifications || []).map(n => ({ ...n, is_read: true }))
        this.unreadCount = 0
      } catch (e) {
        console.error('Failed to mark all as read:', e)
      }
    },
    formatTime(timestamp) {
      const now = new Date()
      const diff = now - timestamp
      const minutes = Math.floor(diff / (1000 * 60))
      const hours = Math.floor(diff / (1000 * 60 * 60))
      
      if (minutes < 60) {
        return `${minutes}m ago`
      } else if (hours < 24) {
        return `${hours}h ago`
      } else {
        return timestamp.toLocaleDateString()
      }
    },

    handleGlobalKeydown(event) {
      // Close dropdowns on Escape
      if (event.key === 'Escape') {
        if (this.showNotifications) {
          this.showNotifications = false
          this.announce('Notifications menu closed')
        }
        if (this.showUserMenu) {
          this.showUserMenu = false
          this.announce('User menu closed')
        }
        if (this.mobileMenuOpen) {
          this.closeMobileMenu()
          this.announce('Navigation menu closed')
        }
      }
    }
  }
}
</script>

<style scoped>
.app-header {
  background: var(--cardiff-gray-900);
  border-bottom: 1px solid var(--cardiff-gray-800);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1rem;
  height: 4rem;
}

/* Brand */
.header-brand {
  flex-shrink: 0;
}

.brand-link {
  display: flex;
  align-items: center;
  text-decoration: none;
}

.brand-logo {
  height: 2.5rem;
  width: auto;
}

/* Navigation */
.header-nav {
  flex: 1;
  display: flex;
  justify-content: center;
  margin: 0 2rem;
}

.nav-list {
  display: flex;
  align-items: center;
  list-style: none;
  margin: 0;
  padding: 0;
  gap: 0.5rem;
}

.nav-item {
  position: relative;
}

.nav-divider {
  width: 1px;
  height: 1.5rem;
  background: #e5e7eb;
  margin: 0 0.5rem;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  text-decoration: none;
  color: var(--text-inverse);
  font-weight: 500;
  border-radius: 6px;
  transition: all 0.2s ease;
  position: relative;
}

.nav-link:hover {
  background: var(--cardiff-red-50);
  color: var(--cardiff-red);
}

.nav-link.router-link-active {
  background: var(--cardiff-red);
  color: var(--text-inverse);
}

.nav-icon {
  font-size: 1.1rem;
}

.nav-text {
  font-size: 0.875rem;
}



/* Header Actions */
.header-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

/* Notifications */
.notification-dropdown {
  position: relative;
}

.notification-btn {
  position: relative;
  background: none;
  border: none;
  padding: 0.5rem;
  border-radius: 50%;
  cursor: pointer;
  transition: background-color 0.2s ease;
  color: var(--text-inverse);
}

.notification-btn:hover,
.notification-btn:focus-visible {
  background: rgba(255, 255, 255, 0.08);
  color: var(--cardiff-red);
  outline: none;
}

.notification-icon {
  font-size: 1.25rem;
  color: currentColor;
}

.notification-badge {
  position: absolute;
  top: 0;
  right: 0;
  background: var(--cardiff-red);
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.125rem 0.375rem;
  border-radius: 10px;
  min-width: 1.25rem;
  text-align: center;
}

.notification-panel {
  position: absolute;
  top: 100%;
  right: 0;
  width: 20rem;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
  z-index: 200;
  margin-top: 0.5rem;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  border-bottom: 1px solid #f3f4f6;
}

.notification-header h3 {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
}

.mark-all-read {
  background: none;
  border: none;
  color: var(--cardiff-red);
  font-size: 0.875rem;
  cursor: pointer;
}

.notification-list {
  max-height: 20rem;
  overflow-y: auto;
}

.notification-item {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #f9fafb;
}

.notification-item.unread {
  background: rgba(216, 32, 39, 0.05);
  border-left: 3px solid var(--cardiff-red);
}

.notification-message {
  margin: 0 0 0.25rem 0;
  font-size: 0.875rem;
  line-height: 1.4;
}

.notification-time {
  font-size: 0.75rem;
  color: #6b7280;
}

.no-notifications {
  padding: 2rem 1rem;
  text-align: center;
  color: #6b7280;
  font-size: 0.875rem;
}

/* User Menu */
.user-dropdown {
  position: relative;
}

.user-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: none;
  border: none;
  padding: 0.5rem;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s ease;
  color: var(--text-inverse);
}

.user-btn:hover,
.user-btn:focus-visible {
  background: rgba(255, 255, 255, 0.08);
  outline: none;
}

.user-avatar {
  width: 2rem;
  height: 2rem;
  background: var(--cardiff-red);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.875rem;
}

.user-name {
  font-weight: 500;
  font-size: 0.875rem;
  color: var(--text-inverse);
  transition: color 0.2s ease;
}

.user-btn:hover .user-name,
.user-btn:focus-visible .user-name {
  color: var(--cardiff-red);
}

.dropdown-arrow {
  font-size: 0.75rem;
  color: #cbd5e1;
  transition: transform 0.2s ease;
}

.user-btn:hover .dropdown-arrow,
.user-btn:focus-visible .dropdown-arrow {
  color: var(--cardiff-red);
}

.user-menu {
  position: absolute;
  top: 100%;
  right: 0;
  width: 12rem;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
  z-index: 200;
  margin-top: 0.5rem;
}

.user-info {
  padding: 1rem;
}

.user-name-full {
  font-weight: 600;
  font-size: 0.875rem;
}

.user-role {
  font-size: 0.75rem;
  color: #6b7280;
  margin-top: 0.25rem;
}

.menu-divider {
  margin: 0;
  border: none;
  border-top: 1px solid #f3f4f6;
}

.menu-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
  font-size: 0.875rem;
  transition: background-color 0.2s ease;
}

.menu-item:hover {
  background: #f9fafb;
}

.menu-icon {
  font-size: 1rem;
}

/* Login Button */
.login-btn {
  background: var(--cardiff-red);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  text-decoration: none;
  font-weight: 500;
  font-size: 0.875rem;
  transition: all 0.2s ease;
}

.login-btn:hover {
  background: #ae1a20;
  transform: translateY(-1px);
}

/* Mobile Menu */
.mobile-menu-btn {
  display: none;
  flex-direction: column;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.25rem;
}

.hamburger-line {
  width: 100%;
  height: 2px;
  background: var(--text-inverse);
  margin: 2px 0;
  transition: all 0.3s ease;
  transform-origin: center;
}

/* Hamburger animation states */
.mobile-menu-btn.menu-open .hamburger-line.line-1 {
  transform: rotate(45deg) translate(5px, 5px);
}

.mobile-menu-btn.menu-open .hamburger-line.line-2 {
  opacity: 0;
}

.mobile-menu-btn.menu-open .hamburger-line.line-3 {
  transform: rotate(-45deg) translate(7px, -6px);
}

.mobile-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 150;
}

/* Responsive Design */
@media (max-width: 768px) {
  .header-nav {
    position: fixed;
    top: 4rem;
    left: 0;
    right: 0;
    background: white;
    border-bottom: 1px solid #e5e7eb;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    transform: translateY(-100%);
    transition: transform 0.3s ease;
    z-index: 150;
    margin: 0;
  }

  .header-nav.nav-open {
    transform: translateY(0);
  }

  .nav-list {
    flex-direction: column;
    align-items: stretch;
    padding: 1rem;
    gap: 0;
  }

  .nav-divider {
    width: 100%;
    height: 1px;
    margin: 0.5rem 0;
  }

  .nav-link {
    padding: 0.75rem 1rem;
    border-radius: 6px;
  }

  .mobile-menu-btn {
    display: flex;
  }

  .user-name {
    display: none;
  }

  .notification-panel,
  .user-menu {
    right: 1rem;
  }
}

@media (max-width: 480px) {
  .header-container {
    padding: 0 0.5rem;
  }

  .brand-logo {
    height: 2rem;
  }

  .notification-panel {
    width: calc(100vw - 2rem);
    right: 0.5rem;
  }
}
</style>