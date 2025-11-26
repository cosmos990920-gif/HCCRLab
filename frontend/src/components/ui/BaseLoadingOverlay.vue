<template>
  <Teleport :to="teleportTo" :disabled="!teleportTo">
    <Transition name="overlay" appear>
      <div v-if="visible" :class="overlayClasses" @click="handleBackdropClick">
        <div class="loading-content" @click.stop>
          <!-- Spinner -->
          <div class="loading-spinner">
            <div v-if="spinnerType === 'default'" class="spinner-default">
              <svg class="animate-spin" width="40" height="40" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none" opacity="0.25"/>
                <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
              </svg>
            </div>
            
            <div v-else-if="spinnerType === 'dots'" class="spinner-dots">
              <div class="dot"></div>
              <div class="dot"></div>
              <div class="dot"></div>
            </div>
            
            <div v-else-if="spinnerType === 'pulse'" class="spinner-pulse">
              <div class="pulse-ring"></div>
              <div class="pulse-ring"></div>
              <div class="pulse-ring"></div>
            </div>
          </div>

          <!-- Text content -->
          <div v-if="title || message" class="loading-text">
            <h3 v-if="title" class="loading-title">{{ title }}</h3>
            <p v-if="message" class="loading-message">{{ message }}</p>
          </div>

          <!-- Progress bar -->
          <div v-if="showProgress && progress !== null" class="loading-progress">
            <BaseProgress 
              :value="progress" 
              :max="progressMax"
              :animated="true"
              :show-label="showProgressLabel"
              variant="primary"
            />
          </div>

          <!-- Cancel button -->
          <div v-if="cancellable" class="loading-actions">
            <BaseButton 
              variant="outline" 
              size="sm"
              @click="$emit('cancel')"
            >
              Cancel
            </BaseButton>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import BaseProgress from './BaseProgress.vue'
import BaseButton from './BaseButton.vue'

export default {
  name: 'BaseLoadingOverlay',
  components: {
    BaseProgress,
    BaseButton
  },
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    title: {
      type: String,
      default: null
    },
    message: {
      type: String,
      default: 'Loading...'
    },
    spinnerType: {
      type: String,
      default: 'default',
      validator: (value) => ['default', 'dots', 'pulse'].includes(value)
    },
    variant: {
      type: String,
      default: 'overlay',
      validator: (value) => ['overlay', 'inline', 'backdrop'].includes(value)
    },
    backdrop: {
      type: Boolean,
      default: true
    },
    backdropDismiss: {
      type: Boolean,
      default: false
    },
    cancellable: {
      type: Boolean,
      default: false
    },
    showProgress: {
      type: Boolean,
      default: false
    },
    progress: {
      type: Number,
      default: null
    },
    progressMax: {
      type: Number,
      default: 100
    },
    showProgressLabel: {
      type: Boolean,
      default: true
    },
    teleportTo: {
      type: String,
      default: 'body'
    },
    zIndex: {
      type: Number,
      default: 9998
    }
  },
  emits: ['cancel', 'backdrop-click'],
  computed: {
    overlayClasses() {
      return [
        'loading-overlay',
        `loading-${this.variant}`,
        {
          'loading-backdrop': this.backdrop,
          'loading-dismissible': this.backdropDismiss
        }
      ]
    }
  },
  methods: {
    handleBackdropClick() {
      if (this.backdropDismiss) {
        this.$emit('backdrop-click')
      }
    }
  }
}
</script>

<style scoped>
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: v-bind(zIndex);
}

.loading-backdrop {
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(2px);
}

.loading-dismissible {
  cursor: pointer;
}

.loading-content {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  max-width: 400px;
  width: 90%;
  text-align: center;
  cursor: default;
}

.loading-inline .loading-content {
  background: transparent;
  box-shadow: none;
  padding: 1rem;
}

.loading-backdrop .loading-content {
  background: white;
}

/* Spinner styles */
.loading-spinner {
  margin-bottom: 1.5rem;
  display: flex;
  justify-content: center;
}

.spinner-default {
  color: var(--cardiff-red);
}

.animate-spin {
  animation: spin 1s linear infinite;
}

.spinner-dots {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.dot {
  width: 8px;
  height: 8px;
  background: var(--cardiff-red);
  border-radius: 50%;
  animation: dot-bounce 1.4s ease-in-out infinite both;
}

.dot:nth-child(1) { animation-delay: -0.32s; }
.dot:nth-child(2) { animation-delay: -0.16s; }

.spinner-pulse {
  position: relative;
  width: 40px;
  height: 40px;
}

.pulse-ring {
  position: absolute;
  border: 2px solid var(--cardiff-red);
  border-radius: 50%;
  animation: pulse-ring 1.25s cubic-bezier(0.215, 0.61, 0.355, 1) infinite;
}

.pulse-ring:nth-child(1) { animation-delay: 0s; }
.pulse-ring:nth-child(2) { animation-delay: 0.25s; }
.pulse-ring:nth-child(3) { animation-delay: 0.5s; }

/* Text content */
.loading-text {
  margin-bottom: 1.5rem;
}

.loading-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.5rem 0;
  font-family: var(--font-family-heading);
}

.loading-message {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.5;
}

/* Progress */
.loading-progress {
  margin-bottom: 1.5rem;
}

/* Actions */
.loading-actions {
  margin-top: 1rem;
}

/* Animations */
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes dot-bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

@keyframes pulse-ring {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  100% {
    transform: scale(1);
    opacity: 0;
  }
}

/* Overlay transitions */
.overlay-enter-active,
.overlay-leave-active {
  transition: all 0.3s ease;
}

.overlay-enter-from,
.overlay-leave-to {
  opacity: 0;
}

.overlay-enter-from .loading-content,
.overlay-leave-to .loading-content {
  transform: scale(0.9);
}

/* Responsive design */
@media (max-width: 768px) {
  .loading-content {
    padding: 1.5rem;
    width: 95%;
  }
  
  .loading-title {
    font-size: var(--text-base);
  }
  
  .loading-message {
    font-size: var(--text-sm);
  }
}

@media (max-width: 480px) {
  .loading-content {
    padding: 1.25rem;
  }
  
  .loading-spinner {
    margin-bottom: 1rem;
  }
  
  .loading-text {
    margin-bottom: 1rem;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .loading-backdrop {
    background: rgba(0, 0, 0, 0.7);
  }
  
  .loading-content {
    background: var(--bg-secondary, #1f2937);
    color: var(--text-primary);
  }
  
  .loading-inline .loading-content {
    background: transparent;
  }
}
</style>