<template>
  <BaseModal
    :visible="visible"
    :title="modalTitle"
    size="large"
    @close="handleClose"
    class="venue-image-modal"
  >
    <div class="venue-modal-content">
      <!-- Venue Image -->
      <div class="venue-image-container">
        <div v-if="venue?.image" class="venue-image-wrapper">
          <img 
            :src="venue.image" 
            :alt="`${venue.name} image`"
            class="venue-image"
            @load="handleImageLoad"
            @error="handleImageError"
          />
        </div>
        
        <!-- Fallback when no image -->
        <div v-else class="venue-no-image">
          <BaseIcon name="image" :size="64" class="no-image-icon" />
          <h3>No Image Available</h3>
          <p>{{ venue?.name }} doesn't have an image uploaded yet.</p>
        </div>
      </div>
      
      <!-- Venue Information -->
      <div class="venue-info-panel">
        <div class="venue-header">
          <h2 class="venue-name">{{ venue?.name }}</h2>
          <div class="venue-meta">
            <div class="meta-item">
              <BaseIcon name="location" :size="16" />
              <span>{{ venue?.location_name }}</span>
            </div>
            <div class="meta-item" v-if="venue?.capacity">
              <BaseIcon name="users" :size="16" />
              <span>Capacity: {{ venue.capacity }}</span>
            </div>
          </div>
        </div>
        
        <div v-if="venue?.description" class="venue-description">
          <h3>Description</h3>
          <p>{{ venue.description }}</p>
        </div>
        
        <!-- Additional venue details -->
        <div class="venue-details">
          <div class="detail-section">
            <h3>Venue Details</h3>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">Venue Number:</span>
                <span class="detail-value">{{ venue?.number || 'N/A' }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Status:</span>
                <span class="detail-value" :class="statusClass">
                  {{ venue?.is_active ? 'Active' : 'Inactive' }}
                </span>
              </div>
              <div class="detail-item" v-if="venue?.created_at">
                <span class="detail-label">Created:</span>
                <span class="detail-value">{{ formatDate(venue.created_at) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <template #footer>
      <div class="modal-actions">
        <BaseButton variant="ghost" @click="handleClose">
          Close
        </BaseButton>
        <BaseButton 
          v-if="venue?.image" 
          variant="primary" 
          @click="openImageInNewTab"
        >
          <BaseIcon name="external-link" :size="16" />
          View Full Size
        </BaseButton>
      </div>
    </template>
  </BaseModal>
</template>

<script>
import { computed } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseIcon from '@/components/ui/BaseIcon.vue'

export default {
  name: 'VenueImageModal',
  components: {
    BaseModal,
    BaseButton,
    BaseIcon
  },
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    venue: {
      type: Object,
      default: null
    }
  },
  emits: ['close'],
  setup(props, { emit }) {
    const modalTitle = computed(() => {
      return props.venue ? `${props.venue.name} - Venue Information` : 'Venue Information'
    })
    
    const statusClass = computed(() => {
      return props.venue?.is_active ? 'status-active' : 'status-inactive'
    })
    
    const handleClose = () => {
      emit('close')
    }
    
    const handleImageLoad = () => {
      console.log('Venue image loaded successfully')
    }
    
    const handleImageError = () => {
      console.error('Failed to load venue image')
    }
    
    const openImageInNewTab = () => {
      if (props.venue?.image) {
        window.open(props.venue.image, '_blank')
      }
    }
    
    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      
      try {
        return new Date(dateString).toLocaleDateString('en-GB', {
          year: 'numeric',
          month: 'long',
          day: 'numeric'
        })
      } catch (error) {
        return 'Invalid Date'
      }
    }
    
    return {
      modalTitle,
      statusClass,
      handleClose,
      handleImageLoad,
      handleImageError,
      openImageInNewTab,
      formatDate
    }
  }
}
</script>

<style scoped>
.venue-image-modal {
  --modal-max-width: 900px;
}

.venue-modal-content {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: var(--space-6);
  min-height: 500px;
}

/* Image Container */
.venue-image-container {
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.venue-image-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.venue-image {
  max-width: 100%;
  max-height: 500px;
  width: auto;
  height: auto;
  object-fit: contain;
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
}

.venue-no-image {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-8);
  text-align: center;
  color: var(--text-secondary);
}

.no-image-icon {
  color: var(--cardiff-gray-400);
  margin-bottom: var(--space-4);
}

.venue-no-image h3 {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
}

.venue-no-image p {
  font-size: var(--text-base);
  margin: 0;
  line-height: 1.5;
}

/* Info Panel */
.venue-info-panel {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  padding: var(--space-4);
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  border: 1px solid var(--cardiff-gray-200);
}

.venue-header {
  border-bottom: 1px solid var(--cardiff-gray-200);
  padding-bottom: var(--space-4);
}

.venue-name {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3) 0;
  font-family: var(--font-family-heading);
}

.venue-meta {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.meta-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.venue-description h3 {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
}

.venue-description p {
  font-size: var(--text-base);
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

/* Details Section */
.venue-details {
  flex: 1;
}

.detail-section h3 {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-4) 0;
}

.detail-grid {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--cardiff-gray-100);
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-secondary);
}

.detail-value {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
}

.status-active {
  color: var(--color-success);
}

.status-inactive {
  color: var(--color-error);
}

/* Modal Actions */
.modal-actions {
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
}

/* Responsive Design */
@media (max-width: 768px) {
  .venue-modal-content {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
  
  .venue-image-container {
    min-height: 250px;
  }
  
  .venue-info-panel {
    padding: var(--space-3);
  }
  
  .venue-name {
    font-size: var(--text-xl);
  }
  
  .modal-actions {
    flex-direction: column-reverse;
  }
}

@media (max-width: 480px) {
  .venue-image-container {
    min-height: 200px;
  }
  
  .detail-item {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
  }
  
  .venue-meta {
    gap: var(--space-1);
  }
  
  .meta-item {
    font-size: var(--text-xs);
  }
}

/* Loading and Error States */
.venue-image[src=""] {
  display: none;
}

/* Accessibility */
.venue-image:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

/* Animation */
.venue-image {
  transition: transform 0.2s ease;
}

.venue-image:hover {
  transform: scale(1.02);
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .venue-info-panel {
    border-width: 2px;
  }
  
  .detail-item {
    border-bottom-width: 2px;
  }
}
</style>