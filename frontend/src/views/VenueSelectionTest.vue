<template>
  <div class="venue-selection-test">
    <div class="container">
      <h1>Venue Selection Test</h1>
      
      <div class="test-controls">
        <el-card>
          <template #header>
            <h3>Test Controls</h3>
          </template>
          
          <div class="control-group">
            <label>Selected Venue ID:</label>
            <el-input-number 
              v-model="selectedVenueId" 
              :min="1" 
              :max="3"
              placeholder="Select venue ID"
            />
          </div>
          
          <div class="control-group">
            <label>Reservation Time:</label>
            <el-date-picker
              v-model="reservationTimeRange"
              type="datetimerange"
              range-separator="to"
              start-placeholder="Start time"
              end-placeholder="End time"
              @change="updateReservationTime"
            />
          </div>
        </el-card>
      </div>

      <div class="venue-selection-container">
        <VenueSelectionList
          :selected-venue-id="selectedVenueId"
          :reservation-time="reservationTime"
          :location-id="1"
          @venue-selected="handleVenueSelected"
          @selection-cleared="handleSelectionCleared"
        />
      </div>

      <div class="test-output">
        <el-card>
          <template #header>
            <h3>Test Output</h3>
          </template>
          
          <div class="output-section">
            <h4>Selected Venue:</h4>
            <pre>{{ JSON.stringify(selectedVenue, null, 2) }}</pre>
          </div>
          
          <div class="output-section">
            <h4>Reservation Time:</h4>
            <pre>{{ JSON.stringify(reservationTime, null, 2) }}</pre>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { VenueSelectionList } from '@/components/venues'

export default {
  name: 'VenueSelectionTest',
  components: {
    VenueSelectionList
  },
  setup() {
    // Reactive state
    const selectedVenueId = ref(null)
    const selectedVenue = ref(null)
    const reservationTimeRange = ref([])
    
    // Computed properties
    const reservationTime = computed(() => {
      if (!reservationTimeRange.value || reservationTimeRange.value.length !== 2) {
        return null
      }
      
      return {
        startTime: reservationTimeRange.value[0].toISOString(),
        endTime: reservationTimeRange.value[1].toISOString()
      }
    })

    // Methods
    const handleVenueSelected = (venue) => {
      selectedVenueId.value = venue.id
      selectedVenue.value = venue
      ElMessage.success(`Venue selected: ${venue.name}`)
    }

    const handleSelectionCleared = () => {
      selectedVenueId.value = null
      selectedVenue.value = null
      ElMessage.info('Venue selection cleared')
    }

    const updateReservationTime = (value) => {
      reservationTimeRange.value = value
    }

    return {
      // State
      selectedVenueId,
      selectedVenue,
      reservationTimeRange,
      
      // Computed
      reservationTime,
      
      // Methods
      handleVenueSelected,
      handleSelectionCleared,
      updateReservationTime
    }
  }
}
</script>

<style scoped>
.venue-selection-test {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.container h1 {
  text-align: center;
  color: var(--cardiff-red, #D82027);
  margin-bottom: 30px;
}

.test-controls {
  margin-bottom: 30px;
}

.control-group {
  margin-bottom: 20px;
}

.control-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: var(--cardiff-gray-700, #374151);
}

.venue-selection-container {
  margin-bottom: 30px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.test-output {
  margin-top: 30px;
}

.output-section {
  margin-bottom: 20px;
}

.output-section h4 {
  margin: 0 0 10px 0;
  color: var(--cardiff-gray-800, #1F2937);
}

.output-section pre {
  background: var(--cardiff-gray-50, #F9FAFB);
  padding: 15px;
  border-radius: 6px;
  border: 1px solid var(--cardiff-gray-200, #E5E7EB);
  font-size: 0.9em;
  overflow-x: auto;
}
</style>