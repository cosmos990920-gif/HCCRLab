// User preferences management composable

import { ref, computed, watch, onMounted } from 'vue'

/**
 * Composable for managing user preferences
 */
export function useUserPreferences() {
  // Preference state
  const theme = ref('auto') // 'light', 'dark', 'auto'
  const language = ref('en') // 'en', 'cy' (Welsh), etc.
  const reducedMotion = ref(false)
  const highContrast = ref(false)
  const fontSize = ref('medium') // 'small', 'medium', 'large', 'extra-large'
  const compactMode = ref(false)
  const autoSave = ref(true)
  const notifications = ref({
    desktop: true,
    email: true,
    reservationReminders: true,
    systemUpdates: false
  })

  // Available options
  const themeOptions = [
    { value: 'light', label: 'Light', icon: '☀️' },
    { value: 'dark', label: 'Dark', icon: '🌙' },
    { value: 'auto', label: 'System', icon: '🔄' }
  ]

  const languageOptions = [
    { value: 'en', label: 'English', flag: '🇬🇧' },
    { value: 'cy', label: 'Cymraeg', flag: '🏴󠁧󠁢󠁷󠁬󠁳󠁿' }
  ]

  const fontSizeOptions = [
    { value: 'small', label: 'Small', size: '14px' },
    { value: 'medium', label: 'Medium', size: '16px' },
    { value: 'large', label: 'Large', size: '18px' },
    { value: 'extra-large', label: 'Extra Large', size: '20px' }
  ]

  // Computed properties
  const isDarkMode = computed(() => {
    if (theme.value === 'dark') return true
    if (theme.value === 'light') return false
    
    // Auto mode - check system preference
    if (typeof window !== 'undefined') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches
    }
    return false
  })

  const currentLanguageLabel = computed(() => {
    const lang = languageOptions.find(l => l.value === language.value)
    return lang ? lang.label : 'English'
  })

  const currentFontSizeLabel = computed(() => {
    const size = fontSizeOptions.find(s => s.value === fontSize.value)
    return size ? size.label : 'Medium'
  })

  // Storage keys
  const STORAGE_KEYS = {
    theme: 'user_preference_theme',
    language: 'user_preference_language',
    reducedMotion: 'user_preference_reduced_motion',
    highContrast: 'user_preference_high_contrast',
    fontSize: 'user_preference_font_size',
    compactMode: 'user_preference_compact_mode',
    autoSave: 'user_preference_auto_save',
    notifications: 'user_preference_notifications'
  }

  /**
   * Load preferences from localStorage
   */
  const loadPreferences = () => {
    if (typeof window === 'undefined') return

    try {
      // Load individual preferences
      const savedTheme = localStorage.getItem(STORAGE_KEYS.theme)
      if (savedTheme && themeOptions.some(t => t.value === savedTheme)) {
        theme.value = savedTheme
      }

      const savedLanguage = localStorage.getItem(STORAGE_KEYS.language)
      if (savedLanguage && languageOptions.some(l => l.value === savedLanguage)) {
        language.value = savedLanguage
      }

      const savedReducedMotion = localStorage.getItem(STORAGE_KEYS.reducedMotion)
      if (savedReducedMotion !== null) {
        reducedMotion.value = savedReducedMotion === 'true'
      }

      const savedHighContrast = localStorage.getItem(STORAGE_KEYS.highContrast)
      if (savedHighContrast !== null) {
        highContrast.value = savedHighContrast === 'true'
      }

      const savedFontSize = localStorage.getItem(STORAGE_KEYS.fontSize)
      if (savedFontSize && fontSizeOptions.some(f => f.value === savedFontSize)) {
        fontSize.value = savedFontSize
      }

      const savedCompactMode = localStorage.getItem(STORAGE_KEYS.compactMode)
      if (savedCompactMode !== null) {
        compactMode.value = savedCompactMode === 'true'
      }

      const savedAutoSave = localStorage.getItem(STORAGE_KEYS.autoSave)
      if (savedAutoSave !== null) {
        autoSave.value = savedAutoSave === 'true'
      }

      const savedNotifications = localStorage.getItem(STORAGE_KEYS.notifications)
      if (savedNotifications) {
        try {
          notifications.value = { ...notifications.value, ...JSON.parse(savedNotifications) }
        } catch (e) {
          console.warn('Failed to parse saved notifications preferences')
        }
      }
    } catch (error) {
      console.warn('Failed to load user preferences:', error)
    }
  }

  /**
   * Save preferences to localStorage
   */
  const savePreferences = () => {
    if (typeof window === 'undefined') return

    try {
      localStorage.setItem(STORAGE_KEYS.theme, theme.value)
      localStorage.setItem(STORAGE_KEYS.language, language.value)
      localStorage.setItem(STORAGE_KEYS.reducedMotion, reducedMotion.value.toString())
      localStorage.setItem(STORAGE_KEYS.highContrast, highContrast.value.toString())
      localStorage.setItem(STORAGE_KEYS.fontSize, fontSize.value)
      localStorage.setItem(STORAGE_KEYS.compactMode, compactMode.value.toString())
      localStorage.setItem(STORAGE_KEYS.autoSave, autoSave.value.toString())
      localStorage.setItem(STORAGE_KEYS.notifications, JSON.stringify(notifications.value))
    } catch (error) {
      console.warn('Failed to save user preferences:', error)
    }
  }

  /**
   * Apply theme to document
   */
  const applyTheme = () => {
    if (typeof document === 'undefined') return

    const root = document.documentElement
    
    // Remove existing theme classes
    root.classList.remove('theme-light', 'theme-dark', 'theme-auto')
    
    // Add current theme class
    root.classList.add(`theme-${theme.value}`)
    
    // Apply dark mode if needed
    if (isDarkMode.value) {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }

    // Apply high contrast if enabled
    if (highContrast.value) {
      root.classList.add('high-contrast')
    } else {
      root.classList.remove('high-contrast')
    }

    // Apply font size
    root.style.setProperty('--user-font-size', fontSizeOptions.find(f => f.value === fontSize.value)?.size || '16px')

    // Apply compact mode
    if (compactMode.value) {
      root.classList.add('compact-mode')
    } else {
      root.classList.remove('compact-mode')
    }

    // Apply reduced motion
    if (reducedMotion.value) {
      root.classList.add('reduce-motion')
    } else {
      root.classList.remove('reduce-motion')
    }
  }

  /**
   * Apply language settings
   */
  const applyLanguage = () => {
    if (typeof document === 'undefined') return

    document.documentElement.lang = language.value
    
    // Set direction for RTL languages (if needed in future)
    const rtlLanguages = ['ar', 'he', 'fa']
    document.documentElement.dir = rtlLanguages.includes(language.value) ? 'rtl' : 'ltr'
  }

  /**
   * Detect system preferences
   */
  const detectSystemPreferences = () => {
    if (typeof window === 'undefined') return

    // Detect dark mode preference
    const darkModeQuery = window.matchMedia('(prefers-color-scheme: dark)')
    const handleDarkModeChange = () => {
      if (theme.value === 'auto') {
        applyTheme()
      }
    }
    darkModeQuery.addEventListener('change', handleDarkModeChange)

    // Detect reduced motion preference
    const reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    const handleReducedMotionChange = (e) => {
      if (!localStorage.getItem(STORAGE_KEYS.reducedMotion)) {
        reducedMotion.value = e.matches
        applyTheme()
      }
    }
    reducedMotionQuery.addEventListener('change', handleReducedMotionChange)
    
    // Set initial reduced motion if not already set
    if (!localStorage.getItem(STORAGE_KEYS.reducedMotion)) {
      reducedMotion.value = reducedMotionQuery.matches
    }

    // Detect high contrast preference
    const highContrastQuery = window.matchMedia('(prefers-contrast: high)')
    const handleHighContrastChange = (e) => {
      if (!localStorage.getItem(STORAGE_KEYS.highContrast)) {
        highContrast.value = e.matches
        applyTheme()
      }
    }
    highContrastQuery.addEventListener('change', handleHighContrastChange)
    
    // Set initial high contrast if not already set
    if (!localStorage.getItem(STORAGE_KEYS.highContrast)) {
      highContrast.value = highContrastQuery.matches
    }

    // Cleanup function
    return () => {
      darkModeQuery.removeEventListener('change', handleDarkModeChange)
      reducedMotionQuery.removeEventListener('change', handleReducedMotionChange)
      highContrastQuery.removeEventListener('change', handleHighContrastChange)
    }
  }

  /**
   * Reset preferences to defaults
   */
  const resetPreferences = () => {
    theme.value = 'auto'
    language.value = 'en'
    reducedMotion.value = false
    highContrast.value = false
    fontSize.value = 'medium'
    compactMode.value = false
    autoSave.value = true
    notifications.value = {
      desktop: true,
      email: true,
      reservationReminders: true,
      systemUpdates: false
    }
    
    // Clear localStorage
    Object.values(STORAGE_KEYS).forEach(key => {
      localStorage.removeItem(key)
    })
    
    // Re-detect system preferences
    detectSystemPreferences()
  }

  /**
   * Export preferences for backup
   */
  const exportPreferences = () => {
    return {
      theme: theme.value,
      language: language.value,
      reducedMotion: reducedMotion.value,
      highContrast: highContrast.value,
      fontSize: fontSize.value,
      compactMode: compactMode.value,
      autoSave: autoSave.value,
      notifications: notifications.value,
      exportDate: new Date().toISOString()
    }
  }

  /**
   * Import preferences from backup
   */
  const importPreferences = (preferences) => {
    try {
      if (preferences.theme && themeOptions.some(t => t.value === preferences.theme)) {
        theme.value = preferences.theme
      }
      if (preferences.language && languageOptions.some(l => l.value === preferences.language)) {
        language.value = preferences.language
      }
      if (typeof preferences.reducedMotion === 'boolean') {
        reducedMotion.value = preferences.reducedMotion
      }
      if (typeof preferences.highContrast === 'boolean') {
        highContrast.value = preferences.highContrast
      }
      if (preferences.fontSize && fontSizeOptions.some(f => f.value === preferences.fontSize)) {
        fontSize.value = preferences.fontSize
      }
      if (typeof preferences.compactMode === 'boolean') {
        compactMode.value = preferences.compactMode
      }
      if (typeof preferences.autoSave === 'boolean') {
        autoSave.value = preferences.autoSave
      }
      if (preferences.notifications && typeof preferences.notifications === 'object') {
        notifications.value = { ...notifications.value, ...preferences.notifications }
      }
      
      return true
    } catch (error) {
      console.error('Failed to import preferences:', error)
      return false
    }
  }

  // Watch for changes and apply them
  watch([theme, highContrast, fontSize, compactMode, reducedMotion], applyTheme)
  watch(language, applyLanguage)
  watch([theme, language, reducedMotion, highContrast, fontSize, compactMode, autoSave, notifications], savePreferences, { deep: true })

  // Initialize on mount
  onMounted(() => {
    loadPreferences()
    const cleanup = detectSystemPreferences()
    applyTheme()
    applyLanguage()
    
    // Cleanup on unmount
    return cleanup
  })

  return {
    // State
    theme,
    language,
    reducedMotion,
    highContrast,
    fontSize,
    compactMode,
    autoSave,
    notifications,
    
    // Computed
    isDarkMode,
    currentLanguageLabel,
    currentFontSizeLabel,
    
    // Options
    themeOptions,
    languageOptions,
    fontSizeOptions,
    
    // Methods
    loadPreferences,
    savePreferences,
    applyTheme,
    applyLanguage,
    resetPreferences,
    exportPreferences,
    importPreferences
  }
}