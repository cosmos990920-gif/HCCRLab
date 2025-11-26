<template>
  <BaseCard :padding="padding" :shadow="shadow" class="skeleton-card">
    <!-- Header skeleton -->
    <template v-if="showHeader" #header>
      <div class="skeleton-header">
        <BaseSkeleton width="60%" height="24px" />
        <BaseSkeleton v-if="showActions" width="80px" height="32px" variant="rounded" />
      </div>
    </template>

    <!-- Body skeleton -->
    <div class="skeleton-body">
      <!-- Image skeleton -->
      <BaseSkeleton 
        v-if="showImage" 
        :width="imageWidth" 
        :height="imageHeight" 
        variant="rounded" 
        class="skeleton-image"
      />
      
      <!-- Text lines skeleton -->
      <div class="skeleton-text">
        <BaseSkeleton 
          v-for="(line, index) in textLines" 
          :key="index"
          :width="line.width" 
          :height="line.height || '16px'"
          class="skeleton-text-line"
        />
      </div>
    </div>

    <!-- Footer skeleton -->
    <template v-if="showFooter" #footer>
      <div class="skeleton-footer">
        <BaseSkeleton 
          v-for="n in footerButtons" 
          :key="n"
          width="80px" 
          height="36px" 
          variant="rounded"
          class="skeleton-button"
        />
      </div>
    </template>
  </BaseCard>
</template>

<script>
import BaseCard from './BaseCard.vue'
import BaseSkeleton from './BaseSkeleton.vue'

export default {
  name: 'SkeletonCard',
  components: {
    BaseCard,
    BaseSkeleton
  },
  props: {
    showHeader: {
      type: Boolean,
      default: true
    },
    showActions: {
      type: Boolean,
      default: false
    },
    showImage: {
      type: Boolean,
      default: false
    },
    imageWidth: {
      type: [String, Number],
      default: '100%'
    },
    imageHeight: {
      type: [String, Number],
      default: '200px'
    },
    textLines: {
      type: Array,
      default: () => [
        { width: '100%' },
        { width: '80%' },
        { width: '60%' }
      ]
    },
    showFooter: {
      type: Boolean,
      default: false
    },
    footerButtons: {
      type: Number,
      default: 2
    },
    padding: {
      type: String,
      default: 'md'
    },
    shadow: {
      type: String,
      default: 'sm'
    }
  }
}
</script>

<style scoped>
.skeleton-card {
  pointer-events: none;
}

.skeleton-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.skeleton-body {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.skeleton-image {
  flex-shrink: 0;
}

.skeleton-text {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  flex: 1;
}

.skeleton-text-line {
  flex-shrink: 0;
}

.skeleton-footer {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.skeleton-button {
  flex-shrink: 0;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .skeleton-footer {
    flex-direction: column;
    align-items: stretch;
  }
  
  .skeleton-button {
    width: 100% !important;
  }
}
</style>