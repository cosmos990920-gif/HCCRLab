<template>
  <div class="base-textarea" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" :for="inputId" class="textarea-label">
      {{ label }}
      <span v-if="required" class="required-indicator" aria-label="required">*</span>
    </label>
    
    <div class="textarea-wrapper">
      <textarea
        :id="inputId"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :rows="rows"
        :maxlength="maxlength"
        :class="['textarea-input', { 'has-error': hasError }]"
        @input="handleInput"
        @blur="handleBlur"
        @focus="handleFocus"
      ></textarea>
      
      <div v-if="showCharCount" class="char-count">
        {{ currentLength }}{{ maxlength ? `/${maxlength}` : '' }}
      </div>
    </div>
    
    <div v-if="helpText && !hasError" class="help-text">
      {{ helpText }}
    </div>
    
    <div v-if="hasError" class="error-text" role="alert">
      {{ errorMessage }}
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'

export default {
  name: 'BaseTextarea',
  props: {
    modelValue: {
      type: String,
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    disabled: {
      type: Boolean,
      default: false
    },
    required: {
      type: Boolean,
      default: false
    },
    rows: {
      type: Number,
      default: 4
    },
    maxlength: {
      type: Number,
      default: null
    },
    showCharCount: {
      type: Boolean,
      default: false
    },
    rules: {
      type: Array,
      default: () => []
    },
    helpText: {
      type: String,
      default: ''
    },
    autoResize: {
      type: Boolean,
      default: false
    }
  },
  emits: ['update:modelValue', 'input', 'blur', 'focus'],
  setup(props, { emit }) {
    const inputId = ref(`textarea-${Math.random().toString(36).substr(2, 9)}`)
    const errorMessage = ref('')
    const hasBeenBlurred = ref(false)
    const isFocused = ref(false)

    const hasError = computed(() => {
      return hasBeenBlurred.value && errorMessage.value !== ''
    })

    const currentLength = computed(() => {
      return props.modelValue ? props.modelValue.length : 0
    })

    const validateInput = () => {
      if (!props.rules || props.rules.length === 0) {
        errorMessage.value = ''
        return true
      }

      for (const rule of props.rules) {
        const result = rule(props.modelValue)
        if (result !== true) {
          errorMessage.value = result
          return false
        }
      }

      errorMessage.value = ''
      return true
    }

    const handleInput = (event) => {
      const value = event.target.value
      
      // Handle maxlength if specified
      if (props.maxlength && value.length > props.maxlength) {
        return
      }
      
      emit('update:modelValue', value)
      emit('input', event)
      
      // Auto-resize if enabled
      if (props.autoResize) {
        autoResize(event.target)
      }
      
      if (hasBeenBlurred.value) {
        validateInput()
      }
    }

    const handleBlur = (event) => {
      hasBeenBlurred.value = true
      isFocused.value = false
      validateInput()
      emit('blur', event)
    }

    const handleFocus = (event) => {
      isFocused.value = true
      emit('focus', event)
    }

    const autoResize = (textarea) => {
      textarea.style.height = 'auto'
      textarea.style.height = textarea.scrollHeight + 'px'
    }

    onMounted(() => {
      if (props.required && !props.modelValue) {
        // Don't show error initially, wait for user interaction
      }
    })

    return {
      inputId,
      hasError,
      errorMessage,
      currentLength,
      isFocused,
      handleInput,
      handleBlur,
      handleFocus
    }
  }
}
</script>

<style scoped>
.base-textarea {
  margin-bottom: 1rem;
}

.textarea-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-primary, #374151);
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.required-indicator {
  color: var(--color-error, #EF4444);
  margin-left: 0.25rem;
}

.textarea-wrapper {
  position: relative;
}

.textarea-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid var(--border-color, #D1D5DB);
  border-radius: 8px;
  font-size: 1rem;
  line-height: 1.5;
  color: var(--text-primary, #374151);
  background-color: var(--bg-primary, #FFFFFF);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
  resize: vertical;
  font-family: inherit;
}

.textarea-input:focus {
  outline: none;
  border-color: var(--cardiff-red, #D82027);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.textarea-input:disabled {
  background-color: var(--bg-disabled, #F9FAFB);
  color: var(--text-disabled, #9CA3AF);
  cursor: not-allowed;
  resize: none;
}

.textarea-input.has-error {
  border-color: var(--color-error, #EF4444);
}

.textarea-input.has-error:focus {
  border-color: var(--color-error, #EF4444);
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.char-count {
  position: absolute;
  bottom: 0.5rem;
  right: 0.75rem;
  font-size: 0.75rem;
  color: var(--text-secondary, #6B7280);
  background-color: var(--bg-primary, #FFFFFF);
  padding: 0.25rem;
  border-radius: 4px;
  pointer-events: none;
}

.help-text {
  font-size: 0.75rem;
  color: var(--text-secondary, #6B7280);
  margin-top: 0.5rem;
  line-height: 1.4;
}

.error-text {
  font-size: 0.75rem;
  color: var(--color-error, #EF4444);
  margin-top: 0.5rem;
  line-height: 1.4;
}

/* Focus styles for accessibility */
.textarea-input:focus-visible {
  outline: 2px solid var(--cardiff-red, #D82027);
  outline-offset: 2px;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .textarea-input {
    border-width: 2px;
  }
  
  .textarea-input:focus {
    border-width: 3px;
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .textarea-input {
    transition: none;
  }
}

/* Auto-resize support */
.textarea-input.auto-resize {
  resize: none;
  overflow: hidden;
}
</style>