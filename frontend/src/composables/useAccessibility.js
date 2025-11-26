/**
 * Vue composable for accessibility features
 */
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { focusManager, keyboardNavigation, ariaUtils, responsiveUtils } from '@/utils/accessibility'

/**
 * Focus management composable
 */
export function useFocusManagement() {
  const previousFocus = ref(null)
  let focusTrapCleanup = null

  const saveFocus = () => {
    previousFocus.value = document.activeElement
  }

  const restoreFocus = () => {
    if (previousFocus.value) {
      focusManager.restoreFocus(previousFocus.value)
    }
  }

  const trapFocus = (container) => {
    if (focusTrapCleanup) {
      focusTrapCleanup()
    }
    if (container) {
      focusTrapCleanup = focusManager.trapFocus(container)
    }
  }

  const releaseFocusTrap = () => {
    if (focusTrapCleanup) {
      focusTrapCleanup()
      focusTrapCleanup = null
    }
  }

  onUnmounted(() => {
    releaseFocusTrap()
  })

  return {
    saveFocus,
    restoreFocus,
    trapFocus,
    releaseFocusTrap
  }
}

/**
 * Keyboard navigation composable
 */
export function useKeyboardNavigation(items, options = {}) {
  const currentIndex = ref(0)
  const isNavigating = ref(false)

  const handleKeyDown = (event) => {
    if (!items.value || items.value.length === 0) return

    const newIndex = keyboardNavigation.handleArrowNavigation(
      event,
      items.value,
      currentIndex.value,
      options
    )

    if (newIndex !== currentIndex.value) {
      currentIndex.value = newIndex
      isNavigating.value = true
      
      // Reset navigation flag after a short delay
      setTimeout(() => {
        isNavigating.value = false
      }, 100)
    }
  }

  const setCurrentIndex = (index) => {
    if (index >= 0 && index < (items.value?.length || 0)) {
      currentIndex.value = index
    }
  }

  return {
    currentIndex,
    isNavigating,
    handleKeyDown,
    setCurrentIndex
  }
}

/**
 * ARIA announcements composable
 */
export function useAnnouncements() {
  const announce = (message, priority = 'polite') => {
    ariaUtils.announce(message, priority)
  }

  const announceNavigation = (current, total, itemType = 'item') => {
    announce(`${itemType} ${current} of ${total}`)
  }

  const announceAction = (action, target) => {
    announce(`${action} ${target}`)
  }

  const announceError = (error) => {
    announce(`Error: ${error}`, 'assertive')
  }

  const announceSuccess = (message) => {
    announce(`Success: ${message}`)
  }

  return {
    announce,
    announceNavigation,
    announceAction,
    announceError,
    announceSuccess
  }
}

/**
 * Responsive design composable
 */
export function useResponsive() {
  const breakpoint = ref(responsiveUtils.getCurrentBreakpoint())
  const isMobile = ref(responsiveUtils.matchesBreakpoint('mobile'))
  const isTablet = ref(responsiveUtils.matchesBreakpoint('tablet'))
  const isDesktop = ref(responsiveUtils.matchesBreakpoint('desktop'))

  let cleanup = null

  const updateBreakpoints = () => {
    breakpoint.value = responsiveUtils.getCurrentBreakpoint()
    isMobile.value = responsiveUtils.matchesBreakpoint('mobile')
    isTablet.value = responsiveUtils.matchesBreakpoint('tablet')
    isDesktop.value = responsiveUtils.matchesBreakpoint('desktop')
  }

  onMounted(() => {
    cleanup = responsiveUtils.createObserver(updateBreakpoints)
  })

  onUnmounted(() => {
    if (cleanup) {
      cleanup()
    }
  })

  return {
    breakpoint,
    isMobile,
    isTablet,
    isDesktop
  }
}

/**
 * Modal accessibility composable
 */
export function useModalAccessibility() {
  const { saveFocus, restoreFocus, trapFocus, releaseFocusTrap } = useFocusManagement()
  const modalRef = ref(null)

  const openModal = async () => {
    saveFocus()
    
    // Prevent body scroll
    document.body.style.overflow = 'hidden'
    
    await nextTick()
    
    if (modalRef.value) {
      trapFocus(modalRef.value)
    }
  }

  const closeModal = () => {
    releaseFocusTrap()
    
    // Restore body scroll
    document.body.style.overflow = ''
    
    restoreFocus()
  }

  const handleEscape = (event) => {
    if (event.key === 'Escape') {
      closeModal()
    }
  }

  onMounted(() => {
    document.addEventListener('keydown', handleEscape)
  })

  onUnmounted(() => {
    document.removeEventListener('keydown', handleEscape)
    closeModal()
  })

  return {
    modalRef,
    openModal,
    closeModal
  }
}

/**
 * Form accessibility composable
 */
export function useFormAccessibility() {
  const { announceError, announceSuccess } = useAnnouncements()
  
  const announceValidationError = (fieldName, error) => {
    announceError(`${fieldName}: ${error}`)
  }

  const announceFormSubmission = (success, message) => {
    if (success) {
      announceSuccess(message || 'Form submitted successfully')
    } else {
      announceError(message || 'Form submission failed')
    }
  }

  const generateFieldId = (fieldName) => {
    return ariaUtils.generateId(`field-${fieldName}`)
  }

  const generateErrorId = (fieldName) => {
    return ariaUtils.generateId(`error-${fieldName}`)
  }

  const generateHelpId = (fieldName) => {
    return ariaUtils.generateId(`help-${fieldName}`)
  }

  return {
    announceValidationError,
    announceFormSubmission,
    generateFieldId,
    generateErrorId,
    generateHelpId
  }
}

/**
 * Skip links composable
 */
export function useSkipLinks() {
  const skipToMain = () => {
    const mainContent = document.querySelector('main, [role="main"], #main-content')
    if (mainContent) {
      mainContent.focus()
      mainContent.scrollIntoView()
    }
  }

  const skipToNavigation = () => {
    const navigation = document.querySelector('nav, [role="navigation"], #main-navigation')
    if (navigation) {
      navigation.focus()
      navigation.scrollIntoView()
    }
  }

  return {
    skipToMain,
    skipToNavigation
  }
}

/**
 * Reduced motion composable
 */
export function useReducedMotion() {
  const prefersReducedMotion = ref(
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )

  const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
  
  const handleChange = (e) => {
    prefersReducedMotion.value = e.matches
  }

  onMounted(() => {
    mediaQuery.addListener(handleChange)
  })

  onUnmounted(() => {
    mediaQuery.removeListener(handleChange)
  })

  return {
    prefersReducedMotion
  }
}

/**
 * High contrast mode composable
 */
export function useHighContrast() {
  const prefersHighContrast = ref(
    window.matchMedia('(prefers-contrast: high)').matches
  )

  const mediaQuery = window.matchMedia('(prefers-contrast: high)')
  
  const handleChange = (e) => {
    prefersHighContrast.value = e.matches
  }

  onMounted(() => {
    mediaQuery.addListener(handleChange)
  })

  onUnmounted(() => {
    mediaQuery.removeListener(handleChange)
  })

  return {
    prefersHighContrast
  }
}

/**
 * Touch device composable
 */
export function useTouchDevice() {
  const isTouchDevice = ref(responsiveUtils.isTouchDevice())
  const touchTargetSize = ref(responsiveUtils.getTouchTargetSize())

  return {
    isTouchDevice,
    touchTargetSize
  }
}

/**
 * Color scheme composable
 */
export function useColorScheme() {
  const prefersDark = ref(
    window.matchMedia('(prefers-color-scheme: dark)').matches
  )

  const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)')
  
  const handleChange = (e) => {
    prefersDark.value = e.matches
  }

  onMounted(() => {
    mediaQuery.addListener(handleChange)
  })

  onUnmounted(() => {
    mediaQuery.removeListener(handleChange)
  })

  return {
    prefersDark
  }
}

/**
 * Live region composable for dynamic content announcements
 */
export function useLiveRegion() {
  const liveRegionId = ref(ariaUtils.generateId('live-region'))
  
  const createLiveRegion = (priority = 'polite') => {
    let region = document.getElementById(liveRegionId.value)
    if (!region) {
      region = document.createElement('div')
      region.id = liveRegionId.value
      region.setAttribute('aria-live', priority)
      region.setAttribute('aria-atomic', 'true')
      region.className = 'sr-only'
      document.body.appendChild(region)
    }
    return region
  }

  const announce = (message, priority = 'polite') => {
    const region = createLiveRegion(priority)
    region.textContent = message
    
    // Clear after announcement
    setTimeout(() => {
      region.textContent = ''
    }, 1000)
  }

  const announceRoute = (routeName) => {
    announce(`Navigated to ${routeName}`)
  }

  const announceError = (error) => {
    announce(`Error: ${error}`, 'assertive')
  }

  const announceSuccess = (message) => {
    announce(`Success: ${message}`)
  }

  onUnmounted(() => {
    const region = document.getElementById(liveRegionId.value)
    if (region) {
      document.body.removeChild(region)
    }
  })

  return {
    announce,
    announceRoute,
    announceError,
    announceSuccess
  }
}