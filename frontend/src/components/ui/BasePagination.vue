<template>
  <div class="pagination" v-if="totalPages > 1">
    <div class="pagination-info">
      <span class="pagination-text">
        Showing {{ startItem }}-{{ endItem }} of {{ totalItems }} items
      </span>
    </div>
    
    <div class="pagination-controls">
      <BaseButton
        variant="ghost"
        size="sm"
        :disabled="currentPage === 1"
        @click="goToPage(1)"
        class="pagination-button"
      >
        <BaseIcon name="chevrons-left" :size="16" />
        <span class="sr-only">First page</span>
      </BaseButton>
      
      <BaseButton
        variant="ghost"
        size="sm"
        :disabled="currentPage === 1"
        @click="goToPage(currentPage - 1)"
        class="pagination-button"
      >
        <BaseIcon name="chevron-left" :size="16" />
        <span class="sr-only">Previous page</span>
      </BaseButton>
      
      <div class="pagination-pages">
        <BaseButton
          v-for="page in visiblePages"
          :key="page"
          :variant="page === currentPage ? 'primary' : 'ghost'"
          size="sm"
          @click="goToPage(page)"
          class="pagination-page"
          :class="{ 'current': page === currentPage }"
        >
          {{ page }}
          <span v-if="page === currentPage" class="sr-only">(current page)</span>
        </BaseButton>
      </div>
      
      <BaseButton
        variant="ghost"
        size="sm"
        :disabled="currentPage === totalPages"
        @click="goToPage(currentPage + 1)"
        class="pagination-button"
      >
        <BaseIcon name="chevron-right" :size="16" />
        <span class="sr-only">Next page</span>
      </BaseButton>
      
      <BaseButton
        variant="ghost"
        size="sm"
        :disabled="currentPage === totalPages"
        @click="goToPage(totalPages)"
        class="pagination-button"
      >
        <BaseIcon name="chevrons-right" :size="16" />
        <span class="sr-only">Last page</span>
      </BaseButton>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import BaseButton from './BaseButton.vue'
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BasePagination',
  components: {
    BaseButton,
    BaseIcon
  },
  props: {
    currentPage: {
      type: Number,
      required: true,
      validator: (value) => value >= 1
    },
    totalPages: {
      type: Number,
      required: true,
      validator: (value) => value >= 1
    },
    totalItems: {
      type: Number,
      required: true,
      validator: (value) => value >= 0
    },
    itemsPerPage: {
      type: Number,
      default: 20,
      validator: (value) => value >= 1
    },
    maxVisiblePages: {
      type: Number,
      default: 5,
      validator: (value) => value >= 3 && value % 2 === 1 // Must be odd number >= 3
    }
  },
  emits: ['page-change'],
  setup(props, { emit }) {
    const startItem = computed(() => {
      return Math.min((props.currentPage - 1) * props.itemsPerPage + 1, props.totalItems)
    })
    
    const endItem = computed(() => {
      return Math.min(props.currentPage * props.itemsPerPage, props.totalItems)
    })
    
    const visiblePages = computed(() => {
      const pages = []
      const half = Math.floor(props.maxVisiblePages / 2)
      
      let start = Math.max(1, props.currentPage - half)
      let end = Math.min(props.totalPages, props.currentPage + half)
      
      // Adjust if we're near the beginning or end
      if (end - start + 1 < props.maxVisiblePages) {
        if (start === 1) {
          end = Math.min(props.totalPages, start + props.maxVisiblePages - 1)
        } else if (end === props.totalPages) {
          start = Math.max(1, end - props.maxVisiblePages + 1)
        }
      }
      
      for (let i = start; i <= end; i++) {
        pages.push(i)
      }
      
      return pages
    })
    
    const goToPage = (page) => {
      if (page >= 1 && page <= props.totalPages && page !== props.currentPage) {
        emit('page-change', page)
      }
    }
    
    return {
      startItem,
      endItem,
      visiblePages,
      goToPage
    }
  }
}
</script>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-4) 0;
}

.pagination-info {
  flex-shrink: 0;
}

.pagination-text {
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: var(--space-1);
}

.pagination-button {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 32px;
  height: 32px;
  padding: var(--space-1);
}

.pagination-pages {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  margin: 0 var(--space-2);
}

.pagination-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 32px;
  height: 32px;
  padding: var(--space-1) var(--space-2);
  font-weight: 500;
}

.pagination-page.current {
  font-weight: 600;
}

/* Responsive Design */
@media (max-width: 768px) {
  .pagination {
    flex-direction: column;
    gap: var(--space-3);
  }
  
  .pagination-info {
    order: 2;
  }
  
  .pagination-controls {
    order: 1;
  }
  
  .pagination-pages {
    margin: 0 var(--space-1);
  }
  
  .pagination-button,
  .pagination-page {
    min-width: 28px;
    height: 28px;
    font-size: var(--text-sm);
  }
}

@media (max-width: 480px) {
  .pagination-pages {
    display: none;
  }
  
  .pagination-controls {
    gap: var(--space-2);
  }
  
  .pagination-text {
    font-size: var(--text-xs);
  }
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .pagination-page.current {
    border: 2px solid var(--text-primary);
  }
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  .pagination-button,
  .pagination-page {
    transition: none;
  }
}
</style>