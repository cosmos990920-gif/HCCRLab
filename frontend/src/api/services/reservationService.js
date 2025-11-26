import { useApi } from '@/composables/useApi'
import { useAuth } from '@/composables/useAuth'

/**
 * Reservation service with integrated loading states, error handling, and offline support
 */
export function useReservationService() {
  const { reservations } = useApi()
  const { user } = useAuth()

  /**
   * Get all reservations with filtering and pagination
   */
  const getReservations = async (filters = {}, options = {}) => {
    const params = {
      page: filters.page || 1,
      page_size: filters.pageSize || 20,
      status: filters.status || '',
      device: filters.deviceId || '',
      user: filters.userId || '',
      start_date: filters.startDate || '',
      end_date: filters.endDate || '',
      ordering: filters.ordering || '-created_at'
    }

    // Remove empty parameters
    Object.keys(params).forEach(key => {
      if (!params[key]) delete params[key]
    })

    return await reservations.getAll(params, {
      loadingKey: 'reservation-list',
      loadingMessage: 'Loading reservations...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Get reservation by ID
   */
  const getReservation = async (id, options = {}) => {
    return await reservations.getById(id, {
      loadingKey: `reservation-${id}`,
      loadingMessage: 'Loading reservation details...',
      useOfflineCache: true,
      ...options
    })
  }

  /**
   * Create a new reservation
   */
  const createReservation = async (reservationData, options = {}) => {
    // Validate required fields
    const requiredFields = ['device', 'start_time', 'end_time', 'purpose']
    const missingFields = requiredFields.filter(field => !reservationData[field])
    
    if (missingFields.length > 0) {
      throw new Error(`Missing required fields: ${missingFields.join(', ')}`)
    }

    // Validate time range
    const startTime = new Date(reservationData.start_time)
    const endTime = new Date(reservationData.end_time)
    const now = new Date()

    if (startTime <= now) {
      throw new Error('Start time must be in the future')
    }

    if (startTime >= endTime) {
      throw new Error('End time must be after start time')
    }

    // Check if reservation is too far in advance (e.g., 3 months)
    const maxAdvanceTime = new Date(now.getTime() + (90 * 24 * 60 * 60 * 1000))
    if (startTime > maxAdvanceTime) {
      throw new Error('Reservations cannot be made more than 3 months in advance')
    }

    return await reservations.create(reservationData, {
      loadingKey: 'reservation-create',
      loadingMessage: 'Creating reservation...',
      successMessage: 'Reservation created successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Update an existing reservation
   */
  const updateReservation = async (id, updateData, options = {}) => {
    // Validate time range if times are being updated
    if (updateData.start_time && updateData.end_time) {
      const startTime = new Date(updateData.start_time)
      const endTime = new Date(updateData.end_time)

      if (startTime >= endTime) {
        throw new Error('End time must be after start time')
      }
    }

    return await reservations.update(id, updateData, {
      loadingKey: `reservation-update-${id}`,
      loadingMessage: 'Updating reservation...',
      successMessage: 'Reservation updated successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Cancel a reservation
   */
  const cancelReservation = async (id, reason = '', options = {}) => {
    return await reservations.cancel(id, reason, {
      loadingKey: `reservation-cancel-${id}`,
      loadingMessage: 'Cancelling reservation...',
      successMessage: 'Reservation cancelled successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Get user's reservations
   */
  const getUserReservations = async (userId = null, status = null, options = {}) => {
    return await reservations.getUserReservations(userId, status, {
      loadingKey: 'user-reservations',
      loadingMessage: 'Loading your reservations...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Get current user's active reservations
   */
  const getMyActiveReservations = async (options = {}) => {
    return await getUserReservations(null, 'approved', {
      loadingKey: 'my-active-reservations',
      loadingMessage: 'Loading your active reservations...',
      ...options
    })
  }

  /**
   * Get current user's pending reservations
   */
  const getMyPendingReservations = async (options = {}) => {
    return await getUserReservations(null, 'pending', {
      loadingKey: 'my-pending-reservations',
      loadingMessage: 'Loading your pending reservations...',
      ...options
    })
  }

  /**
   * Get current user's reservation history
   */
  const getMyReservationHistory = async (options = {}) => {
    return await getUserReservations(null, null, {
      loadingKey: 'my-reservation-history',
      loadingMessage: 'Loading your reservation history...',
      ...options
    })
  }

  /**
   * Get calendar view of reservations
   */
  const getCalendarView = async (startDate, endDate, deviceId = null, options = {}) => {
    return await reservations.getCalendarView(startDate, endDate, deviceId, {
      loadingKey: 'reservation-calendar',
      loadingMessage: 'Loading calendar...',
      useOfflineCache: true,
      offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Get upcoming reservations for the current user
   */
  const getUpcomingReservations = async (days = 7, options = {}) => {
    const now = new Date()
    const endDate = new Date(now.getTime() + (days * 24 * 60 * 60 * 1000))

    return await getReservations({
      userId: user.value?.id,
      startDate: now.toISOString(),
      endDate: endDate.toISOString(),
      status: 'approved',
      ordering: 'start_time'
    }, {
      loadingKey: 'upcoming-reservations',
      loadingMessage: 'Loading upcoming reservations...',
      useOfflineCache: true,
      offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Check for reservation conflicts
   */
  const checkReservationConflicts = async (deviceId, startTime, endTime, excludeReservationId = null, options = {}) => {
    const params = {
      device: deviceId,
      start_time: startTime,
      end_time: endTime,
      status: 'approved,pending'
    }

    if (excludeReservationId) {
      params.exclude = excludeReservationId
    }

    return await getReservations(params, {
      loadingKey: 'conflict-check',
      loadingMessage: 'Checking for conflicts...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 1000, // 30 seconds
      ...options
    })
  }

  /**
   * Get reservation statistics for a device
   */
  const getDeviceReservationStats = async (deviceId, options = {}) => {
    return await getReservations({
      deviceId,
      page_size: 1 // We only need the count
    }, {
      loadingKey: `device-reservation-stats-${deviceId}`,
      loadingMessage: 'Loading reservation statistics...',
      useOfflineCache: true,
      offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
      ...options
    })
  }

  /**
   * Extend a reservation
   */
  const extendReservation = async (id, newEndTime, options = {}) => {
    const reservation = await getReservation(id)
    
    if (!reservation) {
      throw new Error('Reservation not found')
    }

    if (reservation.status !== 'approved') {
      throw new Error('Only approved reservations can be extended')
    }

    const now = new Date()
    const currentEndTime = new Date(reservation.end_time)
    const requestedEndTime = new Date(newEndTime)

    if (requestedEndTime <= currentEndTime) {
      throw new Error('New end time must be after current end time')
    }

    if (requestedEndTime <= now) {
      throw new Error('New end time must be in the future')
    }

    return await updateReservation(id, {
      end_time: newEndTime,
      notes: `Extended until ${requestedEndTime.toLocaleString()}`
    }, {
      loadingKey: `reservation-extend-${id}`,
      loadingMessage: 'Extending reservation...',
      successMessage: 'Reservation extended successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Quick reserve a device for a standard duration
   */
  const quickReserve = async (deviceId, durationHours = 2, purpose = 'Quick reservation', options = {}) => {
    const now = new Date()
    const startTime = new Date(now.getTime() + (15 * 60 * 1000)) // Start in 15 minutes
    const endTime = new Date(startTime.getTime() + (durationHours * 60 * 60 * 1000))

    return await createReservation({
      device: deviceId,
      start_time: startTime.toISOString(),
      end_time: endTime.toISOString(),
      purpose
    }, {
      loadingKey: 'quick-reserve',
      loadingMessage: 'Creating quick reservation...',
      successMessage: `Device reserved for ${durationHours} hours`,
      showSuccessToast: true,
      ...options
    })
  }

  return {
    // Core methods
    getReservations,
    getReservation,
    createReservation,
    updateReservation,
    cancelReservation,
    
    // User-specific methods
    getUserReservations,
    getMyActiveReservations,
    getMyPendingReservations,
    getMyReservationHistory,
    getUpcomingReservations,
    
    // Calendar and scheduling
    getCalendarView,
    checkReservationConflicts,
    
    // Statistics and analytics
    getDeviceReservationStats,
    
    // Convenience methods
    extendReservation,
    quickReserve
  }
}

export default useReservationService