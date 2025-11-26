<template>
  <div class="time-validation-test">
    <h2>24-Hour Time Validation Test</h2>
    
    <div class="test-section">
      <h3>Time Window Information</h3>
      <div v-if="timeWindowInfo" class="time-window-display">
        <div class="info-item">
          <strong>Current Time:</strong> {{ timeWindowInfo.current }}
        </div>
        <div class="info-item">
          <strong>Earliest Booking:</strong> {{ timeWindowInfo.earliest }}
        </div>
        <div class="info-item">
          <strong>Latest Booking:</strong> {{ timeWindowInfo.latest }}
        </div>
        <div class="info-item">
          <strong>Window:</strong> {{ timeWindowInfo.windowHours }} hours
        </div>
      </div>
      <div v-else class="loading">Loading time window...</div>
    </div>

    <div class="test-section">
      <h3>Time Validation Input Test</h3>
      <TimeValidationInput
        v-model="testTimeRange"
        :show-time-window-info="true"
        :show-suggestions="true"
        @validation-change="handleValidationChange"
      />
    </div>

    <div class="test-section">
      <h3>Validation Results</h3>
      <div v-if="validationResult" class="validation-results">
        <div class="result-item">
          <strong>Valid:</strong> 
          <span :class="validationResult.valid ? 'success' : 'error'">
            {{ validationResult.valid ? 'Yes' : 'No' }}
          </span>
        </div>
        <div class="result-item">
          <strong>Within 24h:</strong> 
          <span :class="validationResult.within24h ? 'success' : 'error'">
            {{ validationResult.within24h ? 'Yes' : 'No' }}
          </span>
        </div>
        <div v-if="validationResult.errors.length > 0" class="result-item">
          <strong>Errors:</strong>
          <ul class="error-list">
            <li v-for="error in validationResult.errors" :key="error" class="error">
              {{ error }}
            </li>
          </ul>
        </div>
        <div v-if="validationResult.warnings.length > 0" class="result-item">
          <strong>Warnings:</strong>
          <ul class="warning-list">
            <li v-for="warning in validationResult.warnings" :key="warning" class="warning">
              {{ warning }}
            </li>
          </ul>
        </div>
      </div>
      <div v-else class="no-validation">No validation results yet</div>
    </div>

    <div class="test-section">
      <h3>Manual Test Cases</h3>
      <div class="test-buttons">
        <el-button @click="testWithin24Hours" type="primary">
          Test Within 24h (12h from now)
        </el-button>
        <el-button @click="testBeyond24Hours" type="warning">
          Test Beyond 24h (30h from now)
        </el-button>
        <el-button @click="testPastTime" type="danger">
          Test Past Time
        </el-button>
        <el-button @click="clearTest" type="info">
          Clear
        </el-button>
      </div>
    </div>

    <div class="test-section">
      <h3>Server Validation Test</h3>
      <div class="server-test">
        <el-button @click="testServerValidation" :loading="serverTesting">
          Test Server Validation
        </el-button>
        <div v-if="serverTestResult" class="server-result">
          <pre>{{ JSON.stringify(serverTestResult, null, 2) }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useTimeValidation } from '@/composables/useTimeValidation'
import TimeValidationInput from '@/components/common/TimeValidationInput.vue'
import enhancedReservationAPI from '@/api/enhancedReservations'

export default {
  name: 'TimeValidationTest',
  components: {
    TimeValidationInput
  },
  setup() {
    const {
      timeWindowInfo,
      initialize
    } = useTimeValidation()

    const testTimeRange = ref([null, null])
    const validationResult = ref(null)
    const serverTesting = ref(false)
    const serverTestResult = ref(null)

    const handleValidationChange = (result) => {
      validationResult.value = result
    }

    const testWithin24Hours = () => {
      const now = new Date()
      const start = new Date(now.getTime() + 12 * 60 * 60 * 1000) // 12 hours from now
      const end = new Date(start.getTime() + 2 * 60 * 60 * 1000) // 2 hours duration
      
      testTimeRange.value = [
        start.toISOString().slice(0, 19),
        end.toISOString().slice(0, 19)
      ]
    }

    const testBeyond24Hours = () => {
      const now = new Date()
      const start = new Date(now.getTime() + 30 * 60 * 60 * 1000) // 30 hours from now
      const end = new Date(start.getTime() + 2 * 60 * 60 * 1000) // 2 hours duration
      
      testTimeRange.value = [
        start.toISOString().slice(0, 19),
        end.toISOString().slice(0, 19)
      ]
    }

    const testPastTime = () => {
      const now = new Date()
      const start = new Date(now.getTime() - 2 * 60 * 60 * 1000) // 2 hours ago
      const end = new Date(now.getTime() - 1 * 60 * 60 * 1000) // 1 hour ago
      
      testTimeRange.value = [
        start.toISOString().slice(0, 19),
        end.toISOString().slice(0, 19)
      ]
    }

    const clearTest = () => {
      testTimeRange.value = [null, null]
      validationResult.value = null
      serverTestResult.value = null
    }

    const testServerValidation = async () => {
      if (!testTimeRange.value[0] || !testTimeRange.value[1]) {
        alert('Please select a time range first')
        return
      }

      serverTesting.value = true
      try {
        const response = await enhancedReservationAPI.validateTime({
          start_time: testTimeRange.value[0],
          end_time: testTimeRange.value[1]
        })
        serverTestResult.value = response.data
      } catch (error) {
        serverTestResult.value = {
          error: true,
          message: error.message,
          details: error.response?.data || 'Unknown error'
        }
      } finally {
        serverTesting.value = false
      }
    }

    onMounted(() => {
      initialize()
    })

    return {
      testTimeRange,
      validationResult,
      timeWindowInfo,
      serverTesting,
      serverTestResult,
      handleValidationChange,
      testWithin24Hours,
      testBeyond24Hours,
      testPastTime,
      clearTest,
      testServerValidation
    }
  }
}
</script>

<style scoped>
.time-validation-test {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.test-section {
  margin-bottom: 30px;
  padding: 20px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background-color: #fafafa;
}

.test-section h3 {
  margin-top: 0;
  color: #333;
}

.time-window-display {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-item {
  padding: 8px;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.loading {
  text-align: center;
  color: #666;
  font-style: italic;
}

.validation-results {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-item {
  padding: 8px;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.success {
  color: #67c23a;
  font-weight: bold;
}

.error {
  color: #f56c6c;
  font-weight: bold;
}

.warning {
  color: #e6a23c;
  font-weight: bold;
}

.error-list, .warning-list {
  margin: 8px 0 0 0;
  padding-left: 20px;
}

.error-list li {
  color: #f56c6c;
}

.warning-list li {
  color: #e6a23c;
}

.no-validation {
  text-align: center;
  color: #666;
  font-style: italic;
}

.test-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.server-test {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.server-result {
  background-color: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 16px;
  font-family: monospace;
  font-size: 12px;
  max-height: 300px;
  overflow-y: auto;
}

.server-result pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

@media (max-width: 768px) {
  .test-buttons {
    flex-direction: column;
  }
  
  .test-buttons .el-button {
    width: 100%;
  }
}
</style>