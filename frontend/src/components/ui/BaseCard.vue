<template>
  <div 
    :class="cardClasses" 
    @click="handleClick"
    @keydown="handleKeydown"
    :tabindex="clickable ? '0' : null"
    :role="clickable ? 'button' : null"
    :aria-label="clickable ? ariaLabel : null"
    :aria-describedby="ariaDescribedby"
    :aria-busy="loading"
  >
    <div v-if="$slots.header || title" class="card-header">
      <slot name="header">
        <h3 v-if="title" class="card-title" :id="titleId">{{ title }}</h3>
      </slot>
      <div v-if="$slots.actions" class="card-actions">
        <slot name="actions" />
      </div>
    </div>
    
    <div v-if="$slots.default" class="card-body" :aria-labelledby="title ? titleId : null">
      <slot />
    </div>
    
    <div v-if="$slots.footer" class="card-footer">
      <slot name="footer" />
    </div>
    
    <div v-if="loading" class="card-loading" aria-hidden="true">
      <div class="loading-spinner">
        <svg class="animate-spin" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" opacity="0.25"/>
          <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
        </svg>
      </div>
      <span class="sr-only">Loading...</span>
    </div>
  </div>
</template>

<script>
export default {
  name: 'BaseCard',
  props: {
    title: {
      type: String,
      default: null
    },
    hoverable: {
      type: Boolean,
      default: false
    },
    clickable: {
      type: Boolean,
      default: false
    },
    loading: {
      type: Boolean,
      default: false
    },
    padding: {
      type: String,
      default: 'md',
      validator: (value) => ['none', 'sm', 'md', 'lg'].includes(value)
    },
    shadow: {
      type: String,
      default: 'sm',
      validator: (value) => ['none', 'sm', 'md', 'lg'].includes(value)
    },
    ariaLabel: {
      type: String,
      default: null
    },
    ariaDescribedby: {
      type: String,
      default: null
    }
  },
  computed: {
    cardClasses() {
      return [
        'card',
        `card-padding-${this.padding}`,
        `card-shadow-${this.shadow}`,
        {
          'card-hoverable': this.hoverable,
          'card-clickable': this.clickable,
          'card-loading': this.loading
        }
      ]
    },
    titleId() {
      return this.title ? `card-title-${Math.random().toString(36).substr(2, 9)}` : null
    }
  },
  methods: {
    handleClick(event) {
      if (this.clickable && !this.loading) {
        this.$emit('click', event)
      }
    },
    handleKeydown(event) {
      if (this.clickable && !this.loading) {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          this.$emit('click', event)
        }
      }
    }
  }
}
</script>

<style scoped>
.card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  position: relative;
  transition: all 0.2s ease;
}

.card-hoverable:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
}

.card-clickable {
  cursor: pointer;
}

.card-clickable:hover {
  border-color: var(--cardiff-red);
}

/* Shadow variants */
.card-shadow-none {
  box-shadow: none;
}

.card-shadow-sm {
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.card-shadow-md {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.card-shadow-lg {
  box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
}

/* Padding variants */
.card-padding-none .card-header,
.card-padding-none .card-body,
.card-padding-none .card-footer {
  padding: 0;
}

.card-padding-sm .card-header,
.card-padding-sm .card-body,
.card-padding-sm .card-footer {
  padding: 0.75rem;
}

.card-padding-md .card-header,
.card-padding-md .card-body,
.card-padding-md .card-footer {
  padding: 1.5rem;
}

.card-padding-lg .card-header,
.card-padding-lg .card-body,
.card-padding-lg .card-footer {
  padding: 2rem;
}

/* Card sections */
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #f3f4f6;
  padding: 1.5rem;
}

.card-header:last-child {
  border-bottom: none;
}

.card-title {
  margin: 0;
  font-family: var(--cardiff-font-heading);
  font-weight: 700;
  color: var(--text-primary);
  font-size: 1.25rem;
}

.card-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card-body {
  padding: 1.5rem;
  flex: 1;
}

.card-footer {
  padding: 1.5rem;
  border-top: 1px solid #f3f4f6;
  background-color: #f9fafb;
  border-radius: 0 0 8px 8px;
}

/* Loading state */
.card-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  z-index: 10;
}

.loading-spinner {
  color: var(--cardiff-red);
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

/* Focus styles for accessibility */
.card-clickable:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}
</style>