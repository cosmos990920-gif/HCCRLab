<template>
  <form :class="formClasses" @submit="handleSubmit" @reset="handleReset">
    <slot :validate="validate" :errors="errors" :hasErrors="hasErrors" :reset="reset" />
  </form>
</template>

<script>
import { FormValidator, AutoSave } from '@/utils/validation'

export default {
  name: 'BaseForm',
  props: {
    validator: {
      type: FormValidator,
      default: null
    },
    autoSave: {
      type: [Boolean, String],
      default: false
    },
    autoSaveInterval: {
      type: Number,
      default: 30000 // 30 seconds
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    },
    layout: {
      type: String,
      default: 'vertical',
      validator: (value) => ['vertical', 'horizontal', 'inline'].includes(value)
    },
    disabled: {
      type: Boolean,
      default: false
    }
  },
  emits: ['submit', 'reset', 'validate', 'auto-save-restore'],
  data() {
    return {
      errors: {},
      autoSaveInstance: null,
      formData: {}
    }
  },
  computed: {
    formClasses() {
      return [
        'base-form',
        `form-${this.size}`,
        `form-${this.layout}`,
        {
          'form-disabled': this.disabled,
          'has-errors': this.hasErrors
        }
      ]
    },
    hasErrors() {
      return Object.keys(this.errors).length > 0
    }
  },
  mounted() {
    if (this.autoSave) {
      this.initAutoSave()
    }
  },
  beforeUnmount() {
    if (this.autoSaveInstance) {
      this.autoSaveInstance.stopAutoSave()
    }
  },
  methods: {
    handleSubmit(event) {
      event.preventDefault()
      
      if (this.disabled) return
      
      const isValid = this.validate()
      if (isValid) {
        // Clear auto-saved data on successful submit
        if (this.autoSaveInstance) {
          this.autoSaveInstance.clear()
        }
        this.$emit('submit', event)
      }
    },
    
    handleReset(event) {
      this.reset()
      this.$emit('reset', event)
    },
    
    validate() {
      if (!this.validator) return true
      
      const result = this.validator.validateAll(this.formData)
      this.errors = result.errors
      
      this.$emit('validate', result)
      return result.valid
    },
    
    validateField(name, value) {
      if (!this.validator) return { valid: true, message: null }
      
      const result = this.validator.validateField(name, value)
      
      if (result.valid) {
        delete this.errors[name]
      } else {
        this.errors[name] = result.message
      }
      
      // Trigger reactivity
      this.errors = { ...this.errors }
      
      return result
    },
    
    reset() {
      this.errors = {}
      this.formData = {}
      
      if (this.validator) {
        this.validator.clearAllErrors()
      }
      
      if (this.autoSaveInstance) {
        this.autoSaveInstance.clear()
      }
    },
    
    setFieldValue(name, value) {
      this.formData[name] = value
      
      // Validate field if validator is present
      if (this.validator) {
        this.validateField(name, value)
      }
    },
    
    getFieldValue(name) {
      return this.formData[name]
    },
    
    getFieldError(name) {
      return this.errors[name] || null
    },
    
    setFieldError(name, error) {
      if (error) {
        this.errors[name] = error
      } else {
        delete this.errors[name]
      }
      this.errors = { ...this.errors }
    },
    
    clearFieldError(name) {
      delete this.errors[name]
      this.errors = { ...this.errors }
    },
    
    initAutoSave() {
      const key = typeof this.autoSave === 'string' ? this.autoSave : `form-autosave-${this._uid}`
      this.autoSaveInstance = new AutoSave(key, this.autoSaveInterval)
      
      // Check for saved data
      const savedData = this.autoSaveInstance.getSavedData()
      if (savedData) {
        this.formData = { ...savedData }
        this.$emit('auto-save-restore', savedData)
      }
      
      // Start auto-save
      this.autoSaveInstance.startAutoSave(() => this.formData)
    },
    
    getAutoSavedData() {
      return this.autoSaveInstance?.getSavedData() || null
    },
    
    hasAutoSavedData() {
      return this.autoSaveInstance?.hasSavedData() || false
    },
    
    clearAutoSavedData() {
      this.autoSaveInstance?.clear()
    }
  },
  
  // Provide form context to child components
  provide() {
    return {
      baseForm: {
        setFieldValue: this.setFieldValue,
        getFieldValue: this.getFieldValue,
        getFieldError: this.getFieldError,
        setFieldError: this.setFieldError,
        clearFieldError: this.clearFieldError,
        validateField: this.validateField,
        disabled: this.disabled,
        size: this.size,
        layout: this.layout
      }
    }
  }
}
</script>

<style scoped>
.base-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

/* Size variants */
.form-sm {
  gap: var(--space-4);
}

.form-md {
  gap: var(--space-6);
}

.form-lg {
  gap: var(--space-8);
}

/* Layout variants */
.form-vertical {
  flex-direction: column;
}

.form-horizontal {
  flex-direction: column;
}

.form-horizontal :deep(.form-group) {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: var(--space-4);
  align-items: start;
}

.form-horizontal :deep(.form-group .input-label),
.form-horizontal :deep(.form-group .select-label),
.form-horizontal :deep(.form-group .textarea-label) {
  margin-bottom: 0;
  padding-top: var(--space-3);
}

.form-inline {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: end;
  gap: var(--space-4);
}

.form-inline :deep(.form-group) {
  flex: 0 0 auto;
  margin-bottom: 0;
}

/* Disabled state */
.form-disabled {
  opacity: 0.6;
  pointer-events: none;
}

/* Error state */
.has-errors {
  /* Add any form-level error styling if needed */
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .form-horizontal {
    flex-direction: column;
  }
  
  .form-horizontal :deep(.form-group) {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }
  
  .form-horizontal :deep(.form-group .input-label),
  .form-horizontal :deep(.form-group .select-label),
  .form-horizontal :deep(.form-group .textarea-label) {
    padding-top: 0;
    margin-bottom: var(--space-1);
  }
  
  .form-inline {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>