<template>
  <div :class="emptyStateClasses">
    <div class="empty-state-content">
      <!-- Icon or Image -->
      <div class="empty-state-visual">
        <img 
          v-if="image" 
          :src="image" 
          :alt="imageAlt || title"
          class="empty-state-image"
        />
        <div v-else class="empty-state-icon">
          <BaseIcon 
            :name="icon" 
            :size="iconSize"
            :variant="iconVariant"
          />
        </div>
      </div>

      <!-- Content -->
      <div class="empty-state-text">
        <h3 v-if="title" class="empty-state-title">{{ title }}</h3>
        <p v-if="description" class="empty-state-description">{{ description }}</p>
        
        <!-- Custom content slot -->
        <div v-if="$slots.default" class="empty-state-custom">
          <slot />
        </div>
      </div>

      <!-- Actions -->
      <div v-if="$slots.actions || primaryAction || secondaryAction" class="empty-state-actions">
        <slot name="actions">
          <BaseButton 
            v-if="primaryAction"
            :variant="primaryAction.variant || 'primary'"
            :size="primaryAction.size || 'md'"
            :loading="primaryAction.loading"
            @click="primaryAction.handler"
          >
            {{ primaryAction.text }}
          </BaseButton>
          <BaseButton 
            v-if="secondaryAction"
            :variant="secondaryAction.variant || 'outline'"
            :size="secondaryAction.size || 'md'"
            :loading="secondaryAction.loading"
            @click="secondaryAction.handler"
          >
            {{ secondaryAction.text }}
          </BaseButton>
        </slot>
      </div>
    </div>
  </div>
</template>

<script>
import BaseIcon from './BaseIcon.vue'
import BaseButton from './BaseButton.vue'

export default {
  name: 'BaseEmptyState',
  components: {
    BaseIcon,
    BaseButton
  },
  props: {
    title: {
      type: String,
      required: true
    },
    description: {
      type: String,
      default: null
    },
    icon: {
      type: String,
      default: 'package'
    },
    iconSize: {
      type: Number,
      default: 48
    },
    iconVariant: {
      type: String,
      default: 'secondary'
    },
    image: {
      type: String,
      default: null
    },
    imageAlt: {
      type: String,
      default: null
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    },
    variant: {
      type: String,
      default: 'default',
      validator: (value) => ['default', 'error', 'search', 'loading'].includes(value)
    },
    primaryAction: {
      type: Object,
      default: null
    },
    secondaryAction: {
      type: Object,
      default: null
    }
  },
  computed: {
    emptyStateClasses() {
      return [
        'empty-state',
        `empty-state-${this.size}`,
        `empty-state-${this.variant}`
      ]
    }
  }
}
</script>

<style scoped>
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--text-secondary);
  width: 100%;
}

.empty-state-content {
  max-width: 400px;
  width: 100%;
}

/* Size variants */
.empty-state-sm {
  padding: 2rem 1rem;
}

.empty-state-md {
  padding: 3rem 1rem;
}

.empty-state-lg {
  padding: 4rem 1rem;
}

/* Visual elements */
.empty-state-visual {
  margin-bottom: 1.5rem;
  display: flex;
  justify-content: center;
}

.empty-state-icon {
  opacity: 0.6;
  color: var(--text-tertiary);
}

.empty-state-image {
  max-width: 200px;
  max-height: 200px;
  opacity: 0.8;
}

/* Text content */
.empty-state-text {
  margin-bottom: 2rem;
}

.empty-state-title {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.75rem 0;
  font-family: var(--font-family-heading);
}

.empty-state-description {
  font-size: var(--text-base);
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

.empty-state-custom {
  margin-top: 1rem;
}

/* Actions */
.empty-state-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: center;
  flex-wrap: wrap;
}

/* Variant styles */
.empty-state-error .empty-state-icon {
  color: var(--color-error);
}

.empty-state-error .empty-state-title {
  color: var(--color-error);
}

.empty-state-search .empty-state-icon {
  color: var(--color-info);
}

.empty-state-loading .empty-state-icon {
  animation: pulse 2s ease-in-out infinite;
}

/* Size-specific adjustments */
.empty-state-sm .empty-state-visual {
  margin-bottom: 1rem;
}

.empty-state-sm .empty-state-text {
  margin-bottom: 1.5rem;
}

.empty-state-sm .empty-state-title {
  font-size: var(--text-lg);
}

.empty-state-sm .empty-state-description {
  font-size: var(--text-sm);
}

.empty-state-lg .empty-state-visual {
  margin-bottom: 2rem;
}

.empty-state-lg .empty-state-text {
  margin-bottom: 2.5rem;
}

.empty-state-lg .empty-state-title {
  font-size: var(--text-2xl);
}

.empty-state-lg .empty-state-description {
  font-size: var(--text-lg);
}

/* Animations */
@keyframes pulse {
  0%, 100% {
    opacity: 0.6;
  }
  50% {
    opacity: 1;
  }
}

/* Responsive design */
@media (max-width: 768px) {
  .empty-state-content {
    max-width: 300px;
  }
  
  .empty-state-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .empty-state-actions > * {
    width: 100%;
    max-width: 200px;
  }
  
  .empty-state-title {
    font-size: var(--text-lg) !important;
  }
  
  .empty-state-description {
    font-size: var(--text-sm) !important;
  }
}

@media (max-width: 480px) {
  .empty-state-sm {
    padding: 1.5rem 0.75rem;
  }
  
  .empty-state-md {
    padding: 2rem 0.75rem;
  }
  
  .empty-state-lg {
    padding: 2.5rem 0.75rem;
  }
  
  .empty-state-image {
    max-width: 150px;
    max-height: 150px;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .empty-state-image {
    opacity: 0.7;
  }
}
</style>