/**
 * Accessibility utilities for keyboard navigation, focus management, and ARIA support
 */

/**
 * Focus management utilities
 */
export const focusManager = {
  /**
   * Trap focus within a container element
   * @param {HTMLElement} container - The container to trap focus within
   * @returns {Function} - Cleanup function to remove focus trap
   */
  trapFocus(container) {
    if (!container) return () => {}

    const focusableElements = container.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    )
    
    const firstFocusable = focusableElements[0]
    const lastFocusable = focusableElements[focusableElements.length - 1]

    const handleKeyDown = (e) => {
      if (e.key === 'Tab') {
        if (e.shiftKey) {
          if (document.activeElement === firstFocusable) {
            e.preventDefault()
            lastFocusable?.focus()
          }
        } else {
          if (document.activeElement === lastFocusable) {
            e.preventDefault()
            firstFocusable?.focus()
          }
        }
      }
    }

    container.addEventListener('keydown', handleKeyDown)
    
    // Focus first element
    firstFocusable?.focus()

    return () => {
      container.removeEventListener('keydown', handleKeyDown)
    }
  },

  /**
   * Restore focus to a previously focused element
   * @param {HTMLElement} element - Element to restore focus to
   */
  restoreFocus(element) {
    if (element && typeof element.focus === 'function') {
      element.focus()
    }
  }
}

/**
 * Keyboard navigation utilities
 */
export const keyboardNavigation = {
  /**
   * Handle arrow key navigation
   * @param {KeyboardEvent} event - The keyboard event
   * @param {Array} items - Array of items to navigate
   * @param {number} currentIndex - Current selected index
   * @param {Object} options - Navigation options
   * @returns {number} - New index
   */
  handleArrowNavigation(event, items, currentIndex, options = {}) {
    const { wrap = true, orientation = 'vertical' } = options
    let newIndex = currentIndex

    const isVertical = orientation === 'vertical'
    const upKey = isVertical ? 'ArrowUp' : 'ArrowLeft'
    const downKey = isVertical ? 'ArrowDown' : 'ArrowRight'

    switch (event.key) {
      case upKey:
        event.preventDefault()
        newIndex = currentIndex > 0 ? currentIndex - 1 : (wrap ? items.length - 1 : 0)
        break
      case downKey:
        event.preventDefault()
        newIndex = currentIndex < items.length - 1 ? currentIndex + 1 : (wrap ? 0 : items.length - 1)
        break
      case 'Home':
        event.preventDefault()
        newIndex = 0
        break
      case 'End':
        event.preventDefault()
        newIndex = items.length - 1
        break
    }

    return newIndex
  }
}

/**
 * ARIA utilities
 */
export const ariaUtils = {
  /**
   * Generate unique ID for ARIA attributes
   * @param {string} prefix - ID prefix
   * @returns {string} - Unique ID
   */
  generateId(prefix = 'aria') {
    return `${prefix}-${Math.random().toString(36).substr(2, 9)}`
  },

  /**
   * Announce message to screen readers
   * @param {string} message - Message to announce
   * @param {string} priority - Announcement priority ('polite' or 'assertive')
   */
  announce(message, priority = 'polite') {
    const announcer = document.createElement('div')
    announcer.setAttribute('aria-live', priority)
    announcer.setAttribute('aria-atomic', 'true')
    announcer.className = 'sr-only'
    announcer.textContent = message
    
    document.body.appendChild(announcer)
    
    setTimeout(() => {
      if (document.body.contains(announcer)) {
        document.body.removeChild(announcer)
      }
    }, 1000)
  }
}

/**
 * Responsive utilities
 */
export const responsiveUtils = {
  /**
   * Get current breakpoint
   * @returns {string} - Current breakpoint name
   */
  getCurrentBreakpoint() {
    const width = window.innerWidth
    if (width < 768) return 'mobile'
    if (width < 1024) return 'tablet'
    return 'desktop'
  },

  /**
   * Check if current viewport matches breakpoint
   * @param {string} breakpoint - Breakpoint to check
   * @returns {boolean} - Whether breakpoint matches
   */
  matchesBreakpoint(breakpoint) {
    const current = this.getCurrentBreakpoint()
    return current === breakpoint
  },

  /**
   * Create responsive observer
   * @param {Function} callback - Callback to run on resize
   * @returns {Function} - Cleanup function
   */
  createObserver(callback) {
    const handleResize = () => callback()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  },

  /**
   * Check if device supports touch
   * @returns {boolean} - Whether device supports touch
   */
  isTouchDevice() {
    return 'ontouchstart' in window || navigator.maxTouchPoints > 0
  },

  /**
   * Get recommended touch target size
   * @returns {number} - Touch target size in pixels
   */
  getTouchTargetSize() {
    return this.isTouchDevice() ? 44 : 32
  }
}