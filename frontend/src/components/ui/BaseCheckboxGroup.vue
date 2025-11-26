<template>
  <div class="base-checkbox-group" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" class="group-label" :class="{ required: required }">
      {{ label }}
      <span v-if="tooltip" class="tooltip-trigger" @mouseenter="showTooltip = true" @mouseleave="showTooltip = false">
        <BaseIcon name="help" :size="14" />
        <div v-if="showTooltip" class="tooltip">{{ tooltip }}</div>
      </span>
    </label>
    
    <div class="checkbox-list" :class="listClasses">
      <label
        v-for="option in normalizedOptions"
        :key="option.value"
        class="checkbox-item"
        :class="{ 
          'is-disabled': disabled || option.disabled,
          'is-checked': isChecked(option.value)
        }"
      >
        <input
          type="checkbox"
          :value="option.value"
          :checked="isChecked(option.value)"
          :disabled="disabled || option.disabled"
          class="checkbox-input"
          @change="handleChange(option.value, $event)"
        />
        
        <div class="checkbox-box">
          <BaseIcon v-if="isChecked(option.value)" name="check" :size="12" />
        </div>
        
        <div class="checkbox-content">
          <span class="checkbox-label">{{ option.label }}</span>
          <span v-if="option.description" class="checkbox-description">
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
  name: 'BaseCheckboxGroup',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: Array,
      default: () => []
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
        `checkbox-list-${this.layout}`,
        `checkbox-list-${this.size}`,
        {
          [`checkbox-grid-${this.columns}`]: this.layout === 'grid'
        }
      ]
    }
  },
  methods: {
    isChecked(value) {
      return this.modelValue.includes(value)
    },
    
    handleChange(value, event) {
      let newValue = [...this.modelValue]
      
      if (event.target.checked) {
        if (!newValue.includes(value)) {
          newValue.push(value)
        }
      } else {
        newValue = newValue.filter(v => v !== value)
      }
      
      this.$emit('update:modelValue', newValue)
      this.$emit('change', newValue)
      
      if (this.validateOnChange) {
        this.validateField(newValue)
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
.base-checkbox-group {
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

.checkbox-list {
  display: flex;
  gap: var(--space-3);
}

.checkbox-list-vertical {
  flex-direction: column;
}

.checkbox-list-horizontal {
  flex-direction: row;
  flex-wrap: wrap;
}

.checkbox-list-grid {
  display: grid;
  gap: var(--space-3);
}

.checkbox-grid-1 { grid-template-columns: repeat(1, 1fr); }
.checkbox-grid-2 { grid-template-columns: repeat(2, 1fr); }
.checkbox-grid-3 { grid-template-columns: repeat(3, 1fr); }
.checkbox-grid-4 { grid-template-columns: repeat(4, 1fr); }

.checkbox-item {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  cursor: pointer;
  padding: var(--space-2);
  border-radius: var(--radius-md);
  transition: all 0.2s ease;
  user-select: none;
}

.checkbox-item:hover:not(.is-disabled) {
  background: var(--cardiff-gray-50);
}

.checkbox-item.is-disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.checkbox-input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.checkbox-box {
  width: 1.25rem;
  height: 1.25rem;
  border: 2px solid var(--cardiff-gray-300);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-primary);
  transition: all 0.2s ease;
  flex-shrink: 0;
  margin-top: 0.125rem; /* Align with text baseline */
}

.checkbox-item:hover:not(.is-disabled) .checkbox-box {
  border-color: var(--cardiff-red);
}

.checkbox-item.is-checked .checkbox-box {
  background: var(--cardiff-red);
  border-color: var(--cardiff-red);
  color: var(--text-inverse);
}

.checkbox-item.is-disabled .checkbox-box {
  background: var(--cardiff-gray-100);
  border-color: var(--cardiff-gray-200);
}

.checkbox-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  flex: 1;
  min-width: 0;
}

.checkbox-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
}

.checkbox-description {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  line-height: 1.4;
}

.checkbox-item.is-disabled .checkbox-label,
.checkbox-item.is-disabled .checkbox-description {
  color: var(--text-tertiary);
}

/* Size variants */
.checkbox-list-sm .checkbox-box {
  width: 1rem;
  height: 1rem;
}

.checkbox-list-sm .checkbox-label {
  font-size: var(--text-xs);
}

.checkbox-list-sm .checkbox-description {
  font-size: var(--text-xs);
}

.checkbox-list-lg .checkbox-box {
  width: 1.5rem;
  height: 1.5rem;
}

.checkbox-list-lg .checkbox-label {
  font-size: var(--text-base);
}

.checkbox-list-lg .checkbox-description {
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
.base-checkbox-group.has-error .group-label {
  color: var(--color-error);
}

.base-checkbox-group.has-error .checkbox-box {
  border-color: var(--color-error);
}

.base-checkbox-group.is-disabled {
  opacity: 0.6;
}

.base-checkbox-group.is-disabled .group-label {
  color: var(--text-tertiary);
}

/* Responsive Design */
@media (max-width: 768px) {
  .checkbox-list-horizontal {
    flex-direction: column;
  }
  
  .checkbox-list-grid {
    grid-template-columns: 1fr;
  }
  
  .checkbox-item {
    padding: var(--space-3);
  }
}
</style>