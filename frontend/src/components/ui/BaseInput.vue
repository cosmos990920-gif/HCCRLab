<template>
  <div class="base-input" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" class="input-label" :class="{ required: required }">
      {{ label }}
      <span v-if="tooltip" class="tooltip-trigger" @mouseenter="showTooltip = true" @mouseleave="showTooltip = false">
        <BaseIcon name="help" :size="14" />
        <div v-if="showTooltip" class="tooltip">{{ tooltip }}</div>
      </span>
    </label>
    
    <div class="input-wrapper">
      <div v-if="$slots.prefix" class="input-prefix">
        <slot name="prefix" />
      </div>
      
      <input
        :id="inputId"
        ref="input"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        :maxlength="maxlength"
        :minlength="minlength"
        :min="min"
        :max="max"
        :step="step"
        :autocomplete="autocomplete"
        :class="inputClasses"
        :aria-describedby="ariaDescribedby"
        :aria-invalid="hasError"
        :aria-required="required"
        @input="handleInput"
        @blur="handleBlur"
        @focus="handleFocus"
        @keydown="handleKeydown"
      />
      
      <div v-if="$slots.suffix || clearable || loading" class="input-suffix">
        <button
          v-if="clearable && modelValue && !disabled"
          type="button"
          class="clear-button"
          @click="clearValue"
        >
          <BaseIcon name="close" :size="16" />
        </button>
        <div v-if="loading" class="loading-spinner">
          <BaseIcon name="loading" :size="16" />
        </div>
        <slot name="suffix" />
      </div>
    </div>
    
    <div v-if="helpText || hasError" class="input-feedback">
      <p v-if="hasError" :id="`${inputId}-error`" class="error-message" role="alert">{{ errorMessage || internalError }}</p>
      <p v-else-if="helpText" :id="`${inputId}-help`" class="help-text">{{ helpText }}</p>
    </div>
  </div>
</template>

<script>
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseInput',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: [String, Number],
      default: ''
    },
    type: {
      type: String,
      default: 'text',
      validator: (value) => [
        'text', 'password', 'email', 'number', 'tel', 'url', 'search', 'date', 'time', 'datetime-local'
      ].includes(value)
    },
    label: {
      type: String,
      default: null
    },
    placeholder: {
      type: String,
      default: null
    },
    helpText: {
      type: String,
      default: null
    },
    tooltip: {
      type: String,
      default: null
    },
    required: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    },
    readonly: {
      type: Boolean,
      default: false
    },
    loading: {
      type: Boolean,
      default: false
    },
    clearable: {
      type: Boolean,
      default: false
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    },
    maxlength: {
      type: [String, Number],
      default: null
    },
    minlength: {
      type: [String, Number],
      default: null
    },
    min: {
      type: [String, Number],
      default: null
    },
    max: {
      type: [String, Number],
      default: null
    },
    step: {
      type: [String, Number],
      default: null
    },
    autocomplete: {
      type: String,
      default: null
    },
    validateOnBlur: {
      type: Boolean,
      default: true
    },
    validateOnInput: {
      type: Boolean,
      default: false
    },
    rules: {
      type: Array,
      default: () => []
    },
    errorMessage: {
      type: String,
      default: null
    }
  },
  emits: ['update:modelValue', 'blur', 'focus', 'clear', 'keydown', 'validate'],
  data() {
    return {
      focused: false,
      showTooltip: false,
      internalError: null
    }
  },
  computed: {
    inputId() {
      return `input-${this._uid || Math.random().toString(36).substr(2, 9)}`
    },
    hasError() {
      return !!(this.errorMessage || this.internalError)
    },
    inputClasses() {
      return [
        'input-field',
        `input-${this.size}`,
        {
          'has-prefix': this.$slots.prefix,
          'has-suffix': this.$slots.suffix || this.clearable || this.loading,
          'is-focused': this.focused,
          'has-error': this.hasError,
          'is-disabled': this.disabled,
          'is-readonly': this.readonly
        }
      ]
    },
    ariaDescribedby() {
      const ids = []
      if (this.helpText) ids.push(`${this.inputId}-help`)
      if (this.hasError) ids.push(`${this.inputId}-error`)
      return ids.length > 0 ? ids.join(' ') : null
    }
  },
  methods: {
    handleInput(event) {
      const value = event.target.value
      this.$emit('update:modelValue', value)
      
      if (this.validateOnInput) {
        this.validateField(value)
      }
    },
    handleBlur(event) {
      this.focused = false
      this.$emit('blur', event)
      
      if (this.validateOnBlur) {
        this.validateField(this.modelValue)
      }
    },
    handleFocus(event) {
      this.focused = true
      this.$emit('focus', event)
    },
    handleKeydown(event) {
      this.$emit('keydown', event)
    },
    clearValue() {
      this.$emit('update:modelValue', '')
      this.$emit('clear')
      this.internalError = null
    },
    validateField(value) {
      if (!this.rules.length) return true
      
      for (const rule of this.rules) {
        const result = rule(value)
        if (result !== true) {
          this.internalError = result
          this.$emit('validate', { valid: false, message: result })
          return false
        }
      }
      
      this.internalError = null
      this.$emit('validate', { valid: true, message: null })
      return true
    },
    focus() {
      this.$refs.input?.focus()
    },
    blur() {
      this.$refs.input?.blur()
    }
  }
}
</script>

<style scoped>
.base-input {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.input-label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
}

.input-label.required::after {
  content: '*';
  color: var(--color-error);
  margin-left: var(--space-1);
}

.tooltip-trigger {
  position: relative;
  display: inline-flex;
  align-items: center;
  cursor: help;
  color: var(--text-tertiary);
}

.tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  background: var(--cardiff-gray-900);
  color: var(--text-inverse);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-xs);
  white-space: nowrap;
  z-index: 1000;
  margin-bottom: var(--space-1);
}

.tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 4px solid transparent;
  border-top-color: var(--cardiff-gray-900);
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-field {
  width: 100%;
  padding: var(--space-3);
  border: 1px solid var(--cardiff-gray-300);
  border-radius: var(--radius-md);
  font-size: var(--text-base);
  font-family: var(--font-family-base);
  background: var(--bg-primary);
  transition: all 0.2s ease;
  outline: none;
}

.input-field:hover:not(:disabled) {
  border-color: var(--cardiff-gray-400);
}

.input-field:focus,
.input-field.is-focused {
  border-color: var(--cardiff-red);
  box-shadow: 0 0 0 3px rgba(216, 32, 39, 0.1);
}

.input-field.has-error {
  border-color: var(--color-error);
}

.input-field.has-error:focus {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.input-field:disabled,
.input-field.is-disabled {
  background: var(--cardiff-gray-50);
  color: var(--text-tertiary);
  cursor: not-allowed;
}

.input-field:readonly,
.input-field.is-readonly {
  background: var(--cardiff-gray-50);
  cursor: default;
}

/* Size variants */
.input-sm {
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-sm);
  min-height: 2rem;
}

.input-md {
  padding: var(--space-3);
  font-size: var(--text-base);
  min-height: 2.5rem;
}

.input-lg {
  padding: var(--space-4);
  font-size: var(--text-lg);
  min-height: 3rem;
}

/* Prefix and suffix */
.input-field.has-prefix {
  padding-left: 2.5rem;
}

.input-field.has-suffix {
  padding-right: 2.5rem;
}

.input-prefix,
.input-suffix {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  gap: var(--space-1);
  color: var(--text-tertiary);
  pointer-events: none;
}

.input-prefix {
  left: var(--space-3);
}

.input-suffix {
  right: var(--space-3);
}

.clear-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 1.5rem;
  height: 1.5rem;
  border: none;
  background: none;
  color: var(--text-tertiary);
  cursor: pointer;
  border-radius: var(--radius-sm);
  transition: all 0.2s ease;
  pointer-events: auto;
}

.clear-button:hover {
  background: var(--cardiff-gray-100);
  color: var(--text-secondary);
}

.loading-spinner {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Feedback */
.input-feedback {
  min-height: 1.25rem;
}

.error-message {
  color: var(--color-error);
  font-size: var(--text-xs);
  margin: 0;
  line-height: 1.4;
}

.help-text {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  margin: 0;
  line-height: 1.4;
}

/* States */
.base-input.has-error .input-label {
  color: var(--color-error);
}

.base-input.is-disabled {
  opacity: 0.6;
}

.base-input.is-disabled .input-label {
  color: var(--text-tertiary);
}
</style>