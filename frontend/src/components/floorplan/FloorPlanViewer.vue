<template>
  <div class="floor-plan-viewer">
    <!-- Floor Plan Header -->
    <div class="floor-plan-header">
      <h3>{{ location?.name || 'Lab Floor Plan' }}</h3>
      <div class="header-actions">
        <el-button type="text" @click="toggleFullscreen">
          <el-icon><FullScreen /></el-icon>
          {{ isFullscreen ? 'Exit Fullscreen' : 'Fullscreen' }}
        </el-button>
        <el-button type="text" @click="resetZoom">
          <el-icon><Refresh /></el-icon>
          Reset Zoom
        </el-button>
      </div>
    </div>

    <!-- Floor Plan Content -->
    <div 
      class="floor-plan-content"
      :class="{ 'fullscreen': isFullscreen }"
      ref="floorPlanContainer"
    >
      <div class="floor-plan-wrapper" ref="floorPlanWrapper">
        <!-- Floor Plan Image -->
        <div 
          class="floor-plan-image-container"
          :style="{ transform: `scale(${zoomLevel})` }"
          @wheel="handleWheel"
        >
          <img
            v-if="floorPlanImage"
            :src="floorPlanImage"
            :alt="`Floor plan for ${location?.name}`"
            class="floor-plan-image"
            @load="onImageLoad"
            @error="onImageError"
          />
          
          <!-- Venue Markers -->
          <div
            v-for="venue in venues"
            :key="venue.id"
            class="venue-marker"
            :class="{ 
              'selected': selectedVenue?.id === venue.id,
              'available': venue.is_available,
              'occupied': !venue.is_available
            }"
            :style="getVenueMarkerPosition(venue)"
            @click="handleVenueClick(venue)"
          >
            <div class="marker-content">
              <span class="venue-number">{{ venue.number }}</span>
              <div class="venue-tooltip">
                <div class="tooltip-content">
                  <h4>{{ venue.name }}</h4>
                  <p v-if="venue.description">{{ venue.description }}</p>
                  <div class="venue-status">
                    <span :class="venue.is_available ? 'available' : 'occupied'">
                      {{ venue.is_available ? 'Available' : 'Occupied' }}
                    </span>
                    <span class="capacity">{{ venue.current_usage }}/{{ venue.capacity }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- No Image State -->
        <div v-if="!floorPlanImage && !loading" class="no-floor-plan">
          <el-empty description="No floor plan available">
            <el-icon size="60"><Picture /></el-icon>
            <p>Floor plan not available for this location</p>
          </el-empty>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="loading-state">
          <el-icon class="is-loading" size="40"><Loading /></el-icon>
          <p>Loading floor plan...</p>
        </div>
      </div>
    </div>

    <!-- Floor Plan Controls -->
    <div class="floor-plan-controls">
      <div class="zoom-controls">
        <el-button-group>
          <el-button @click="zoomOut" :disabled="zoomLevel <= 0.5">
            <el-icon><ZoomOut /></el-icon>
          </el-button>
          <el-button @click="resetZoom">
            {{ Math.round(zoomLevel * 100) }}%
          </el-button>
          <el-button @click="zoomIn" :disabled="zoomLevel >= 3">
            <el-icon><ZoomIn /></el-icon>
          </el-button>
        </el-button-group>
      </div>

      <div class="venue-legend">
        <div class="legend-item">
          <div class="legend-marker available"></div>
          <span>Available</span>
        </div>
        <div class="legend-item">
          <div class="legend-marker occupied"></div>
          <span>Occupied</span>
        </div>
        <div class="legend-item">
          <div class="legend-marker selected"></div>
          <span>Selected</span>
        </div>
      </div>
    </div>

    <!-- Floor Plan Description -->
    <div v-if="floorPlanDescription" class="floor-plan-description">
      <el-card>
        <p>{{ floorPlanDescription }}</p>
      </el-card>
    </div>

    <!-- Venue List -->
    <div v-if="venues && venues.length > 0" class="venue-list">
      <el-card>
        <template #header>
          <h4>Available Venues</h4>
        </template>
        
        <div class="venues-grid">
          <div
            v-for="venue in venues"
            :key="venue.id"
            class="venue-item"
            :class="{ 
              'selected': selectedVenue?.id === venue.id,
              'available': venue.is_available 
            }"
            @click="handleVenueClick(venue)"
          >
            <div class="venue-info">
              <h5>{{ venue.name }}</h5>
              <p v-if="venue.description">{{ venue.description }}</p>
              
              <div class="venue-stats">
                <span class="capacity">Capacity: {{ venue.capacity }}</span>
                <span class="usage">Usage: {{ Math.round(venue.usage_percentage) }}%</span>
                <span 
                  class="status"
                  :class="venue.is_available ? 'available' : 'occupied'"
                >
                  {{ venue.is_available ? 'Available' : 'Occupied' }}
                </span>
              </div>
            </div>
            
            <div v-if="selectedVenue?.id === venue.id" class="selected-indicator">
              <el-icon><Check /></el-icon>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { 
  FullScreen, Refresh, Picture, Loading, ZoomOut, ZoomIn, Check 
} from '@element-plus/icons-vue'

export default {
  name: 'FloorPlanViewer',
  components: {
    FullScreen,
    Refresh,
    Picture,
    Loading,
    ZoomOut,
    ZoomIn,
    Check
  },
  props: {
    location: {
      type: Object,
      default: null
    },
    floorPlanImage: {
      type: String,
      default: null
    },
    floorPlanDescription: {
      type: String,
      default: null
    },
    venues: {
      type: Array,
      default: () => []
    },
    selectedVenue: {
      type: Object,
      default: null
    },
    loading: {
      type: Boolean,
      default: false
    }
  },
  emits: ['venue-selected', 'venue-clicked'],
  setup(props, { emit }) {
    // Reactive state
    const floorPlanContainer = ref(null)
    const floorPlanWrapper = ref(null)
    const isFullscreen = ref(false)
    const zoomLevel = ref(1)
    const imageLoaded = ref(false)

    // Computed properties
    const venueMarkerPositions = computed(() => {
      // Default positions for venues (can be customized)
      const defaultPositions = {
        1: { top: '30%', left: '20%' },
        2: { top: '30%', left: '50%' },
        3: { top: '30%', left: '80%' },
        4: { top: '60%', left: '20%' },
        5: { top: '60%', left: '50%' },
        6: { top: '60%', left: '80%' }
      }
      
      return defaultPositions
    })

    // Methods
    const getVenueMarkerPosition = (venue) => {
      const position = venueMarkerPositions.value[venue.number] || { top: '50%', left: '50%' }
      return {
        position: 'absolute',
        top: position.top,
        left: position.left,
        transform: 'translate(-50%, -50%)'
      }
    }

    const handleVenueClick = (venue) => {
      emit('venue-selected', venue)
      emit('venue-clicked', venue)
    }

    const toggleFullscreen = () => {
      if (!isFullscreen.value) {
        if (floorPlanContainer.value.requestFullscreen) {
          floorPlanContainer.value.requestFullscreen()
        }
      } else {
        if (document.exitFullscreen) {
          document.exitFullscreen()
        }
      }
    }

    const handleFullscreenChange = () => {
      isFullscreen.value = !!document.fullscreenElement
    }

    const zoomIn = () => {
      if (zoomLevel.value < 3) {
        zoomLevel.value = Math.min(3, zoomLevel.value + 0.25)
      }
    }

    const zoomOut = () => {
      if (zoomLevel.value > 0.5) {
        zoomLevel.value = Math.max(0.5, zoomLevel.value - 0.25)
      }
    }

    const resetZoom = () => {
      zoomLevel.value = 1
    }

    const handleWheel = (event) => {
      event.preventDefault()
      
      if (event.deltaY < 0) {
        zoomIn()
      } else {
        zoomOut()
      }
    }

    const onImageLoad = () => {
      imageLoaded.value = true
    }

    const onImageError = () => {
      imageLoaded.value = false
      console.error('Failed to load floor plan image')
    }

    // Lifecycle
    onMounted(() => {
      document.addEventListener('fullscreenchange', handleFullscreenChange)
    })

    onUnmounted(() => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange)
    })

    return {
      // State
      floorPlanContainer,
      floorPlanWrapper,
      isFullscreen,
      zoomLevel,
      imageLoaded,
      
      // Methods
      getVenueMarkerPosition,
      handleVenueClick,
      toggleFullscreen,
      zoomIn,
      zoomOut,
      resetZoom,
      handleWheel,
      onImageLoad,
      onImageError
    }
  }
}
</script>

<style scoped>
.floor-plan-viewer {
  width: 100%;
}

.floor-plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 15px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.floor-plan-header h3 {
  margin: 0;
  color: #D82027;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.floor-plan-content {
  position: relative;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  min-height: 400px;
}

.floor-plan-content.fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 9999;
  border-radius: 0;
}

.floor-plan-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: auto;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.floor-plan-image-container {
  position: relative;
  transition: transform 0.3s ease;
  transform-origin: center center;
}

.floor-plan-image {
  max-width: 100%;
  height: auto;
  display: block;
  border-radius: 4px;
}

.venue-marker {
  position: absolute;
  width: 40px;
  height: 40px;
  cursor: pointer;
  z-index: 10;
}

.marker-content {
  position: relative;
  width: 100%;
  height: 100%;
}

.venue-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  font-weight: bold;
  font-size: 1.1em;
  color: white;
  background: #6b7280;
  border: 3px solid white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  transition: all 0.3s ease;
}

.venue-marker.available .venue-number {
  background: #10B981;
}

.venue-marker.occupied .venue-number {
  background: #EF4444;
}

.venue-marker.selected .venue-number {
  background: #D82027;
  transform: scale(1.2);
  box-shadow: 0 4px 12px rgba(216, 32, 39, 0.4);
}

.venue-marker:hover .venue-number {
  transform: scale(1.1);
}

.venue-tooltip {
  position: absolute;
  bottom: 50px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.9);
  color: white;
  padding: 12px;
  border-radius: 6px;
  min-width: 200px;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  z-index: 20;
}

.venue-marker:hover .venue-tooltip {
  opacity: 1;
  visibility: visible;
}

.tooltip-content h4 {
  margin: 0 0 6px 0;
  font-size: 1em;
}

.tooltip-content p {
  margin: 0 0 8px 0;
  font-size: 0.9em;
  opacity: 0.9;
}

.venue-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85em;
}

.venue-status .available {
  color: #10B981;
}

.venue-status .occupied {
  color: #EF4444;
}

.no-floor-plan,
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  color: #6b7280;
}

.no-floor-plan p,
.loading-state p {
  margin: 15px 0 0 0;
  font-size: 1.1em;
}

.floor-plan-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding: 15px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.venue-legend {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9em;
  color: #6b7280;
}

.legend-marker {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 2px solid white;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.legend-marker.available {
  background: #10B981;
}

.legend-marker.occupied {
  background: #EF4444;
}

.legend-marker.selected {
  background: #D82027;
}

.floor-plan-description {
  margin-top: 20px;
}

.floor-plan-description p {
  margin: 0;
  color: #6b7280;
  font-style: italic;
  text-align: center;
}

.venue-list {
  margin-top: 30px;
}

.venue-list h4 {
  margin: 0;
  color: #D82027;
}

.venues-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
  margin-top: 15px;
}

.venue-item {
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  padding: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.venue-item:hover {
  border-color: #D82027;
  box-shadow: 0 2px 8px rgba(216, 32, 39, 0.1);
}

.venue-item.selected {
  border-color: #10B981;
  background: #f0fdf4;
}

.venue-item:not(.available) {
  opacity: 0.6;
  cursor: not-allowed;
}

.venue-info h5 {
  margin: 0 0 8px 0;
  color: #374151;
}

.venue-info p {
  margin: 0 0 12px 0;
  color: #6b7280;
  font-size: 0.9em;
}

.venue-stats {
  display: flex;
  gap: 15px;
  font-size: 0.85em;
}

.venue-stats .capacity,
.venue-stats .usage {
  color: #6b7280;
}

.venue-stats .status.available {
  color: #10B981;
  font-weight: 500;
}

.venue-stats .status.occupied {
  color: #EF4444;
  font-weight: 500;
}

.selected-indicator {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 24px;
  height: 24px;
  background: #10B981;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

/* Responsive Design */
@media (max-width: 768px) {
  .floor-plan-header {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .floor-plan-controls {
    flex-direction: column;
    gap: 15px;
  }
  
  .venue-legend {
    justify-content: center;
  }
  
  .venues-grid {
    grid-template-columns: 1fr;
  }
  
  .venue-marker {
    width: 35px;
    height: 35px;
  }
  
  .venue-number {
    width: 35px;
    height: 35px;
    font-size: 1em;
  }
}

/* Fullscreen styles */
.floor-plan-content.fullscreen {
  background: #000;
}

.floor-plan-content.fullscreen .floor-plan-wrapper {
  min-height: 100vh;
}

/* Loading animation */
.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* Cardiff University Theme */
.el-button--primary {
  --el-button-bg-color: #D82027;
  --el-button-border-color: #D82027;
}

.el-button--primary:hover {
  --el-button-bg-color: #C53030;
  --el-button-border-color: #C53030;
}
</style>