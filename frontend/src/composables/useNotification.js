import { useToast } from './useToast'
import { ElMessageBox } from 'element-plus'

/**
 * Composable for managing notifications and confirmations
 * Wraps useToast and adds confirmation dialogs
 */
export function useNotification() {
  const toast = useToast()

  const showSuccess = (message, options = {}) => {
    return toast.success(message, options)
  }

  const showError = (message, options = {}) => {
    return toast.error(message, options)
  }

  const showWarning = (message, options = {}) => {
    return toast.warning(message, options)
  }

  const showInfo = (message, options = {}) => {
    return toast.info(message, options)
  }

  const showConfirm = async (title, message, options = {}) => {
    try {
      await ElMessageBox.confirm(
        message,
        title,
        {
          confirmButtonText: options.confirmButtonText || 'Confirm',
          cancelButtonText: options.cancelButtonText || 'Cancel',
          type: options.type || 'warning',
          ...options
        }
      )
      return true
    } catch (error) {
      // User cancelled
      return false
    }
  }

  const showPrompt = async (title, message, options = {}) => {
    try {
      const { value } = await ElMessageBox.prompt(
        message,
        title,
        {
          confirmButtonText: options.confirmButtonText || 'OK',
          cancelButtonText: options.cancelButtonText || 'Cancel',
          inputPattern: options.inputPattern,
          inputErrorMessage: options.inputErrorMessage,
          inputPlaceholder: options.inputPlaceholder,
          inputValue: options.inputValue,
          ...options
        }
      )
      return value
    } catch (error) {
      // User cancelled
      return null
    }
  }

  const showAlert = async (title, message, options = {}) => {
    try {
      await ElMessageBox.alert(
        message,
        title,
        {
          confirmButtonText: options.confirmButtonText || 'OK',
          type: options.type || 'info',
          ...options
        }
      )
      return true
    } catch (error) {
      return false
    }
  }

  // Convenience methods for common confirmation patterns
  const confirmDelete = (itemName = 'item') => {
    return showConfirm(
      'Confirm Delete',
      `Are you sure you want to delete this ${itemName}? This action cannot be undone.`,
      {
        type: 'warning',
        confirmButtonText: 'Delete',
        cancelButtonText: 'Cancel'
      }
    )
  }

  const confirmAction = (actionName, itemName = 'item') => {
    return showConfirm(
      `Confirm ${actionName}`,
      `Are you sure you want to ${actionName.toLowerCase()} this ${itemName}?`,
      {
        type: 'warning',
        confirmButtonText: actionName,
        cancelButtonText: 'Cancel'
      }
    )
  }

  // API error handling
  const handleApiError = (error, defaultMessage = 'An error occurred') => {
    return toast.showApiError(error, defaultMessage)
  }

  const handleValidationErrors = (errors) => {
    return toast.showValidationErrors(errors)
  }

  // Operation feedback with loading state
  const withOperationFeedback = (operation, options = {}) => {
    return toast.showOperationFeedback(operation, options)
  }

  return {
    // Basic notifications
    showSuccess,
    showError,
    showWarning,
    showInfo,
    
    // Dialogs
    showConfirm,
    showPrompt,
    showAlert,
    
    // Convenience methods
    confirmDelete,
    confirmAction,
    
    // Error handling
    handleApiError,
    handleValidationErrors,
    
    // Operation feedback
    withOperationFeedback,
    
    // Direct access to toast methods
    toast
  }
}

export default useNotification