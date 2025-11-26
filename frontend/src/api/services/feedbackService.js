import { useApi } from '@/composables/useApi'

/**
 * Feedback service with integrated loading states, error handling, and offline support
 */
export function useFeedbackService() {
  const { feedback } = useApi()

  /**
   * Get all feedback with filtering and pagination
   */
  const getFeedback = async (filters = {}, options = {}) => {
    const params = {
      page: filters.page || 1,
      page_size: filters.pageSize || 20,
      feedback_type: filters.category || '',
      status: filters.status || '',
      priority: filters.priority || '',
      search: filters.search || '',
      ordering: filters.ordering || '-created_at'
    }

    // Remove empty parameters
    Object.keys(params).forEach(key => {
      if (!params[key]) delete params[key]
    })

    return await feedback.getAll(params, {
      loadingKey: 'feedback-list',
      loadingMessage: 'Loading feedback...',
      useCache: options.useCache ?? true,
      cacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Get feedback by ID
   */
  const getFeedbackById = async (id, options = {}) => {
    return await feedback.getById(id, {
      loadingKey: `feedback-${id}`,
      loadingMessage: 'Loading feedback details...',
      useOfflineCache: true,
      ...options
    })
  }

  /**
   * Submit new feedback
   */
  const submitFeedback = async (feedbackData, options = {}) => {
    // Validate required fields - use feedback_type instead of category
    const requiredFields = ['subject', 'message', 'feedback_type']
    const missingFields = requiredFields.filter(field => !feedbackData[field])
    
    if (missingFields.length > 0) {
      throw new Error(`Missing required fields: ${missingFields.join(', ')}`)
    }

    // Validate message length
    if (feedbackData.message.length < 10) {
      throw new Error('Feedback message must be at least 10 characters long')
    }

    if (feedbackData.message.length > 2000) {
      throw new Error('Feedback message cannot exceed 2000 characters')
    }

    // Validate subject length
    if (feedbackData.subject.length < 5) {
      throw new Error('Subject must be at least 5 characters long')
    }

    if (feedbackData.subject.length > 200) {
      throw new Error('Subject cannot exceed 200 characters')
    }

    // Map frontend fields to backend schema
    const payload = {
      device: feedbackData.device || null,
      feedback_type: feedbackData.feedback_type, // backend expects feedback_type
      subject: feedbackData.subject,
      message: feedbackData.message,
      attachment: feedbackData.attachment || null
    }

    return await feedback.create(payload, {
      loadingKey: 'feedback-submit',
      loadingMessage: 'Submitting feedback...',
      successMessage: 'Feedback submitted successfully.',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Update feedback (for admin responses)
   */
  const updateFeedback = async (id, updateData, options = {}) => {
    return await feedback.update(id, updateData, {
      loadingKey: `feedback-update-${id}`,
      loadingMessage: 'Updating feedback...',
      successMessage: 'Feedback updated successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Add response to feedback (admin only)
   */
  const addFeedbackResponse = async (id, response, options = {}) => {
    if (!response || response.trim().length < 10) {
      throw new Error('Response must be at least 10 characters long')
    }

    return await feedback.addResponse(id, response, {
      loadingKey: `feedback-response-${id}`,
      loadingMessage: 'Adding response...',
      successMessage: 'Response added successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Respond to feedback (admin only)
   */
  const respondToFeedback = async (id, responseData, options = {}) => {
    if (!responseData.response || responseData.response.trim().length < 10) {
      throw new Error('Response must be at least 10 characters long')
    }

    return await feedback.respond(id, responseData, {
      loadingKey: `feedback-respond-${id}`,
      loadingMessage: 'Sending response...',
      successMessage: 'Response sent successfully',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Get all feedback for admin (with filters)
   */
  const getAllFeedback = async (filters = {}, options = {}) => {
    const params = {
      page: filters.page || 1,
      page_size: filters.page_size || 20,
      feedback_type: filters.feedback_type || '',
      is_read: filters.is_read,
      search: filters.search || '',
      ordering: filters.ordering || '-created_at'
    }

    // Remove empty parameters
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === undefined) delete params[key]
    })

    return await feedback.getAll(params, {
      loadingKey: 'admin-feedback-list',
      loadingMessage: 'Loading feedback...',
      useCache: options.useCache ?? false,
      ...options
    })
  }

  /**
   * Mark feedback as read (admin only)
   */
  const markAsRead = async (id, options = {}) => {
    return await feedback.markAsRead(id, {
      loadingKey: `feedback-mark-read-${id}`,
      loadingMessage: 'Marking as read...',
      successMessage: 'Feedback marked as read',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Mark feedback as unread (admin only)
   */
  const markAsUnread = async (id, options = {}) => {
    return await feedback.markAsUnread(id, {
      loadingKey: `feedback-mark-unread-${id}`,
      loadingMessage: 'Marking as unread...',
      successMessage: 'Feedback marked as unread',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Get unread feedback count (admin only)
   */
  const getUnreadCount = async (options = {}) => {
    return await feedback.getUnreadCount({
      loadingKey: 'feedback-unread-count',
      loadingMessage: 'Loading unread count...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 1000, // 30 seconds
      ...options
    })
  }

  /**
   * Get feedback categories
   */
  const getFeedbackCategories = async (options = {}) => {
    return await feedback.getCategories({
      loadingKey: 'feedback-categories',
      loadingMessage: 'Loading feedback categories...',
      useOfflineCache: true,
      offlineCacheTTL: 30 * 60 * 1000, // 30 minutes
      ...options
    })
  }

  /**
   * Get feedback statistics (admin only)
   */
  const getFeedbackStatistics = async (options = {}) => {
    return await feedback.getStatistics({
      loadingKey: 'feedback-statistics',
      loadingMessage: 'Loading feedback statistics...',
      useOfflineCache: true,
      offlineCacheTTL: 10 * 60 * 1000, // 10 minutes
      ...options
    })
  }

  /**
   * Get user's feedback history
   */
  const getMyFeedback = async (options = {}) => {
    return await getFeedback({
      ordering: '-created_at'
    }, {
      loadingKey: 'my-feedback',
      loadingMessage: 'Loading your feedback...',
      useCache: false,
      ...options
    })
  }

  /**
   * Get recent feedback
   */
  const getRecentFeedback = async (limit = 10, options = {}) => {
    return await getFeedback({
      page_size: limit,
      ordering: '-created_at'
    }, {
      loadingKey: 'recent-feedback',
      loadingMessage: 'Loading recent feedback...',
      useOfflineCache: true,
      offlineCacheTTL: 5 * 60 * 1000, // 5 minutes
      ...options
    })
  }

  /**
   * Get pending feedback (admin only)
   */
  const getPendingFeedback = async (options = {}) => {
    return await getFeedback({
      status: 'pending',
      ordering: 'created_at' // Oldest first for admin review
    }, {
      loadingKey: 'pending-feedback',
      loadingMessage: 'Loading pending feedback...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Get high priority feedback (admin only)
   */
  const getHighPriorityFeedback = async (options = {}) => {
    return await getFeedback({
      priority: 'high',
      ordering: 'created_at'
    }, {
      loadingKey: 'high-priority-feedback',
      loadingMessage: 'Loading high priority feedback...',
      useOfflineCache: true,
      offlineCacheTTL: 1 * 60 * 1000, // 1 minute
      ...options
    })
  }

  /**
   * Search feedback
   */
  const searchFeedback = async (query, filters = {}, options = {}) => {
    if (!query || query.trim().length < 2) {
      throw new Error('Search query must be at least 2 characters long')
    }

    return await getFeedback({
      search: query,
      ...filters
    }, {
      loadingKey: 'feedback-search',
      loadingMessage: 'Searching feedback...',
      useOfflineCache: true,
      offlineCacheTTL: 2 * 60 * 1000, // 2 minutes
      ...options
    })
  }

  /**
   * Submit bug report (specialized feedback)
   */
  const submitBugReport = async (bugData, options = {}) => {
    const feedbackData = {
      subject: `Bug Report: ${bugData.title}`,
      message: `
**Bug Description:**
${bugData.description}

**Steps to Reproduce:**
${bugData.steps || 'Not provided'}

**Expected Behavior:**
${bugData.expected || 'Not provided'}

**Actual Behavior:**
${bugData.actual || 'Not provided'}

**Browser/Device Info:**
${navigator.userAgent}

**URL:**
${window.location.href}

**Additional Notes:**
${bugData.notes || 'None'}
      `.trim(),
      feedback_type: 'technical_support',
      priority: bugData.severity || 'medium',
      metadata: {
        type: 'bug_report',
        url: window.location.href,
        userAgent: navigator.userAgent,
        timestamp: new Date().toISOString()
      }
    }

    return await submitFeedback(feedbackData, {
      loadingKey: 'bug-report-submit',
      loadingMessage: 'Submitting bug report...',
      successMessage: 'Bug report submitted successfully. Thank you for helping us improve!',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Submit feature request (specialized feedback)
   */
  const submitFeatureRequest = async (featureData, options = {}) => {
    const feedbackData = {
      subject: `Feature Request: ${featureData.title}`,
      message: `
**Feature Description:**
${featureData.description}

**Use Case:**
${featureData.useCase || 'Not provided'}

**Benefits:**
${featureData.benefits || 'Not provided'}

**Priority:**
${featureData.priority || 'Medium'}

**Additional Details:**
${featureData.details || 'None'}
      `.trim(),
      feedback_type: 'feature_request',
      priority: featureData.priority?.toLowerCase() || 'medium',
      metadata: {
        type: 'feature_request',
        timestamp: new Date().toISOString()
      }
    }

    return await submitFeedback(feedbackData, {
      loadingKey: 'feature-request-submit',
      loadingMessage: 'Submitting feature request...',
      successMessage: 'Feature request submitted successfully. We will consider it for future updates!',
      showSuccessToast: true,
      ...options
    })
  }

  /**
   * Submit general feedback with predefined templates
   */
  const submitGeneralFeedback = async (type, data, options = {}) => {
    const templates = {
      compliment: {
        subject: `Compliment: ${data.title}`,
        feedback_type: 'compliment',
        priority: 'low'
      },
      complaint: {
        subject: `Complaint: ${data.title}`,
        feedback_type: 'complaint',
        priority: 'high'
      },
      suggestion: {
        subject: `Suggestion: ${data.title}`,
        feedback_type: 'feature_request',
        priority: 'medium'
      },
      question: {
        subject: `Question: ${data.title}`,
        feedback_type: 'technical_support',
        priority: 'medium'
      }
    }

    const template = templates[type]
    if (!template) {
      throw new Error(`Invalid feedback type: ${type}`)
    }

    const feedbackData = {
      ...template,
      message: data.message,
      metadata: {
        type,
        timestamp: new Date().toISOString()
      }
    }

    return await submitFeedback(feedbackData, {
      loadingKey: `${type}-feedback-submit`,
      loadingMessage: `Submitting ${type}...`,
      successMessage: `${type.charAt(0).toUpperCase() + type.slice(1)} submitted successfully!`,
      showSuccessToast: true,
      ...options
    })
  }

  return {
    // Core methods
    getFeedback,
    getFeedbackById,
    submitFeedback,
    updateFeedback,
    addFeedbackResponse,
    
    // Read status methods
    markAsRead,
    markAsUnread,
    getUnreadCount,
    
    // Categories and statistics
    getFeedbackCategories,
    getFeedbackStatistics,
    
    // User-specific methods
    getMyFeedback,
    
    // Admin methods
    getAllFeedback,
    respondToFeedback,
    getRecentFeedback,
    getPendingFeedback,
    getHighPriorityFeedback,
    
    // Search
    searchFeedback,
    
    // Specialized feedback types
    submitBugReport,
    submitFeatureRequest,
    submitGeneralFeedback
  }
}

export default useFeedbackService