<template>
  <div class="base-select" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" :for="inputId" class="select-label">
      {{ label }}
      <span v-if="required" class="required-indicator" aria-label="required">*</span>
    </label>
    
    <div class="select-wrapper">
      <select
        :id="inputId"
        :value="modelValue"
        :disabled="disabled"
        :required="required"
        :class="['select-input', { 'has-error': hasError }]"
        @change="handleChange"
        @blur="handleBlur"
      >
        <option value="" disabled>{{ placeholder || 'Select an option' }}</option>
        <option
          v-for="option in options"
          :key="option.value"
          :value="option.value"
        >
          {{ option.label }}
        </option>
      </select>
      
      <BaseIcon name="chevron-down" :size="20" class="select-icon" />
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
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseSelect',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: [String, Number],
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
    options: {
      type: Array,
      required: true,
      validator: (options) => {
        return options.every(option => 
          typeof option === 'object' && 
          'value' in option && 
          'label' in option
        )
      }
    },
    disabled: {
      type: Boolean,
      default: false
    },
    required: {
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
    }
  },
  emits: ['update:modelValue', 'change', 'blur'],
  setup(props, { emit }) {
    const inputId = ref(`select-${Math.random().toString(36).substr(2, 9)}`)
    const errorMessage = ref('')
    const hasBeenBlurred = ref(false)

    const hasError = computed(() => {
      return hasBeenBlurred.value && errorMessage.value !== ''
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

    const handleChange = (event) => {
      const value = event.target.value
      emit('update:modelValue', value)
      emit('change', value)
      
      if (hasBeenBlurred.value) {
        validateInput()
      }
    }

    const handleBlur = (event) => {
      hasBeenBlurred.value = true
      validateInput()
      emit('blur', event)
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
      handleChange,
      handleBlur
    }
  }
}
</script>

<style scoped>
.base-select {
  margin-bottom: 1rem;
}

.select-label {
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

.select-wrapper {
  position: relative;
}

.select-input {
  width: 100%;
  padding: 0.75rem 2.5rem 0.75rem 0.75rem;
  border: 1px solid var(--border-color, #D1D5DB);
  border-radius: 8px;
  font-size: 1rem;
  line-height: 1.5;
  color: var(--text-primary, #374151);
  background-color: var(--bg-primary, #FFFFFF);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
  appearance: none;
  cursor: pointer;
}

.select-input:focus {
  outline: none;
  border-color: var(--cardiff-red, #D82027);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.select-input:disabled {
  background-color: var(--bg-disabled, #F9FAFB);
  color: var(--text-disabled, #9CA3AF);
  cursor: not-allowed;
}

.select-input.has-error {
  border-color: var(--color-error, #EF4444);
}

.select-input.has-error:focus {
  border-color: var(--color-error, #EF4444);
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.select-icon {
  position: absolute;
  right: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-secondary, #6B7280);
  pointer-events: none;
  transition: transform 0.2s ease;
}

.is-disabled .select-icon {
  color: var(--text-disabled, #9CA3AF);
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
.select-input:focus-visible {
  outline: 2px solid var(--cardiff-red, #D82027);
  outline-offset: 2px;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
  .select-input {
    border-width: 2px;
  }
  
  .select-input:focus {
    border-width: 3px;
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .select-input,
  .select-icon {
    transition: none;
  }
}
</style>