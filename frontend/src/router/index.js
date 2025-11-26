import { createRouter, createWebHistory } from 'vue-router'
import { nextTick } from 'vue'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'

// Removed registration and password reset functionality
import ProfilePage from '../views/ProfilePage.vue'
import ChangePasswordPage from '../views/ChangePasswordPage.vue'
import DeviceBrowser from '../views/DeviceBrowser.vue'
import DeviceDetail from '../views/DeviceDetail.vue'
import MyReservations from '../views/MyReservations.vue'
import Feedback from '../views/Feedback.vue'
import VenueSelectionTest from '../views/VenueSelectionTest.vue'
import TestReservationApprovals from '../views/TestReservationApprovals.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false, hideForAuth: true }
  },

  {
    path: '/profile',
    name: 'Profile',
    component: ProfilePage,
    meta: { requiresAuth: true }
  },
  {
    path: '/profile/change-password',
    name: 'ChangePassword',
    component: ChangePasswordPage,
    meta: { requiresAuth: true }
  },

  {
    path: '/devices',
    name: 'DeviceBrowser',
    component: DeviceBrowser,
    meta: { requiresAuth: true }
  },
  {
    path: '/devices/:id',
    name: 'DeviceDetail',
    component: DeviceDetail,
    meta: { requiresAuth: true }
  },
  {
    path: '/my-reservations',
    name: 'MyReservations',
    component: MyReservations,
    meta: { requiresAuth: true }
  },
  {
    path: '/my-computer-rentals',
    name: 'MyComputerRentals',
    component: () => import('../views/MyComputerRentals.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/computer-reservations/new',
    name: 'NewComputerRental',
    component: () => import('../views/NewComputerRental.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/feedback',
    name: 'Feedback',
    component: Feedback,
    meta: { requiresAuth: true }
  },
  {
    path: '/admin/feedback',
    name: 'AdminFeedback',
    component: () => import('../views/admin/FeedbackManagement.vue'),
    meta: { requiresAuth: true, permission: 'is_staff' }
  },
  {
    path: '/test/venue-selection',
    name: 'VenueSelectionTest',
    component: VenueSelectionTest,
    meta: { requiresAuth: true }
  },
  {
    path: '/test/reservation-approvals',
    name: 'TestReservationApprovals',
    component: TestReservationApprovals,
    meta: { requiresAuth: true }
  },
  {
    path: '/test/time-validation',
    name: 'TimeValidationTest',
    component: () => import('../components/test/TimeValidationTest.vue'),
    meta: { requiresAuth: true }
  },

  // Admin routes removed (legacy)

]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// Authentication guard
router.beforeEach(async (to, from, next) => {
  try {
    // Import useAuth dynamically to avoid circular dependencies
    const { useAuth } = await import('@/composables/useAuth.js')
    const { isAuthenticated, initAuth, isLoading, hasPermission } = useAuth()
    
    // Initialize authentication state if not already done
    if (!isAuthenticated.value && !isLoading.value) {
      await initAuth()
    }
    
    // Check if route requires authentication
    const requiresAuth = to.meta?.requiresAuth !== false
    const hideForAuth = to.meta?.hideForAuth === true
    const requiredPermission = to.meta?.permission
    
    // If route requires authentication and user is not authenticated
    if (requiresAuth && !isAuthenticated.value) {
      // Store the intended destination for redirect after login
      if (to.path !== '/' && to.name !== 'Login') {
        sessionStorage.setItem('auth_redirect', to.fullPath)
      }
      
      // Redirect to login page
      next({ name: 'Login' })
      return
    }
    
    // If user is authenticated and trying to access auth-only pages (login, register, etc.)
    if (isAuthenticated.value && hideForAuth) {
      // Get redirect destination or default to home
      const redirectTo = sessionStorage.getItem('auth_redirect') || '/'
      sessionStorage.removeItem('auth_redirect')
      
      if (redirectTo !== to.path) {
        next(redirectTo)
      } else {
        next({ name: 'Home' })
      }
      return
    }
    
    // Check for specific permission requirements
    if (isAuthenticated.value && requiredPermission && !hasPermission(requiredPermission)) {
      // User doesn't have required permission, redirect to home with error
      console.warn(`Access denied: User lacks required permission '${requiredPermission}'`)
      next({ name: 'Home' })
      return
    }
    
    // Allow navigation
    next()
    
  } catch (error) {
    console.error('Router guard error:', error)
    // On error, allow navigation to prevent blocking the app
    next()
  }
});

router.afterEach((to, from) => {
  // Focus management after route change
  nextTick(() => {
    // Focus the main content area
    const mainContent = document.querySelector('main, [role="main"], #main-content');
    if (mainContent) {
      mainContent.focus();
    }
    
    // Announce route change to screen readers
    const routeNames = {
      'Home': 'Home page',
      'DeviceBrowser': 'Browse Equipment page',
      'DeviceDetail': 'Equipment Details page',
      'MyReservations': 'My Bookings page',
      'MyComputerRentals': 'My Computer Rentals page',
      'NewComputerRental': 'New Computer Rental page',
      'Feedback': 'Report Issue page',
      'AdminFeedback': 'Feedback Management page',
      'Login': 'Sign In page',
      'Profile': 'Profile Settings page',
      'ChangePassword': 'Change Password page',
      'TimeValidationTest': 'Time Validation Test page'
    };
    
    const pageName = routeNames[to.name] || to.name || 'Page';
    
    // Create announcement
    const announcer = document.createElement('div');
    announcer.setAttribute('aria-live', 'polite');
    announcer.setAttribute('aria-atomic', 'true');
    announcer.className = 'sr-only';
    announcer.textContent = `Navigated to ${pageName}`;
    
    document.body.appendChild(announcer);
    
    setTimeout(() => {
      if (document.body.contains(announcer)) {
        document.body.removeChild(announcer);
      }
    }, 1000);
    
    // Update page title for screen readers
    const titles = {
      'Home': 'Home - Cardiff University Equipment Portal',
      'DeviceBrowser': 'Browse Equipment - Cardiff University Equipment Portal',
      'DeviceDetail': 'Equipment Details - Cardiff University Equipment Portal',
      'MyReservations': 'My Bookings - Cardiff University Equipment Portal',
      'MyComputerRentals': 'My Computer Rentals - Cardiff University Equipment Portal',
      'NewComputerRental': 'New Computer Rental - Cardiff University Equipment Portal',
      'Feedback': 'Report Issue - Cardiff University Equipment Portal',
      'AdminFeedback': 'Feedback Management - Cardiff University Equipment Portal',
      'Login': 'Sign In - Cardiff University Equipment Portal',
      'Profile': 'Profile Settings - Cardiff University Equipment Portal',
      'ChangePassword': 'Change Password - Cardiff University Equipment Portal',
      'TimeValidationTest': 'Time Validation Test - Cardiff University Equipment Portal'
    };
    
    document.title = titles[to.name] || 'Cardiff University Equipment Portal';
  });
});

export default router
