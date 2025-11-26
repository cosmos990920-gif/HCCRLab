<template>
  <teleport to="body">
    <transition name="modal" appear>
      <div v-if="isVisible" class="modal-overlay" @click="handleOverlayClick">
        <div
          ref="modalRef"
          :class="modalClasses"
          role="dialog"
          :aria-labelledby="titleId"
          aria-modal="true"
          tabindex="-1"
          @click.stop
        >
          <div class="modal-header">
            <h2 v-if="title" :id="titleId" class="modal-title">{{ title }}</h2>
            <slot name="header" />
            <button
              v-if="closable"
              class="modal-close"
              @click="close"
              aria-label="Close modal"
            >
              <BaseIcon name="close" :size="16" />
            </button>
          </div>
          
          <div class="modal-body">
            <slot />
          </div>
          
          <div v-if="$slots.footer" class="modal-footer">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<script>
import BaseIcon from '@/components/ui/BaseIcon.vue'
import { useModalAccessibility } from '@/composables/useAccessibility'

export default {
  name: 'BaseModal',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: Boolean,
      default: undefined
    },
    visible: {
      type: Boolean,
      default: undefined
    },
    title: {
      type: String,
      default: null
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg', 'xl', 'full'].includes(value)
    },
    closable: {
      type: Boolean,
      default: true
    },
    closeOnOverlay: {
      type: Boolean,
      default: true
    }
  },
  setup() {
    const { modalRef, openModal, closeModal } = useModalAccessibility()
    return { modalRef, openModal, closeModal }
  },
  computed: {
    modalClasses() {
      return [
        'modal-content',
        `modal-${this.size}`
      ]
    },
    titleId() {
      return `modal-title-${this._uid || Math.random().toString(36).substr(2, 9)}`
    },
    isVisible() {
      if (typeof this.modelValue === 'boolean') {
        return this.modelValue
      }
      if (typeof this.visible === 'boolean') {
        return this.visible
      }
      return false
    }
  },
  watch: {
    isVisible: {
      immediate: true,
      async handler(newValue) {
        if (newValue) {
          await this.openModal()
        } else {
          this.closeModal()
        }
      }
    }
  },
  methods: {
    close() {
      if (this.closable) {
        this.$emit('update:modelValue', false)
        this.$emit('update:visible', false)
        this.$emit('close')
      }
    },
    handleOverlayClick() {
      if (this.closeOnOverlay) {
        this.close()
      }
    }
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-content {
  background: white;
  border-radius: 8px;
  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.25);
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  outline: none;
}

/* Size variants */
.modal-sm {
  width: 100%;
  max-width: 400px;
}

.modal-md {
  width: 100%;
  max-width: 600px;
}

.modal-lg {
  width: 100%;
  max-width: 800px;
}

.modal-xl {
  width: 100%;
  max-width: 1200px;
}

.modal-full {
  width: 100vw;
  height: 100vh;
  max-width: none;
  max-height: none;
  border-radius: 0;
}

/* Modal sections */
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem;
  border-bottom: 1px solid #e5e7eb;
  flex-shrink: 0;
}

.modal-title {
  margin: 0;
  font-family: var(--cardiff-font-heading);
  font-weight: 700;
  color: var(--cardiff-black);
  font-size: 1.5rem;
}

.modal-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #6b7280;
  padding: 0.25rem;
  border-radius: 4px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
}

.modal-close:hover {
  background: #f3f4f6;
  color: var(--cardiff-black);
}

.modal-close:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

.modal-body {
  padding: 1.5rem;
  overflow-y: auto;
  flex: 1;
}

.modal-footer {
  padding: 1.5rem;
  border-top: 1px solid #e5e7eb;
  background: #f9fafb;
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  flex-shrink: 0;
}

/* Transitions */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-content,
.modal-leave-active .modal-content {
  transition: transform 0.3s ease;
}

.modal-enter-from .modal-content,
.modal-leave-to .modal-content {
  transform: scale(0.9) translateY(-50px);
}

/* Responsive design */
@media (max-width: 768px) {
  .modal-overlay {
    padding: 0;
  }
  
  .modal-content {
    width: 100vw;
    height: 100vh;
    max-width: none;
    max-height: none;
    border-radius: 0;
  }
  
  .modal-header,
  .modal-body,
  .modal-footer {
    padding: 1rem;
  }
}
</style>