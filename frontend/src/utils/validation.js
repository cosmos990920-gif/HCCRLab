// Form validation utilities

export const validationRules = {
  // Required field validation
  required: (message = 'This field is required') => {
    return (value) => {
      if (value === null || value === undefined || value === '') {
        return message
      }
      if (typeof value === 'string' && value.trim() === '') {
        return message
      }
      return true
    }
  },

  // Email validation
  email: (message = 'Please enter a valid email address') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      return emailRegex.test(value) || message
    }
  },

  // Minimum length validation
  minLength: (min, message) => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const actualMessage = message || `Must be at least ${min} characters`
      return value.length >= min || actualMessage
    }
  },

  // Maximum length validation
  maxLength: (max, message) => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const actualMessage = message || `Must be no more than ${max} characters`
      return value.length <= max || actualMessage
    }
  },

  // Minimum value validation
  min: (min, message) => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const actualMessage = message || `Must be at least ${min}`
      return Number(value) >= min || actualMessage
    }
  },

  // Maximum value validation
  max: (max, message) => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const actualMessage = message || `Must be no more than ${max}`
      return Number(value) <= max || actualMessage
    }
  },

  // Pattern validation
  pattern: (regex, message = 'Invalid format') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      return regex.test(value) || message
    }
  },

  // Phone number validation
  phone: (message = 'Please enter a valid phone number') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/
      return phoneRegex.test(value.replace(/[\s\-\(\)]/g, '')) || message
    }
  },

  // URL validation
  url: (message = 'Please enter a valid URL') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      try {
        new URL(value)
        return true
      } catch {
        return message
      }
    }
  },

  // Number validation
  number: (message = 'Please enter a valid number') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      return !isNaN(Number(value)) || message
    }
  },

  // Integer validation
  integer: (message = 'Please enter a valid integer') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      return Number.isInteger(Number(value)) || message
    }
  },

  // Date validation
  date: (message = 'Please enter a valid date') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const date = new Date(value)
      return !isNaN(date.getTime()) || message
    }
  },

  // Future date validation
  futureDate: (message = 'Date must be in the future') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const date = new Date(value)
      const now = new Date()
      return date > now || message
    }
  },

  // Past date validation
  pastDate: (message = 'Date must be in the past') => {
    return (value) => {
      if (!value) return true // Allow empty if not required
      const date = new Date(value)
      const now = new Date()
      return date < now || message
    }
  },

  // Custom validation
  custom: (validator, message = 'Invalid value') => {
    return (value) => {
      try {
        const result = validator(value)
        return result === true || message
      } catch (error) {
        return message
      }
    }
  },

  // Confirm field validation (for password confirmation, etc.)
  confirm: (otherValue, message = 'Values do not match') => {
    return (value) => {
      return value === otherValue || message
    }
  },

  // File validation
  file: (options = {}) => {
    const { 
      maxSize = 5 * 1024 * 1024, // 5MB default
      allowedTypes = [],
      message = 'Invalid file'
    } = options
    
    return (file) => {
      if (!file) return true // Allow empty if not required
      
      if (!(file instanceof File)) {
        return 'Please select a valid file'
      }
      
      if (maxSize && file.size > maxSize) {
        const sizeMB = Math.round(maxSize / (1024 * 1024))
        return `File size must be less than ${sizeMB}MB`
      }
      
      if (allowedTypes.length > 0 && !allowedTypes.includes(file.type)) {
        return `File type must be one of: ${allowedTypes.join(', ')}`
      }
      
      return true
    }
  },

  // Array validation (for multi-select, checkboxes, etc.)
  array: (options = {}) => {
    const {
      minItems = 0,
      maxItems = Infinity,
      message = 'Invalid selection'
    } = options
    
    return (value) => {
      if (!value) return minItems === 0 || 'Please select at least one item'
      
      if (!Array.isArray(value)) {
        return message
      }
      
      if (value.length < minItems) {
        return `Please select at least ${minItems} item${minItems > 1 ? 's' : ''}`
      }
      
      if (value.length > maxItems) {
        return `Please select no more than ${maxItems} item${maxItems > 1 ? 's' : ''}`
      }
      
      return true
    }
  },

  // Conditional validation
  when: (condition, rules) => {
    return (value, allValues = {}) => {
      const shouldValidate = typeof condition === 'function' 
        ? condition(allValues) 
        : condition
      
      if (!shouldValidate) return true
      
      for (const rule of rules) {
        const result = rule(value, allValues)
        if (result !== true) {
          return result
        }
      }
      
      return true
    }
  }
}

// Form validation helper class
export class FormValidator {
  constructor() {
    this.fields = new Map()
    this.errors = new Map()
  }

  // Add field with validation rules
  addField(name, rules = []) {
    this.fields.set(name, rules)
    return this
  }

  // Validate a single field
  validateField(name, value) {
    const rules = this.fields.get(name) || []
    
    for (const rule of rules) {
      const result = rule(value)
      if (result !== true) {
        this.errors.set(name, result)
        return { valid: false, message: result }
      }
    }
    
    this.errors.delete(name)
    return { valid: true, message: null }
  }

  // Validate all fields
  validateAll(values) {
    let isValid = true
    const errors = {}

    for (const [name, rules] of this.fields) {
      const value = values[name]
      const result = this.validateField(name, value)
      
      if (!result.valid) {
        isValid = false
        errors[name] = result.message
      }
    }

    return { valid: isValid, errors }
  }

  // Get error for a field
  getError(name) {
    return this.errors.get(name) || null
  }

  // Get all errors
  getAllErrors() {
    return Object.fromEntries(this.errors)
  }

  // Clear error for a field
  clearError(name) {
    this.errors.delete(name)
  }

  // Clear all errors
  clearAllErrors() {
    this.errors.clear()
  }

  // Check if form has any errors
  hasErrors() {
    return this.errors.size > 0
  }
}

// Common validation rule combinations
export const commonRules = {
  requiredEmail: [
    validationRules.required(),
    validationRules.email()
  ],
  
  requiredText: (minLength = 1) => [
    validationRules.required(),
    validationRules.minLength(minLength)
  ],
  
  optionalEmail: [
    validationRules.email()
  ],
  
  password: (minLength = 8) => [
    validationRules.required(),
    validationRules.minLength(minLength, `Password must be at least ${minLength} characters`),
    validationRules.pattern(
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      'Password must contain at least one uppercase letter, one lowercase letter, and one number'
    )
  ],
  
  confirmPassword: (originalPassword) => [
    validationRules.required(),
    validationRules.confirm(originalPassword, 'Passwords do not match')
  ],
  
  requiredSelect: [
    validationRules.required('Please select an option')
  ],
  
  phoneNumber: [
    validationRules.phone()
  ],
  
  requiredPhoneNumber: [
    validationRules.required(),
    validationRules.phone()
  ],
  
  url: [
    validationRules.url()
  ],
  
  requiredUrl: [
    validationRules.required(),
    validationRules.url()
  ],
  
  // File validation rules
  requiredFile: [
    validationRules.required('Please select a file')
  ],
  
  imageFile: [
    validationRules.file({
      allowedTypes: ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
      maxSize: 5 * 1024 * 1024, // 5MB
      message: 'Please select a valid image file (JPEG, PNG, GIF, or WebP)'
    })
  ],
  
  documentFile: [
    validationRules.file({
      allowedTypes: ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
      maxSize: 10 * 1024 * 1024, // 10MB
      message: 'Please select a valid document file (PDF, DOC, or DOCX)'
    })
  ],
  
  // Array validation rules
  requiredSelection: (minItems = 1) => [
    validationRules.array({
      minItems,
      message: `Please select at least ${minItems} option${minItems > 1 ? 's' : ''}`
    })
  ],
  
  limitedSelection: (maxItems) => [
    validationRules.array({
      maxItems,
      message: `Please select no more than ${maxItems} option${maxItems > 1 ? 's' : ''}`
    })
  ]
}

// Auto-save functionality
export class AutoSave {
  constructor(key, saveInterval = 30000) { // 30 seconds default
    this.key = key
    this.saveInterval = saveInterval
    this.timer = null
    this.data = this.load()
  }

  // Save data to localStorage
  save(data) {
    try {
      const saveData = {
        data,
        timestamp: Date.now(),
        version: '1.0'
      }
      localStorage.setItem(this.key, JSON.stringify(saveData))
      this.data = data
    } catch (error) {
      console.warn('Failed to auto-save form data:', error)
    }
  }

  // Load data from localStorage
  load() {
    try {
      const saved = localStorage.getItem(this.key)
      if (saved) {
        const parsed = JSON.parse(saved)
        // Check if data is not too old (24 hours)
        const maxAge = 24 * 60 * 60 * 1000
        if (Date.now() - parsed.timestamp < maxAge) {
          return parsed.data
        }
      }
    } catch (error) {
      console.warn('Failed to load auto-saved form data:', error)
    }
    return null
  }

  // Start auto-save timer
  startAutoSave(getData) {
    this.stopAutoSave()
    this.timer = setInterval(() => {
      const currentData = getData()
      if (currentData && Object.keys(currentData).length > 0) {
        this.save(currentData)
      }
    }, this.saveInterval)
  }

  // Stop auto-save timer
  stopAutoSave() {
    if (this.timer) {
      clearInterval(this.timer)
      this.timer = null
    }
  }

  // Clear saved data
  clear() {
    try {
      localStorage.removeItem(this.key)
      this.data = null
    } catch (error) {
      console.warn('Failed to clear auto-saved form data:', error)
    }
  }

  // Get saved data
  getSavedData() {
    return this.data
  }

  // Check if there is saved data
  hasSavedData() {
    return this.data !== null && Object.keys(this.data).length > 0
  }
}

export default {
  validationRules,
  FormValidator,
  commonRules,
  AutoSave
}