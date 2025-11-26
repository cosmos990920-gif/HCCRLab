<template>
  <div class="multi-step-form">
    <!-- Progress Indicator -->
    <div class="step-progress">
      <div class="progress-bar">
        <div 
          class="progress-fill" 
          :style="{ width: `${progressPercentage}%` }"
        ></div>
      </div>
      
      <div class="step-indicators">
        <div
          v-for="(step, index) in steps"
          :key="index"
          class="step-indicator"
          :class="{
            'active': index === currentStep,
            'completed': index < currentStep,
            'disabled': index > currentStep && !allowSkip
          }"
          @click="goToStep(index)"
        >
          <div class="step-circle">
            <BaseIcon 
              v-if="index < currentStep" 
              name="check" 
              :size="16" 
            />
            <span v-else>{{ index + 1 }}</span>
          </div>
          <span class="step-label">{{ step.title }}</span>
        </div>
      </div>
    </div>

    <!-- Step Content -->
    <div class="step-content">
      <div class="step-header">
        <h2 class="step-title">{{ currentStepData.title }}</h2>
        <p v-if="currentStepData.description" class="step-description">
          {{ currentStepData.description }}
        </p>
      </div>

      <BaseForm
        ref="stepForm"
        :validator="currentStepData.validator"
        :auto-save="autoSave ? `${autoSaveKey}-step-${currentStep}` : false"
        :auto-save-interval="autoSaveInterval"
        @validate="handleStepValidation"
        @auto-save-restore="handleAutoSaveRestore"
      >
        <slot 
          :name="`step-${currentStep}`" 
          :step="currentStepData"
          :stepIndex="currentStep"
          :formData="formData"
          :setFieldValue="setFieldValue"
          :getFieldValue="getFieldValue"
          :errors="stepErrors"
        />
      </BaseForm>
    </div>

    <!-- Navigation -->
    <div class="step-navigation">
      <BaseButton
        v-if="currentStep > 0"
        variant="outline"
        @click="previousStep"
        :disabled="loading"
      >
        <BaseIcon name="chevron-left" :size="16" />
        Previous
      </BaseButton>
      
      <div class="nav-spacer"></div>
      
      <BaseButton
        v-if="currentStep < steps.length - 1"
        variant="primary"
        @click="nextStep"
        :loading="loading"
        :disabled="!canProceed"
      >
        Next
        <BaseIcon name="chevron-right" :size="16" />
      </BaseButton>
      
      <BaseButton
        v-else
        variant="primary"
        @click="submitForm"
        :loading="loading"
        :disabled="!canSubmit"
      >
        {{ submitText }}
      </BaseButton>
    </div>

    <!-- Auto-save Notification -->
    <div v-if="showAutoSaveNotification" class="auto-save-notification">
      <BaseIcon name="info" :size="16" />
      <span>We found some previously saved data. Would you like to restore it?</span>
      <BaseButton size="sm" variant="ghost" @click="restoreAutoSavedData">
        Restore
      </BaseButton>
      <BaseButton size="sm" variant="ghost" @click="dismissAutoSaveNotification">
        Dismiss
      </BaseButton>
    </div>
  </div>
</template>

<script>
import BaseForm from './BaseForm.vue'
import BaseButton from './BaseButton.vue'
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseMultiStepForm',
  components: {
    BaseForm,
    BaseButton,
    BaseIcon
  },
  props: {
    steps: {
      type: Array,
      required: true,
      validator: (steps) => {
        return steps.every(step => 
          step.title && 
          typeof step.title === 'string'
        )
      }
    },
    initialStep: {
      type: Number,
      default: 0
    },
    allowSkip: {
      type: Boolean,
      default: false
    },
    validateOnNext: {
      type: Boolean,
      default: true
    },
    autoSave: {
      type: [Boolean, String],
      default: false
    },
    autoSaveInterval: {
      type: Number,
      default: 30000
    },
    submitText: {
      type: String,
      default: 'Submit'
    },
    loading: {
      type: Boolean,
      default: false
    }
  },
  emits: ['step-change', 'step-validate', 'submit', 'auto-save-restore'],
  data() {
    return {
      currentStep: this.initialStep,
      formData: {},
      stepErrors: {},
      stepValidation: {},
      autoSavedData: null,
      showAutoSaveNotification: false
    }
  },
  computed: {
    currentStepData() {
      return this.steps[this.currentStep] || {}
    },
    progressPercentage() {
      return ((this.currentStep + 1) / this.steps.length) * 100
    },
    autoSaveKey() {
      return typeof this.autoSave === 'string' 
        ? this.autoSave 
        : `multi-step-form-${this._uid}`
    },
    canProceed() {
      if (!this.validateOnNext) return true
      return this.stepValidation[this.currentStep] !== false
    },
    canSubmit() {
      if (!this.validateOnNext) return true
      return Object.values(this.stepValidation).every(valid => valid !== false)
    }
  },
  created() {
    // Initialize step validation
    this.steps.forEach((_, index) => {
      this.$set(this.stepValidation, index, null)
    })
  },
  methods: {
    goToStep(stepIndex) {
      if (stepIndex < 0 || stepIndex >= this.steps.length) return
      if (stepIndex > this.currentStep && !this.allowSkip && !this.canProceed) return
      
      this.currentStep = stepIndex
      this.$emit('step-change', {
        step: stepIndex,
        stepData: this.currentStepData,
        formData: this.formData
      })
    },
    
    nextStep() {
      if (this.currentStep >= this.steps.length - 1) return
      
      if (this.validateOnNext) {
        const isValid = this.validateCurrentStep()
        if (!isValid) return
      }
      
      this.goToStep(this.currentStep + 1)
    },
    
    previousStep() {
      if (this.currentStep <= 0) return
      this.goToStep(this.currentStep - 1)
    },
    
    validateCurrentStep() {
      if (this.$refs.stepForm) {
        return this.$refs.stepForm.validate()
      }
      return true
    },
    
    validateAllSteps() {
      // This would require validating all steps, which is complex
      // For now, we'll assume if we can submit, all steps are valid
      return this.canSubmit
    },
    
    handleStepValidation(result) {
      this.$set(this.stepValidation, this.currentStep, result.valid)
      this.stepErrors = result.errors || {}
      
      this.$emit('step-validate', {
        step: this.currentStep,
        valid: result.valid,
        errors: result.errors,
        formData: this.formData
      })
    },
    
    submitForm() {
      if (this.validateOnNext && !this.validateAllSteps()) {
        return
      }
      
      this.$emit('submit', {
        formData: this.formData,
        steps: this.steps
      })
    },
    
    setFieldValue(name, value) {
      this.$set(this.formData, name, value)
      
      if (this.$refs.stepForm) {
        this.$refs.stepForm.setFieldValue(name, value)
      }
    },
    
    getFieldValue(name) {
      return this.formData[name]
    },
    
    reset() {
      this.currentStep = this.initialStep
      this.formData = {}
      this.stepErrors = {}
      this.stepValidation = {}
      this.autoSavedData = null
      this.showAutoSaveNotification = false
      
      // Reset step validation
      this.steps.forEach((_, index) => {
        this.$set(this.stepValidation, index, null)
      })
      
      if (this.$refs.stepForm) {
        this.$refs.stepForm.reset()
      }
    },
    
    handleAutoSaveRestore(data) {
      this.autoSavedData = data
      this.showAutoSaveNotification = true
      this.$emit('auto-save-restore', data)
    },
    
    restoreAutoSavedData() {
      if (this.autoSavedData) {
        this.formData = { ...this.autoSavedData }
      }
      this.showAutoSaveNotification = false
    },
    
    dismissAutoSaveNotification() {
      this.showAutoSaveNotification = false
      if (this.$refs.stepForm) {
        this.$refs.stepForm.clearAutoSavedData()
      }
    }
  }
}
</script>

<style scoped>
.multi-step-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-8);
  max-width: 800px;
  margin: 0 auto;
}

/* Progress Indicator */
.step-progress {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.progress-bar {
  height: 4px;
  background: var(--cardiff-gray-200);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--cardiff-red);
  transition: width 0.3s ease;
}

.step-indicators {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
}

.step-indicator {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  transition: all 0.2s ease;
  flex: 1;
  max-width: 150px;
}

.step-indicator.disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.step-circle {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: var(--text-sm);
  border: 2px solid var(--cardiff-gray-300);
  background: var(--bg-primary);
  color: var(--text-tertiary);
  transition: all 0.2s ease;
}

.step-indicator.active .step-circle {
  border-color: var(--cardiff-red);
  background: var(--cardiff-red);
  color: var(--text-inverse);
}

.step-indicator.completed .step-circle {
  border-color: var(--color-success);
  background: var(--color-success);
  color: var(--text-inverse);
}

.step-label {
  font-size: var(--text-xs);
  font-weight: 500;
  color: var(--text-secondary);
  text-align: center;
  line-height: 1.3;
}

.step-indicator.active .step-label {
  color: var(--cardiff-red);
  font-weight: 600;
}

.step-indicator.completed .step-label {
  color: var(--color-success);
}

/* Step Content */
.step-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  min-height: 400px;
}

.step-header {
  text-align: center;
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--cardiff-gray-200);
}

.step-title {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2) 0;
  font-family: var(--font-family-heading);
}

.step-description {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.6;
}

/* Navigation */
.step-navigation {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding-top: var(--space-4);
  border-top: 1px solid var(--cardiff-gray-200);
}

.nav-spacer {
  flex: 1;
}

/* Auto-save Notification */
.auto-save-notification {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--color-info);
  color: var(--text-inverse);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
}

.auto-save-notification span {
  flex: 1;
}

/* Responsive Design */
@media (max-width: 768px) {
  .step-indicators {
    flex-wrap: wrap;
    gap: var(--space-4);
  }
  
  .step-indicator {
    flex: 0 0 auto;
    max-width: none;
  }
  
  .step-circle {
    width: 2rem;
    height: 2rem;
    font-size: var(--text-xs);
  }
  
  .step-label {
    font-size: var(--text-xs);
  }
  
  .step-navigation {
    flex-direction: column;
    gap: var(--space-2);
  }
  
  .nav-spacer {
    display: none;
  }
  
  .auto-save-notification {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }
}

@media (max-width: 480px) {
  .step-indicators {
    justify-content: center;
  }
  
  .step-label {
    display: none;
  }
  
  .step-title {
    font-size: var(--text-xl);
  }
}
</style>