# Frontend API Integration Layer

This document provides a comprehensive guide to using the enhanced frontend API integration layer that includes centralized API client configuration, authentication token management, error handling, loading states, caching, and offline support.

## Overview

The API integration layer consists of several key components:

- **Centralized API Client** (`/api/index.js`) - Axios configuration with interceptors
- **API Services** (`/api/services/`) - High-level service classes for different domains
- **Composables** (`/composables/`) - Reusable Vue 3 composition functions
- **Offline Support** - Automatic synchronization and caching

## Quick Start

### 1. Basic API Usage

```javascript
import { useDeviceService } from '@/api/services/deviceService'

export default {
  setup() {
    const deviceService = useDeviceService()
    
    const loadDevices = async () => {
      try {
        const devices = await deviceService.getDevices()
        console.log('Devices loaded:', devices)
      } catch (error) {
        console.error('Failed to load devices:', error)
      }
    }
    
    return { loadDevices }
  }
}
```

### 2. Using with Loading States

```javascript
import { useDeviceService } from '@/api/services/deviceService'
import { useApi } from '@/composables/useApi'

export default {
  setup() {
    const deviceService = useDeviceService()
    const { getOperationLoadingState } = useApi()
    
    // Get loading state for device list
    const loading = computed(() => 
      getOperationLoadingState('device-list').isLoading
    )
    
    const loadDevices = async () => {
      // Loading state is automatically managed
      const devices = await deviceService.getDevices()
      return devices
    }
    
    return { loading, loadDevices }
  }
}
```

### 3. Error Handling with Toast Notifications

```javascript
import { useDeviceService } from '@/api/services/deviceService'

export default {
  setup() {
    const deviceService = useDeviceService()
    
    const createReservation = async (reservationData) => {
      try {
        // Success and error toasts are automatically shown
        const reservation = await reservationService.createReservation(reservationData, {
          successMessage: 'Reservation created successfully!',
          showSuccessToast: true
        })
        return reservation
      } catch (error) {
        // Error is automatically handled and displayed
        throw error
      }
    }
    
    return { createReservation }
  }
}
```

## API Services

### Device Service

```javascript
import { useDeviceService } from '@/api/services/deviceService'

const deviceService = useDeviceService()

// Get all devices with filtering
const devices = await deviceService.getDevices({
  page: 1,
  pageSize: 20,
  search: 'robot',
  category: 'robotics',
  status: 'available'
})

// Get device by ID
const device = await deviceService.getDevice(123)

// Search devices
const searchResults = await deviceService.searchDevices('drone', {
  category: 'aerial'
})

// Check availability
const availability = await deviceService.checkAvailability(
  123, 
  '2024-01-15T10:00:00Z', 
  '2024-01-15T12:00:00Z'
)

// Get categories and locations
const categories = await deviceService.getCategories()
const locations = await deviceService.getLocations()
```

### Reservation Service

```javascript
import { useReservationService } from '@/api/services/reservationService'

const reservationService = useReservationService()

// Create reservation
const reservation = await reservationService.createReservation({
  device: 123,
  start_time: '2024-01-15T10:00:00Z',
  end_time: '2024-01-15T12:00:00Z',
  purpose: 'Research project testing'
})

// Get user's reservations
const myReservations = await reservationService.getMyActiveReservations()

// Quick reserve (2 hours from now)
const quickReservation = await reservationService.quickReserve(123)

// Cancel reservation
await reservationService.cancelReservation(456, 'Plans changed')

// Get calendar view
const calendarData = await reservationService.getCalendarView(
  '2024-01-01',
  '2024-01-31',
  123 // optional device ID
)
```

### Feedback Service

```javascript
import { useFeedbackService } from '@/api/services/feedbackService'

const feedbackService = useFeedbackService()

// Submit general feedback
await feedbackService.submitFeedback({
  subject: 'Great experience',
  message: 'The equipment worked perfectly!',
  category: 'compliment'
})

// Submit bug report
await feedbackService.submitBugReport({
  title: 'Login button not working',
  description: 'Cannot click the login button on mobile',
  severity: 'high',
  steps: '1. Open mobile browser\n2. Navigate to login\n3. Try to click button'
})

// Submit feature request
await feedbackService.submitFeatureRequest({
  title: 'Dark mode support',
  description: 'Add dark mode for better accessibility',
  useCase: 'Working in low-light environments'
})
```

### Notification Service

```javascript
import { useNotificationService } from '@/api/services/notificationService'

const notificationService = useNotificationService()

// Get unread count (reactive)
const unreadCount = notificationService.unreadCount

// Get notifications
const notifications = await notificationService.getNotifications()

// Mark as read
await notificationService.markAsRead(123)

// Mark all as read
await notificationService.markAllAsRead()

// Get notification summary
const summary = await notificationService.getNotificationSummary()
```

## Advanced Features

### Offline Support

The API layer automatically handles offline scenarios:

```javascript
import { useOfflineSync } from '@/composables/useOfflineSync'

export default {
  setup() {
    const { isOnline, hasPendingSync } = useOfflineSync()
    
    // Check online status
    console.log('Online:', isOnline.value)
    console.log('Has pending sync:', hasPendingSync.value)
    
    return { isOnline, hasPendingSync }
  }
}
```

### Custom API Requests

```javascript
import { useApi } from '@/composables/useApi'

export default {
  setup() {
    const { executeRequest } = useApi()
    
    const customApiCall = async () => {
      return await executeRequest(
        () => axios.get('/api/custom-endpoint'),
        {
          loadingKey: 'custom-operation',
          loadingMessage: 'Processing...',
          successMessage: 'Operation completed!',
          showSuccessToast: true,
          useOfflineCache: true,
          offlineCacheKey: 'custom-data'
        }
      )
    }
    
    return { customApiCall }
  }
}
```

### Error Handling

```javascript
import { useErrorHandling } from '@/composables/useErrorHandling'

export default {
  setup() {
    const { handleError, ERROR_TYPES } = useErrorHandling()
    
    const handleApiError = async () => {
      try {
        await someApiCall()
      } catch (error) {
        const result = await handleError(error, {
          context: 'user-action',
          retryFunction: () => someApiCall()
        })
        
        if (result.canRetry) {
          // Show retry option to user
        }
      }
    }
    
    return { handleApiError }
  }
}
```

### Loading States

```javascript
import { useLoadingState, useMultipleLoadingStates } from '@/composables/useLoadingState'

export default {
  setup() {
    // Single loading state
    const { isLoading, setLoading } = useLoadingState()
    
    // Multiple loading states
    const { setLoading: setMultipleLoading, getLoadingState } = useMultipleLoadingStates()
    
    const loadData = async () => {
      setLoading(true, 'Loading data...')
      try {
        await fetchData()
      } finally {
        setLoading(false)
      }
    }
    
    const deviceLoading = computed(() => getLoadingState('devices').isLoading)
    
    return { isLoading, deviceLoading, loadData }
  }
}
```

## Configuration

### API Configuration

```javascript
// In /api/services/index.js
export const API_CONFIG = {
  services: {
    devices: {
      cacheTTL: 5 * 60 * 1000, // 5 minutes
      retryAttempts: 3
    },
    reservations: {
      cacheTTL: 1 * 60 * 1000, // 1 minute
      retryAttempts: 3
    }
  },
  global: {
    timeout: 30000,
    retryDelay: 1000,
    maxRetries: 3,
    offlineSupport: true,
    cacheEnabled: true
  }
}
```

### Environment Variables

```bash
# .env
VUE_APP_API_BASE_URL=http://localhost:8000
VUE_APP_ENABLE_OFFLINE=true
VUE_APP_CACHE_ENABLED=true
```

## Authentication

The authentication system is automatically integrated:

```javascript
import { useAuth } from '@/composables/useAuth'

export default {
  setup() {
    const { 
      user, 
      isAuthenticated, 
      login, 
      logout, 
      hasPermission 
    } = useAuth()
    
    // Check authentication
    if (!isAuthenticated.value) {
      await login()
    }
    
    // Check permissions
    if (hasPermission('admin')) {
      // Show admin features
    }
    
    return { user, isAuthenticated, logout }
  }
}
```

## Best Practices

### 1. Use Service Layer

Always use the service layer instead of direct API calls:

```javascript
// ✅ Good
import { useDeviceService } from '@/api/services/deviceService'
const deviceService = useDeviceService()
const devices = await deviceService.getDevices()

// ❌ Avoid
import axios from 'axios'
const response = await axios.get('/api/devices/')
```

### 2. Handle Loading States

Always provide loading feedback to users:

```javascript
// ✅ Good
const loading = computed(() => getOperationLoadingState('devices').isLoading)

// In template
<div v-if="loading">Loading...</div>
<div v-else>{{ devices }}</div>
```

### 3. Use Appropriate Cache TTL

Set cache TTL based on data freshness requirements:

```javascript
// Frequently changing data - short TTL
await deviceService.checkAvailability(id, start, end, {
  offlineCacheTTL: 1 * 60 * 1000 // 1 minute
})

// Static data - long TTL
await deviceService.getCategories({
  offlineCacheTTL: 30 * 60 * 1000 // 30 minutes
})
```

### 4. Provide User Feedback

Always inform users about the results of their actions:

```javascript
await reservationService.createReservation(data, {
  successMessage: 'Reservation created successfully!',
  showSuccessToast: true
})
```

### 5. Handle Offline Scenarios

Design your UI to work offline:

```javascript
const { isOnline } = useOfflineSync()

// In template
<div v-if="!isOnline" class="offline-banner">
  You are offline. Changes will be synced when connection is restored.
</div>
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure to import from the correct paths
2. **Loading States Not Working**: Check that you're using the correct loading key
3. **Offline Sync Issues**: Verify that offline support is enabled
4. **Authentication Errors**: Ensure tokens are properly managed

### Debug Mode

Enable debug logging:

```javascript
// In browser console
localStorage.setItem('debug', 'api:*')
```

### Health Check

Check API service health:

```javascript
import { checkApiHealth } from '@/api/services/index'

const health = await checkApiHealth()
console.log('API Health:', health)
```

## Migration Guide

If you're migrating from the old API system:

1. Replace direct axios calls with service methods
2. Update loading state management
3. Remove manual error handling (now automatic)
4. Update authentication token management
5. Test offline functionality

## Examples

See the updated `DeviceBrowser.vue` component for a complete example of how to use the new API integration layer with:

- Service layer usage
- Loading state management
- Error handling
- Offline support
- User feedback

The component demonstrates best practices for integrating the API layer into Vue 3 components using the Composition API.