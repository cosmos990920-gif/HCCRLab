<template>
  <div class="progress-container">
    <!-- Linear Progress -->
    <div v-if="type === 'linear'" :class="progressClasses">
      <div 
        class="progress-bar"
        :style="{ width: `${percentage}%` }"
      >
        <div v-if="animated" class="progress-shine"></div>
      </div>
      <div v-if="showLabel" class="progress-label">
        {{ label || `${percentage}%` }}
      </div>
    </div>

    <!-- Circular Progress -->
    <div v-else-if="type === 'circular'" class="progress-circular">
      <svg 
        :width="size" 
        :height="size" 
        class="progress-svg"
        :class="{ 'progress-animated': animated }"
      >
        <circle
          :cx="size / 2"
          :cy="size / 2"
          :r="radius"
          class="progress-track"
          :stroke-width="strokeWidth"
        />
        <circle
          :cx="size / 2"
          :cy="size / 2"
          :r="radius"
          class="progress-circle"
          :stroke-width="strokeWidth"
          :stroke-dasharray="circumference"
          :stroke-dashoffset="strokeDashoffset"
          :style="{ 
            strokeDasharray: circumference,
            strokeDashoffset: strokeDashoffset 
          }"
        />
      </svg>
      <div v-if="showLabel" class="progress-circular-label">
        {{ label || `${percentage}%` }}
      </div>
    </div>

    <!-- Step Progress -->
    <div v-else-if="type === 'steps'" class="progress-steps">
      <div 
        v-for="(step, index) in steps" 
        :key="index"
        class="progress-step"
        :class="{
          'step-completed': index < currentStep,
          'step-active': index === currentStep,
          'step-pending': index > currentStep
        }"
      >
        <div class="step-indicator">
          <BaseIcon 
            v-if="index < currentStep" 
            name="check" 
            :size="16" 
            class="step-check"
          />
          <span v-else class="step-number">{{ index + 1 }}</span>
        </div>
        <div class="step-content">
          <div class="step-title">{{ step.title }}</div>
          <div v-if="step.description" class="step-description">
            {{ step.description }}
          </div>
        </div>
        <div 
          v-if="index < steps.length - 1" 
          class="step-connector"
          :class="{
            'connector-completed': index < currentStep,
            'connector-active': index === currentStep - 1
          }"
        ></div>
      </div>
    </div>

    <!-- Indeterminate Progress -->
    <div v-else-if="type === 'indeterminate'" class="progress-indeterminate">
      <div class="progress-indeterminate-bar"></div>
    </div>
  </div>
</template>

<script>
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseProgress',
  components: {
    BaseIcon
  },
  props: {
    type: {
      type: String,
      default: 'linear',
      validator: (value) => ['linear', 'circular', 'steps', 'indeterminate'].includes(value)
    },
    value: {
      type: Number,
      default: 0
    },
    max: {
      type: Number,
      default: 100
    },
    size: {
      type: Number,
      default: 80
    },
    strokeWidth: {
      type: Number,
      default: 4
    },
    variant: {
      type: String,
      default: 'primary',
      validator: (value) => ['primary', 'success', 'warning', 'error', 'info'].includes(value)
    },
    animated: {
      type: Boolean,
      default: true
    },
    showLabel: {
      type: Boolean,
      default: false
    },
    label: {
      type: String,
      default: null
    },
    steps: {
      type: Array,
      default: () => []
    },
    currentStep: {
      type: Number,
      default: 0
    }
  },
  computed: {
    percentage() {
      return Math.min(Math.max((this.value / this.max) * 100, 0), 100)
    },
    radius() {
      return (this.size - this.strokeWidth) / 2
    },
    circumference() {
      return 2 * Math.PI * this.radius
    },
    strokeDashoffset() {
      return this.circumference - (this.percentage / 100) * this.circumference
    },
    progressClasses() {
      return [
        'progress-linear',
        `progress-${this.variant}`,
        {
          'progress-animated': this.animated
        }
      ]
    }
  }
}
</script>

<style scoped>
.progress-container {
  width: 100%;
}

/* Linear Progress */
.progress-linear {
  position: relative;
  width: 100%;
  height: 8px;
  background-color: var(--bg-secondary);
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
  position: relative;
  overflow: hidden;
}

.progress-primary .progress-bar {
  background-color: var(--cardiff-red);
}

.progress-success .progress-bar {
  background-color: var(--color-success);
}

.progress-warning .progress-bar {
  background-color: var(--color-warning);
}

.progress-error .progress-bar {
  background-color: var(--color-error);
}

.progress-info .progress-bar {
  background-color: var(--color-info);
}

.progress-shine {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent
  );
  animation: progress-shine 1.5s ease-in-out infinite;
}

.progress-label {
  margin-top: 0.5rem;
  font-size: 0.875rem;
  color: var(--text-secondary);
  text-align: center;
}

/* Circular Progress */
.progress-circular {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.progress-svg {
  transform: rotate(-90deg);
}

.progress-track {
  fill: none;
  stroke: var(--bg-secondary);
}

.progress-circle {
  fill: none;
  stroke: var(--cardiff-red);
  stroke-linecap: round;
  transition: stroke-dashoffset 0.3s ease;
}

.progress-animated .progress-circle {
  animation: progress-rotate 2s linear infinite;
}

.progress-circular-label {
  position: absolute;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary);
}

/* Step Progress */
.progress-steps {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.progress-step {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  position: relative;
}

.step-indicator {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.875rem;
  font-weight: 600;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.step-completed .step-indicator {
  background-color: var(--color-success);
  color: white;
}

.step-active .step-indicator {
  background-color: var(--cardiff-red);
  color: white;
}

.step-pending .step-indicator {
  background-color: var(--bg-secondary);
  color: var(--text-tertiary);
  border: 2px solid var(--bg-tertiary);
}

.step-number {
  font-size: 0.875rem;
}

.step-content {
  flex: 1;
  padding-top: 0.25rem;
}

.step-title {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.25rem;
}

.step-completed .step-title {
  color: var(--color-success);
}

.step-active .step-title {
  color: var(--cardiff-red);
}

.step-pending .step-title {
  color: var(--text-tertiary);
}

.step-description {
  font-size: 0.875rem;
  color: var(--text-secondary);
  line-height: 1.4;
}

.step-connector {
  position: absolute;
  left: 15px;
  top: 32px;
  bottom: -16px;
  width: 2px;
  background-color: var(--bg-tertiary);
  transition: background-color 0.3s ease;
}

.connector-completed {
  background-color: var(--color-success);
}

.connector-active {
  background: linear-gradient(to bottom, var(--cardiff-red), var(--bg-tertiary));
}

/* Indeterminate Progress */
.progress-indeterminate {
  width: 100%;
  height: 4px;
  background-color: var(--bg-secondary);
  border-radius: 2px;
  overflow: hidden;
}

.progress-indeterminate-bar {
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    var(--cardiff-red),
    transparent
  );
  animation: progress-indeterminate 1.5s ease-in-out infinite;
}

/* Animations */
@keyframes progress-shine {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

@keyframes progress-rotate {
  0% {
    transform: rotate(-90deg);
  }
  100% {
    transform: rotate(270deg);
  }
}

@keyframes progress-indeterminate {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

/* Responsive design */
@media (max-width: 768px) {
  .progress-steps {
    gap: 0.75rem;
  }
  
  .progress-step {
    gap: 0.75rem;
  }
  
  .step-indicator {
    width: 28px;
    height: 28px;
    font-size: 0.8125rem;
  }
  
  .step-connector {
    left: 13px;
    top: 28px;
    bottom: -12px;
  }
  
  .step-title {
    font-size: 0.875rem;
  }
  
  .step-description {
    font-size: 0.8125rem;
  }
}
</style>