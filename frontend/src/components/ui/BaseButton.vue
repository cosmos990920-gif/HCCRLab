<template>
  <button
    :class="buttonClasses"
    :disabled="disabled || loading"
    :type="type"
    :aria-label="ariaLabel"
    :aria-describedby="ariaDescribedby"
    :aria-pressed="ariaPressed"
    @click="handleClick"
  >
    <span v-if="loading" class="btn-spinner" aria-hidden="true">
      <svg class="animate-spin" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" opacity="0.25"/>
        <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
      </svg>
    </span>
    <span v-if="icon && !loading" class="btn-icon" :class="{ 'btn-icon-only': !$slots.default }" aria-hidden="true">
      {{ icon }}
    </span>
    <span v-if="$slots.default" class="btn-text" :class="{ 'sr-only': loading }">
      <slot />
    </span>
    <span v-if="loading" class="sr-only">Loading...</span>
  </button>
</template>

<script>
export default {
  name: 'BaseButton',
  props: {
    variant: {
      type: String,
      default: 'primary',
      validator: (value) => ['primary', 'secondary', 'outline', 'ghost', 'danger'].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    },
    disabled: {
      type: Boolean,
      default: false
    },
    loading: {
      type: Boolean,
      default: false
    },
    fullWidth: {
      type: Boolean,
      default: false
    },
    icon: {
      type: String,
      default: null
    },
    type: {
      type: String,
      default: 'button',
      validator: (value) => ['button', 'submit', 'reset'].includes(value)
    },
    ariaLabel: {
      type: String,
      default: null
    },
    ariaDescribedby: {
      type: String,
      default: null
    },
    ariaPressed: {
      type: [Boolean, String],
      default: null
    }
  },
  computed: {
    buttonClasses() {
      return [
        'btn',
        `btn-${this.variant}`,
        `btn-${this.size}`,
        {
          'btn-full-width': this.fullWidth,
          'btn-loading': this.loading,
          'btn-disabled': this.disabled
        }
      ]
    }
  },
  methods: {
    handleClick(event) {
      if (!this.disabled && !this.loading) {
        this.$emit('click', event)
      }
    }
  }
}
</script>

<style scoped>
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  font-family: var(--font-family-base);
  font-weight: 500;
  text-transform: none;
  letter-spacing: 0;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s ease;
  text-decoration: none;
  white-space: nowrap;
  position: relative;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.btn:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

.btn:disabled,
.btn-disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Sizes */
.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.75rem;
  min-height: 2.25rem; /* Increased for better touch targets */
  min-width: 2.25rem;
}

.btn-md {
  padding: 0.75rem 1.5rem;
  font-size: 0.875rem;
  min-height: 2.75rem; /* Increased for better touch targets */
  min-width: 2.75rem;
}

.btn-lg {
  padding: 1rem 2rem;
  font-size: 1rem;
  min-height: 3.25rem; /* Increased for better touch targets */
  min-width: 3.25rem;
}

/* Variants */
.btn-primary {
  background-color: var(--cardiff-red);
  color: white;
  border-color: var(--cardiff-red);
}

.btn-primary:hover:not(:disabled) {
  background-color: var(--cardiff-red-dark);
  border-color: var(--cardiff-red-dark);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(220, 38, 38, 0.3);
}

.btn-secondary {
  background-color: var(--cardiff-gray-800);
  color: white;
  border-color: var(--cardiff-gray-800);
}

.btn-secondary:hover:not(:disabled) {
  background-color: var(--cardiff-gray-900);
  border-color: var(--cardiff-gray-900);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(31, 41, 55, 0.3);
}

.btn-outline {
  background-color: transparent;
  color: var(--cardiff-red);
  border-color: var(--cardiff-red);
}

.btn-outline:hover:not(:disabled) {
  background-color: var(--cardiff-red);
  color: white;
  transform: translateY(-1px);
}

.btn-ghost {
  background-color: transparent;
  color: var(--cardiff-red);
  border-color: transparent;
}

.btn-ghost:hover:not(:disabled) {
  background-color: var(--cardiff-red-50);
  border-color: var(--cardiff-red-200);
}

.btn-danger {
  background-color: var(--color-error);
  color: white;
  border-color: var(--color-error);
}

.btn-danger:hover:not(:disabled) {
  background-color: var(--cardiff-red-dark);
  border-color: var(--cardiff-red-dark);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(239, 68, 68, 0.3);
}

/* Full width */
.btn-full-width {
  width: 100%;
}

/* Icon styles */
.btn-icon {
  display: flex;
  align-items: center;
  font-size: 1.2em;
}

.btn-icon-only {
  margin: 0;
}

.btn-text {
  display: flex;
  align-items: center;
}

/* Loading spinner */
.btn-spinner {
  display: flex;
  align-items: center;
}

.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* Loading state */
.btn-loading {
  pointer-events: none;
}
</style>