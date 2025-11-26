<template>
  <div class="form-group" :class="groupClasses">
    <slot />
  </div>
</template>

<script>
export default {
  name: 'BaseFormGroup',
  props: {
    size: {
      type: String,
      default: null,
      validator: (value) => !value || ['sm', 'md', 'lg'].includes(value)
    },
    layout: {
      type: String,
      default: null,
      validator: (value) => !value || ['vertical', 'horizontal', 'inline'].includes(value)
    },
    span: {
      type: [Number, String],
      default: null
    }
  },
  inject: {
    baseForm: {
      default: null
    }
  },
  computed: {
    effectiveSize() {
      return this.size || this.baseForm?.size || 'md'
    },
    effectiveLayout() {
      return this.layout || this.baseForm?.layout || 'vertical'
    },
    groupClasses() {
      return [
        `form-group-${this.effectiveSize}`,
        `form-group-${this.effectiveLayout}`,
        {
          [`form-group-span-${this.span}`]: this.span
        }
      ]
    }
  }
}
</script>

<style scoped>
.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

/* Size variants */
.form-group-sm {
  gap: var(--space-1);
}

.form-group-md {
  gap: var(--space-2);
}

.form-group-lg {
  gap: var(--space-3);
}

/* Layout variants */
.form-group-vertical {
  flex-direction: column;
}

.form-group-horizontal {
  flex-direction: row;
  align-items: center;
  gap: var(--space-4);
}

.form-group-inline {
  flex-direction: row;
  align-items: end;
  gap: var(--space-3);
}

/* Grid span utilities */
.form-group-span-1 { grid-column: span 1; }
.form-group-span-2 { grid-column: span 2; }
.form-group-span-3 { grid-column: span 3; }
.form-group-span-4 { grid-column: span 4; }
.form-group-span-5 { grid-column: span 5; }
.form-group-span-6 { grid-column: span 6; }
.form-group-span-full { grid-column: 1 / -1; }

/* Responsive adjustments */
@media (max-width: 768px) {
  .form-group-horizontal {
    flex-direction: column;
    align-items: stretch;
    gap: var(--space-2);
  }
  
  .form-group-inline {
    flex-direction: column;
    align-items: stretch;
    gap: var(--space-2);
  }
}
</style>