<template>
  <div class="base-radio-group" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" class="group-label" :class="{ required: required }">
      {{ label }}
      <span v-if="tooltip" class="tooltip-trigger" @mouseenter="showTooltip = true" @mouseleave="showTooltip = false">
        <BaseIcon name="help" :size="14" />
        <div v-if="showTooltip" class="tooltip">{{ tooltip }}</div>
      </span>
    </label>
    
    <div class="radio-list" :class="listClasses">
      <label
        v-for="option in normalizedOptions"
        :key="option.value"
        class="radio-item"
        :class="{ 
          'is-disabled': disabled || option.disabled,
          'is-selected': modelValue === option.value
        }"
      >
        <input
          type="radio"
          :name="radioName"
          :value="option.value"
          :checked="modelValue === option.value"
          :disabled="disabled || option.disabled"
          class="radio-input"
          @change="handleChange(option.value)"
        />
        
        <div class="radio-circle">
          <div v-if="modelValue === option.value" class="radio-dot"></div>
        </div>
        
        <div class="radio-content">
          <span class="radio-label">{{ option.label }}</span>
          <span v-if="option.description" class="radio-description">
            {{ option.description }}
          </span>
        </div>
      </label>
    </div>
    
    <div v-if="helpText || hasError" class="group-feedback">
      <p v-if="hasError" class="error-message">{{ errorMessage }}</p>
      <p v-else-if="helpText" class="help-text">{{ helpText }}</p>
    </div>
  </div>
</template>

<script>
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseRadioGroup',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: [String, Number, Boolean],
      default: null
    },
    options: {
      type: Array,
      required: true
    },
    label: {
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
    layout: {
      type: String,
      default: 'vertical',
      validator: (value) => ['vertical', 'horizontal', 'grid'].includes(value)
    },
    columns: {
      type: Number,
      default: 2
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    },
    validateOnChange: {
      type: Boolean,
      default: true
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
  emits: ['update:modelValue', 'change', 'validate'],
  data() {
    return {
      showTooltip: false,
      internalError: null
    }
  },
  computed: {
    radioName() {
      return `radio-group-${this._uid || Math.random().toString(36).substr(2, 9)}`
    },
    normalizedOptions() {
      return this.options.map(option => {
        if (typeof option === 'string' || typeof option === 'number') {
          return { 
            label: option, 
            value: option, 
            disabled: false,
            description: null
          }
        }
        return {
          label: option.label || option.text || option.name,
          value: option.value !== undefined ? option.value : option.label,
          disabled: option.disabled || false,
          description: option.description || null
        }
      })
    },
    hasError() {
      return !!(this.errorMessage || this.internalError)
    },
    listClasses() {
      return [
        `radio-list-${this.layout}`,
        `radio-list-${this.size}`,
        {
          [`radio-grid-${this.columns}`]: this.layout === 'grid'
        }
      ]
    }
  },
  methods: {
    handleChange(value) {
      this.$emit('update:modelValue', value)
      this.$emit('change', value)
      
      if (this.validateOnChange) {
        this.validateField(value)
      }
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
    }
  }
}
</script>

<style scoped>
.base-radio-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.group-label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
}

.group-label.required::after {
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

.radio-list {
  display: flex;
  gap: var(--space-3);
}

.radio-list-vertical {
  flex-direction: column;
}

.radio-list-horizontal {
  flex-direction: row;
  flex-wrap: wrap;
}

.radio-list-grid {
  display: grid;
  gap: var(--space-3);
}

.radio-grid-1 { grid-template-columns: repeat(1, 1fr); }
.radio-grid-2 { grid-template-columns: repeat(2, 1fr); }
.radio-grid-3 { grid-template-columns: repeat(3, 1fr); }
.radio-grid-4 { grid-template-columns: repeat(4, 1fr); }

.radio-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  cursor: pointer;
  padding: var(--space-2);
  border-radius: var(--radius-md);
  transition: all 0.2s ease;
  user-select: none;
}

.radio-item:hover:not(.is-disabled) {
  background: var(--cardiff-gray-50);
}

.radio-item.is-disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.radio-input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.radio-circle {
  width: 1.25rem;
  height: 1.25rem;
  border: 2px solid var(--cardiff-gray-300);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-primary);
  transition: all 0.2s ease;
  flex-shrink: 0;
  margin-top: 0.125rem; /* Align with text baseline */
}

.radio-item:hover:not(.is-disabled) .radio-circle {
  border-color: var(--cardiff-red);
}

.radio-item.is-selected .radio-circle {
  border-color: var(--cardiff-red);
}

.radio-item.is-disabled .radio-circle {
  background: var(--cardiff-gray-100);
  border-color: var(--cardiff-gray-200);
}

.radio-dot {
  width: 0.5rem;
  height: 0.5rem;
  background: var(--cardiff-red);
  border-radius: 50%;
  transition: all 0.2s ease;
}

.radio-item.is-disabled .radio-dot {
  background: var(--cardiff-gray-400);
}

.radio-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  flex: 1;
  min-width: 0;
}

.radio-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
}

.radio-description {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  line-height: 1.4;
}

.radio-item.is-disabled .radio-label,
.radio-item.is-disabled .radio-description {
  color: var(--text-tertiary);
}

/* Size variants */
.radio-list-sm .radio-circle {
  width: 1rem;
  height: 1rem;
}

.radio-list-sm .radio-dot {
  width: 0.375rem;
  height: 0.375rem;
}

.radio-list-sm .radio-label {
  font-size: var(--text-xs);
}

.radio-list-sm .radio-description {
  font-size: var(--text-xs);
}

.radio-list-lg .radio-circle {
  width: 1.5rem;
  height: 1.5rem;
}

.radio-list-lg .radio-dot {
  width: 0.625rem;
  height: 0.625rem;
}

.radio-list-lg .radio-label {
  font-size: var(--text-base);
}

.radio-list-lg .radio-description {
  font-size: var(--text-sm);
}

.group-feedback {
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
.base-radio-group.has-error .group-label {
  color: var(--color-error);
}

.base-radio-group.has-error .radio-circle {
  border-color: var(--color-error);
}

.base-radio-group.is-disabled {
  opacity: 0.6;
}

.base-radio-group.is-disabled .group-label {
  color: var(--text-tertiary);
}

/* Responsive Design */
@media (max-width: 768px) {
  .radio-list-horizontal {
    flex-direction: column;
  }
  
  .radio-list-grid {
    grid-template-columns: 1fr;
  }
  
  .radio-item {
    padding: var(--space-3);
  }
}
</style>