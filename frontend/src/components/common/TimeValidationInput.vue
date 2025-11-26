<template>
  <div class="time-validation-input">
    <!-- Date Time Range Picker -->
    <div class="time-picker-container">
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="to"
        start-placeholder="Start date"
        end-placeholder="End date"
        format="YYYY-MM-DD"
        value-format="YYYY-MM-DD"
        :disabled-date="disabledDate"
        :shortcuts="[]"
        :clearable="clearable"
        :size="size"
        @change="handleDateChange"
        class="datetime-range-picker"
        unlink-panels
      />
      
      <!-- Validation Status Indicator -->
      <div v-if="showValidationStatus" class="validation-status">
        <el-icon v-if="validationStatus === 'validating'" class="is-loading">
          <Loading />
        </el-icon>
        <el-icon v-else-if="validationStatus === 'valid'" class="is-success">
          <Check />
        </el-icon>
        <el-icon v-else-if="validationStatus === 'invalid'" class="is-error">
          <Close />
        </el-icon>
      </div>
    </div>

    <!-- Real-time Status Message -->
    <div v-if="realTimeStatus && showRealTimeStatus" class="real-time-status">
      <el-alert
        :title="realTimeStatus.message"
        :type="realTimeStatus.type"
        :show-icon="true"
        :closable="false"
        size="small"
      />
    </div>

    <!-- Validation Messages -->
    <div v-if="showValidationMessages && validationMessages.length > 0" class="validation-messages">
      <el-alert
        v-for="(message, index) in validationMessages"
        :key="index"
        :title="message.message"
        :type="message.type"
        :show-icon="true"
        :closable="false"
        size="small"
        class="validation-message"
      />
    </div>

    <!-- Time Window Info -->
    <div v-if="showTimeWindowInfo && timeWindowInfo" class="time-window-info">
      <el-card shadow="never" class="info-card">
        <template #header>
          <div class="card-header">
            <el-icon><Clock /></el-icon>
            <span>Available Time Window</span>
          </div>
        </template>
        <div class="time-info">
          <div class="info-item">
            <span class="label">Current Time:</span>
            <span class="value">{{ timeWindowInfo.current }}</span>
          </div>
          <div class="info-item">
            <span class="label">Latest Booking:</span>
            <span class="value">{{ timeWindowInfo.latest }}</span>
          </div>
          <div class="info-item">
            <span class="label">Window:</span>
            <span class="value">{{ timeWindowInfo.windowHours }} hours</span>
          </div>
        </div>
      </el-card>
    </div>

    <!-- Duration Info -->
    <div v-if="showDurationInfo && durationInfo" class="duration-info">
      <el-tag :type="getDurationTagType()" size="small">
        Duration: {{ durationInfo.hours }}h {{ durationInfo.minutes }}m
      </el-tag>
    </div>

    <!-- Suggested Times -->
    <div v-if="showSuggestions && suggestedTimes.length > 0" class="suggested-times">
      <div class="suggestions-header">
        <el-icon><Lightbulb /></el-icon>
        <span>Suggested Times</span>
      </div>
      <div class="suggestions-list">
        <el-button
          v-for="(suggestion, index) in suggestedTimes"
          :key="index"
          size="small"
          type="primary"
          plain
          @click="applySuggestion(suggestion)"
          class="suggestion-button"
        >
          {{ suggestion.label }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { useTimeValidation } from '@/composables/useTimeValidation'
import {
  Clock,
  Check,
  Close,
  Loading,
  Lightbulb
} from '@element-plus/icons-vue'

export default {
  name: 'TimeValidationInput',
  components: {
    Clock,
    Check,
    Close,
    Loading,
    Lightbulb
  },
  props: {
    modelValue: {
      type: Array,
      default: () => [null, null]
    },
    clearable: {
      type: Boolean,
      default: true
    },
    size: {
      type: String,
      default: 'default'
    },
    showValidationStatus: {
      type: Boolean,
      default: true
    },
    showRealTimeStatus: {
      type: Boolean,
      default: true
    },
    showValidationMessages: {
      type: Boolean,
      default: true
    },
    showTimeWindowInfo: {
      type: Boolean,
      default: false
    },
    showDurationInfo: {
      type: Boolean,
      default: true
    },
    showSuggestions: {
      type: Boolean,
      default: false
    },
    suggestedDuration: {
      type: Number,
      default: 2
    }
  },
  emits: ['update:modelValue', 'validation-change'],
  setup(props, { emit }) {
    // Use time validation composable
    const {
      timeWindow,
      validationResult,
      isValidating,
      realTimeStatus,
      startTime,
      endTime,
      isValid,
      isWithinWindow,
      validationStatus,
      timeWindowInfo,
      durationInfo,
      getDisabledDates,
      getSuggestedTimes,
      getAllMessages,
      setTimes
    } = useTimeValidation()

    // Local state
    const timeRange = ref([null, null]) // emitted datetimes with 00:00:00/23:59:59
    const dateRange = ref([null, null]) // UI-only dates
    const disabledDateConfig = ref(null)
    const suggestedTimes = ref([])

    // Computed properties
    const validationMessages = computed(() => {
      return getAllMessages()
    })

    // Initialize disabled dates
    const initializeDisabledDates = async () => {
      try {
        disabledDateConfig.value = await getDisabledDates()
      } catch (error) {
        console.error('Failed to get disabled dates:', error)
      }
    }

    // Load suggested times
    const loadSuggestedTimes = async () => {
      if (!props.showSuggestions) return
      
      try {
        suggestedTimes.value = await getSuggestedTimes(props.suggestedDuration)
      } catch (error) {
        console.error('Failed to get suggested times:', error)
      }
    }

    // Disabled date function for date picker
    const disabledDate = (date) => {
      if (!disabledDateConfig.value?.disabledDate) return false
      return disabledDateConfig.value.disabledDate(date)
    }

    // Handle date-only change; expand to full-day datetimes for API/validation
    const handleDateChange = (value) => {
      if (value && value.length === 2 && value[0] && value[1]) {
        const startDate = value[0]
        const endDate = value[1]
        const startISO = `${startDate} 00:00:00`
        const endISO = `${endDate} 23:59:59`
        dateRange.value = [startDate, endDate]
        timeRange.value = [startISO, endISO]
        setTimes(startISO, endISO)
        emit('update:modelValue', [startISO, endISO])
      } else {
        dateRange.value = [null, null]
        timeRange.value = [null, null]
        setTimes(null, null)
        emit('update:modelValue', [null, null])
      }
    }

    // Quick shortcuts for hour-level selection within 24h
    const makeShortcut = (label, hours) => ({
      text: label,
      value: () => {
        const now = new Date()
        now.setMinutes(0, 0, 0)
        const start = new Date(Math.max(now.getTime(), (timeWindow.value?.earliest || now).getTime()))
        const endCandidate = new Date(start.getTime() + hours * 60 * 60 * 1000)
        const latest = timeWindow.value?.latest || new Date(start.getTime() + 24 * 60 * 60 * 1000)
        const end = endCandidate > latest ? latest : endCandidate
        const toISO = (d) => new Date(d).toISOString().slice(0, 19)
        return [toISO(start), toISO(end)]
      }
    })

    const shortcuts = computed(() => [])

    // Default time range shown when panel opens
    const defaultTimeRange = computed(() => [])

    // Apply suggested time
    const applySuggestion = (suggestion) => {
      const startISO = suggestion.start.toISOString().slice(0, 19)
      const endISO = suggestion.end.toISOString().slice(0, 19)
      
      timeRange.value = [startISO, endISO]
      handleDateTimeChange([startISO, endISO])
    }

    // Get duration tag type based on duration
    const getDurationTagType = () => {
      if (!durationInfo.value) return 'info'
      
      const hours = durationInfo.value.hours
      if (hours <= 2) return 'success'
      if (hours <= 6) return 'warning'
      return 'danger'
    }

    // Watch for validation changes and emit
    watch([isValid, validationResult], () => {
      emit('validation-change', {
        valid: isValid.value,
        within24h: isWithinWindow.value,
        errors: validationResult.value?.errors || [],
        warnings: validationResult.value?.warnings || []
      })
    })

    // Watch for prop changes
    watch(() => props.modelValue, (newValue) => {
      if (newValue && newValue.length === 2 && newValue[0] && newValue[1]) {
        timeRange.value = [...newValue]
        // derive dates for UI
        const toDateOnly = (dt) => String(dt).slice(0, 10)
        dateRange.value = [toDateOnly(newValue[0]), toDateOnly(newValue[1])]
        setTimes(newValue[0], newValue[1])
      } else {
        timeRange.value = [null, null]
        dateRange.value = [null, null]
        setTimes(null, null)
      }
    }, { immediate: true })

    // Initialize component
    onMounted(async () => {
      await initializeDisabledDates()
      await loadSuggestedTimes()
    })

    return {
      // State
      timeRange,
      suggestedTimes,
      shortcuts,
      defaultTimeRange,
      
      // Computed
      validationMessages,
      validationStatus,
      realTimeStatus,
      timeWindowInfo,
      durationInfo,
      
      // Methods
      disabledDate,
      handleDateChange,
      applySuggestion,
      getDurationTagType
    }
  }
}
</script>

<style scoped>
.time-validation-input {
  width: 100%;
}

.time-picker-container {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.datetime-range-picker {
  flex: 1;
}

.validation-status {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
}

.validation-status .el-icon {
  font-size: 16px;
}

.validation-status .is-loading {
  color: var(--el-color-primary);
  animation: rotate 2s linear infinite;
}

.validation-status .is-success {
  color: var(--el-color-success);
}

.validation-status .is-error {
  color: var(--el-color-error);
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.real-time-status {
  margin-bottom: 12px;
}

.validation-messages {
  margin-bottom: 12px;
}

.validation-message {
  margin-bottom: 8px;
}

.validation-message:last-child {
  margin-bottom: 0;
}

.time-window-info {
  margin-bottom: 12px;
}

.info-card {
  border: 1px solid var(--el-border-color-light);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.time-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-item .label {
  font-weight: 500;
  color: var(--el-text-color-regular);
}

.info-item .value {
  color: var(--el-text-color-primary);
  font-family: monospace;
}

.duration-info {
  margin-bottom: 12px;
}

.suggested-times {
  margin-top: 16px;
  padding: 16px;
  background-color: var(--el-bg-color-page);
  border-radius: 8px;
  border: 1px solid var(--el-border-color-light);
}

.suggestions-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-weight: 500;
  color: var(--el-text-color-primary);
}

.suggestions-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.suggestion-button {
  font-size: 12px;
  padding: 4px 8px;
}

/* Responsive design */
@media (max-width: 768px) {
  .time-picker-container {
    flex-direction: column;
    align-items: stretch;
  }
  
  .validation-status {
    align-self: center;
    margin-top: 8px;
  }
  
  .suggestions-list {
    flex-direction: column;
  }
  
  .suggestion-button {
    width: 100%;
  }
}
</style>