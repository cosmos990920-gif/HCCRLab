<template>
  <div class="base-form-item" :class="{ 'is-required': required, 'has-error': hasError }">
    <label v-if="label" class="form-item-label">
      {{ label }}
      <span v-if="required" class="required-indicator">*</span>
    </label>
    <div class="form-item-content">
      <slot></slot>
    </div>
    <div v-if="error" class="form-item-error">
      {{ error }}
    </div>
    <div v-if="help" class="form-item-help">
      {{ help }}
    </div>
  </div>
</template>

<script>
export default {
  name: 'BaseFormItem',
  props: {
    label: {
      type: String,
      default: ''
    },
    required: {
      type: Boolean,
      default: false
    },
    error: {
      type: String,
      default: ''
    },
    help: {
      type: String,
      default: ''
    }
  },
  computed: {
    hasError() {
      return !!this.error
    }
  }
}
</script>

<style scoped>
.base-form-item {
  margin-bottom: var(--space-4);
}

.form-item-label {
  display: block;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.required-indicator {
  color: var(--color-error);
  margin-left: var(--space-1);
}

.form-item-content {
  width: 100%;
}

.form-item-error {
  margin-top: var(--space-1);
  font-size: var(--text-xs);
  color: var(--color-error);
}

.form-item-help {
  margin-top: var(--space-1);
  font-size: var(--text-xs);
  color: var(--text-secondary);
}

.base-form-item.has-error .form-item-label {
  color: var(--color-error);
}
</style>
