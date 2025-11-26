<template>
  <div :class="skeletonClasses" :style="skeletonStyles">
    <div class="skeleton-shimmer"></div>
  </div>
</template>

<script>
export default {
  name: 'BaseSkeleton',
  props: {
    width: {
      type: [String, Number],
      default: '100%'
    },
    height: {
      type: [String, Number],
      default: '1rem'
    },
    variant: {
      type: String,
      default: 'rectangular',
      validator: (value) => ['rectangular', 'circular', 'rounded'].includes(value)
    },
    animated: {
      type: Boolean,
      default: true
    }
  },
  computed: {
    skeletonClasses() {
      return [
        'skeleton',
        `skeleton-${this.variant}`,
        {
          'skeleton-animated': this.animated
        }
      ]
    },
    skeletonStyles() {
      return {
        width: typeof this.width === 'number' ? `${this.width}px` : this.width,
        height: typeof this.height === 'number' ? `${this.height}px` : this.height
      }
    }
  }
}
</script>

<style scoped>
.skeleton {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  position: relative;
  overflow: hidden;
}

.skeleton-rectangular {
  border-radius: 4px;
}

.skeleton-rounded {
  border-radius: 8px;
}

.skeleton-circular {
  border-radius: 50%;
}

.skeleton-animated {
  animation: skeleton-loading 1.5s ease-in-out infinite;
}

.skeleton-shimmer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.4),
    transparent
  );
  animation: skeleton-shimmer 1.5s ease-in-out infinite;
}

@keyframes skeleton-loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@keyframes skeleton-shimmer {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .skeleton {
    background: linear-gradient(90deg, #2a2a2a 25%, #3a3a3a 50%, #2a2a2a 75%);
  }
  
  .skeleton-shimmer {
    background: linear-gradient(
      90deg,
      transparent,
      rgba(255, 255, 255, 0.1),
      transparent
    );
  }
}
</style>