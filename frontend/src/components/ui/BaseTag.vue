<template>
  <span :class="tagClasses">
    <slot />
  </span>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'BaseTag',
  props: {
    type: {
      type: String,
      default: 'default',
      validator: (value) => [
        'default', 'primary', 'success', 'warning', 'danger', 'info'
      ].includes(value)
    },
    size: {
      type: String,
      default: 'normal',
      validator: (value) => ['small', 'normal', 'large'].includes(value)
    },
    closable: {
      type: Boolean,
      default: false
    }
  },
  emits: ['close'],
  setup(props, { emit }) {
    const tagClasses = computed(() => [
      'base-tag',
      `base-tag--${props.type}`,
      `base-tag--${props.size}`,
      {
        'base-tag--closable': props.closable
      }
    ])

    const handleClose = () => {
      emit('close')
    }

    return {
      tagClasses,
      handleClose
    }
  }
}
</script>

<style scoped>
.base-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  border: 1px solid transparent;
  transition: all 0.2s ease;
}

/* Sizes */
.base-tag--small {
  padding: 2px 6px;
  font-size: 0.625rem;
}

.base-tag--normal {
  padding: 4px 8px;
  font-size: 0.75rem;
}

.base-tag--large {
  padding: 6px 12px;
  font-size: 0.875rem;
}

/* Types */
.base-tag--default {
  background-color: var(--cardiff-gray-100);
  color: var(--cardiff-gray-700);
  border-color: var(--cardiff-gray-200);
}

.base-tag--primary {
  background-color: #EBF8FF;
  color: #2563EB;
  border-color: #BFDBFE;
}

.base-tag--success {
  background-color: #D1FAE5;
  color: #059669;
  border-color: #A7F3D0;
}

.base-tag--warning {
  background-color: #FEF3C7;
  color: #D97706;
  border-color: #FDE68A;
}

.base-tag--danger {
  background-color: #FEE2E2;
  color: #DC2626;
  border-color: #FECACA;
}

.base-tag--info {
  background-color: #E0F2FE;
  color: #0891B2;
  border-color: #BAE6FD;
}

/* Closable */
.base-tag--closable {
  padding-right: 4px;
}

.close-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: transparent;
  border: none;
  cursor: pointer;
  color: currentColor;
  opacity: 0.7;
  transition: opacity 0.2s ease;
}

.close-button:hover {
  opacity: 1;
  background-color: rgba(0, 0, 0, 0.1);
}

/* Hover effects */
.base-tag--default:hover {
  background-color: var(--cardiff-gray-200);
}

.base-tag--primary:hover {
  background-color: #DBEAFE;
}

.base-tag--success:hover {
  background-color: #A7F3D0;
}

.base-tag--warning:hover {
  background-color: #FDE68A;
}

.base-tag--danger:hover {
  background-color: #FECACA;
}

.base-tag--info:hover {
  background-color: #BAE6FD;
}
</style>