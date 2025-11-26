<template>
  <div class="device-image-container" :class="containerClasses">
    <img 
      v-if="src && !imageError" 
      :src="src" 
      :alt="alt"
      class="device-image"
      @error="handleImageError"
      @load="handleImageLoad"
    />
    <div v-else class="device-placeholder" :class="placeholderClasses">
      <div class="placeholder-content">
        <div class="placeholder-icon">
          <svg 
            :width="iconSize" 
            :height="iconSize" 
            viewBox="0 0 24 24" 
            fill="none" 
            xmlns="http://www.w3.org/2000/svg"
          >
            <!-- Robot/Device Icon -->
            <rect x="4" y="4" width="16" height="12" rx="2" stroke="currentColor" stroke-width="1.5" fill="none"/>
            <circle cx="8" cy="8" r="1" fill="currentColor"/>
            <circle cx="16" cy="8" r="1" fill="currentColor"/>
            <path d="M8 12h8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M10 14h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M12 4V2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M8 16v2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M16 16v2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <circle cx="6" cy="10" r="1" stroke="currentColor" stroke-width="1.5" fill="none"/>
            <circle cx="18" cy="10" r="1" stroke="currentColor" stroke-width="1.5" fill="none"/>
          </svg>
        </div>
        <div v-if="showLabel" class="placeholder-label">
          {{ label || 'Equipment Image' }}
        </div>
      </div>
    </div>
    
    <!-- Loading state -->
    <div v-if="loading" class="image-loading">
      <div class="loading-spinner">
        <svg class="animate-spin" width="24" height="24" viewBox="0 0 24 24">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" opacity="0.25"/>
          <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
        </svg>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'DeviceImage',
  props: {
    src: {
      type: String,
      default: null
    },
    alt: {
      type: String,
      default: 'Device image'
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg', 'xl'].includes(value)
    },
    aspectRatio: {
      type: String,
      default: '4/3',
      validator: (value) => ['1/1', '4/3', '16/9', '3/2'].includes(value)
    },
    showLabel: {
      type: Boolean,
      default: true
    },
    label: {
      type: String,
      default: null
    },
    rounded: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      imageError: false,
      loading: false
    }
  },
  computed: {
    containerClasses() {
      return [
        'device-image-container',
        `size-${this.size}`,
        `aspect-${this.aspectRatio.replace('/', '-')}`,
        {
          'rounded': this.rounded,
          'loading': this.loading
        }
      ]
    },
    placeholderClasses() {
      return [
        'device-placeholder',
        `size-${this.size}`
      ]
    },
    iconSize() {
      const sizes = {
        sm: 32,
        md: 48,
        lg: 64,
        xl: 80
      }
      return sizes[this.size] || 48
    }
  },
  watch: {
    src() {
      this.imageError = false
    }
  },
  methods: {
    handleImageError() {
      this.imageError = true
      this.loading = false
    },
    handleImageLoad() {
      this.loading = false
    }
  }
}
</script>

<style scoped>
.device-image-container {
  position: relative;
  overflow: hidden;
  background: var(--cardiff-gray-50);
  border: 1px solid var(--cardiff-gray-200);
  transition: all 0.2s ease;
}

.device-image-container.rounded {
  border-radius: var(--radius-lg);
}

/* Aspect ratios */
.aspect-1-1 {
  aspect-ratio: 1/1;
}

.aspect-4-3 {
  aspect-ratio: 4/3;
}

.aspect-16-9 {
  aspect-ratio: 16/9;
}

.aspect-3-2 {
  aspect-ratio: 3/2;
}

/* Sizes */
.size-sm {
  min-height: 120px;
}

.size-md {
  min-height: 200px;
}

.size-lg {
  min-height: 250px;
}

.size-xl {
  min-height: 300px;
}

.device-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.device-image-container:hover .device-image {
  transform: scale(1.02);
}

.device-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--cardiff-gray-50) 0%, var(--cardiff-gray-100) 100%);
  color: var(--cardiff-gray-400);
  position: relative;
}

.device-placeholder::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 20% 20%, rgba(216, 32, 39, 0.05) 0%, transparent 50%),
    radial-gradient(circle at 80% 80%, rgba(216, 32, 39, 0.03) 0%, transparent 50%);
  pointer-events: none;
}

.placeholder-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
  text-align: center;
  z-index: 1;
  position: relative;
}

.placeholder-icon {
  color: var(--cardiff-gray-400);
  transition: all 0.2s ease;
}

.device-image-container:hover .placeholder-icon {
  color: var(--cardiff-red);
  transform: scale(1.1);
}

.placeholder-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--cardiff-gray-500);
  margin: 0;
  transition: color 0.2s ease;
}

.device-image-container:hover .placeholder-label {
  color: var(--cardiff-red);
}

/* Size-specific placeholder styling */
.placeholder-content.size-sm .placeholder-label {
  font-size: var(--text-xs);
}

.placeholder-content.size-lg .placeholder-label {
  font-size: var(--text-base);
}

.placeholder-content.size-xl .placeholder-label {
  font-size: var(--text-lg);
}

/* Loading state */
.image-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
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

/* Hover effects */
.device-image-container:hover {
  border-color: var(--cardiff-red-200);
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.1);
}

/* Focus styles for accessibility */
.device-image-container:focus-within {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .size-md {
    min-height: 160px;
  }
  
  .size-lg {
    min-height: 200px;
  }
  
  .size-xl {
    min-height: 240px;
  }
}
</style>