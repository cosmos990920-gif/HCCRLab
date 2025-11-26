<template>
  <Teleport to="body">
    <div class="toast-container">
      <Transition
        v-for="toast in toasts"
        :key="toast.id"
        name="toast"
        appear
      >
        <div
          :class="getToastClasses(toast)"
          @click="removeToast(toast.id)"
        >
          <div class="toast-icon">
            <BaseIcon :name="getToastIcon(toast.type)" :size="20" />
          </div>
          <div class="toast-content">
            <div v-if="toast.title" class="toast-title">{{ toast.title }}</div>
            <div class="toast-message">{{ toast.message }}</div>
          </div>
          <button 
            class="toast-close"
            @click.stop="removeToast(toast.id)"
            aria-label="Close notification"
          >
            <BaseIcon name="x" :size="16" />
          </button>
        </div>
      </Transition>
    </div>
  </Teleport>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
import BaseIcon from './BaseIcon.vue'

const toasts = ref([])
let toastId = 0

export default {
  name: 'BaseToast',
  components: {
    BaseIcon
  },
  setup() {
    const removeToast = (id) => {
      const index = toasts.value.findIndex(toast => toast.id === id)
      if (index > -1) {
        toasts.value.splice(index, 1)
      }
    }

    const addToast = (toast) => {
      const id = ++toastId
      const newToast = {
        id,
        type: 'info',
        duration: 5000,
        ...toast
      }
      
      toasts.value.push(newToast)
      
      if (newToast.duration > 0) {
        setTimeout(() => {
          removeToast(id)
        }, newToast.duration)
      }
      
      return id
    }

    const getToastClasses = (toast) => [
      'toast',
      `toast-${toast.type}`,
      {
        'toast-persistent': toast.duration === 0
      }
    ]

    const getToastIcon = (type) => {
      const icons = {
        success: 'check-circle',
        error: 'x-circle',
        warning: 'alert-triangle',
        info: 'info'
      }
      return icons[type] || 'info'
    }

    // Global toast methods
    const toast = {
      success: (message, options = {}) => addToast({ ...options, message, type: 'success' }),
      error: (message, options = {}) => addToast({ ...options, message, type: 'error', duration: 7000 }),
      warning: (message, options = {}) => addToast({ ...options, message, type: 'warning' }),
      info: (message, options = {}) => addToast({ ...options, message, type: 'info' }),
      custom: (options) => addToast(options)
    }

    // Make toast methods globally available
    onMounted(() => {
      if (typeof window !== 'undefined') {
        window.$toast = toast
      }
    })

    onUnmounted(() => {
      if (typeof window !== 'undefined') {
        delete window.$toast
      }
    })

    return {
      toasts,
      removeToast,
      getToastClasses,
      getToastIcon,
      toast
    }
  }
}
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 1rem;
  right: 1rem;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-width: 400px;
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 1rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  border-left: 4px solid;
  cursor: pointer;
  pointer-events: auto;
  transition: all 0.3s ease;
  max-width: 100%;
  word-wrap: break-word;
}

.toast:hover {
  transform: translateX(-4px);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.15);
}

.toast-success {
  border-left-color: var(--color-success);
}

.toast-error {
  border-left-color: var(--color-error);
}

.toast-warning {
  border-left-color: var(--color-warning);
}

.toast-info {
  border-left-color: var(--color-info);
}

.toast-icon {
  flex-shrink: 0;
  margin-top: 0.125rem;
}

.toast-success .toast-icon {
  color: var(--color-success);
}

.toast-error .toast-icon {
  color: var(--color-error);
}

.toast-warning .toast-icon {
  color: var(--color-warning);
}

.toast-info .toast-icon {
  color: var(--color-info);
}

.toast-content {
  flex: 1;
  min-width: 0;
}

.toast-title {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.25rem;
  font-size: 0.875rem;
}

.toast-message {
  color: var(--text-secondary);
  font-size: 0.875rem;
  line-height: 1.4;
}

.toast-close {
  flex-shrink: 0;
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: all 0.2s ease;
  margin-top: -0.25rem;
  margin-right: -0.25rem;
}

.toast-close:hover {
  background: var(--bg-secondary);
  color: var(--text-secondary);
}

.toast-close:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

/* Animations */
.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

/* Responsive design */
@media (max-width: 768px) {
  .toast-container {
    left: 1rem;
    right: 1rem;
    max-width: none;
  }
  
  .toast {
    padding: 0.875rem;
  }
  
  .toast-title,
  .toast-message {
    font-size: 0.8125rem;
  }
}

@media (max-width: 480px) {
  .toast-container {
    top: 0.5rem;
    left: 0.5rem;
    right: 0.5rem;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .toast {
    background: var(--bg-secondary, #1f2937);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
  }
  
  .toast-close:hover {
    background: var(--bg-tertiary, #374151);
  }
}
</style>