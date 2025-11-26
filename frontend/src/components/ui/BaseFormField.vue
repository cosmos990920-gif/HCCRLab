<template>
  <BaseFormGroup :size="size" :layout="layout" :span="span">
    <template v-if="hasFieldComponent">
      <component
        :is="fieldComponent"
        v-bind="fieldProps"
        :model-value="fieldValue"
        :error-message="fieldError"
        @update:model-value="handleValueChange"
        @validate="handleValidate"
        @blur="handleBlur"
        @focus="handleFocus"
      >
        <template v-for="(_, slot) in $slots" #[slot]="slotProps">
          <slot :name="slot" v-bind="slotProps" />
        </template>
      </component>
    </template>
    <template v-else>
      <slot />
    </template>
  </BaseFormGroup>
</template>

<script>
import BaseFormGroup from './BaseFormGroup.vue'
import BaseInput from './BaseInput.vue'
import BaseTextarea from './BaseTextarea.vue'
import BaseSelect from './BaseSelect.vue'
import BaseFileUpload from './BaseFileUpload.vue'
import BaseCheckboxGroup from './BaseCheckboxGroup.vue'
import BaseRadioGroup from './BaseRadioGroup.vue'

export default {
  name: 'BaseFormField',
  components: {
    BaseFormGroup,
    BaseInput,
    BaseTextarea,
    BaseSelect,
    BaseFileUpload,
    BaseCheckboxGroup,
    BaseRadioGroup
  },
  props: {
    name: {
      type: String,
      required: false,
      default: ''
    },
    type: {
      type: String,
      default: 'input',
      validator: (value) => ['input', 'textarea', 'select', 'file', 'checkbox-group', 'radio-group'].includes(value)
    },
    modelValue: {
      type: [String, Number, Boolean, Array, File],
      default: ''
    },
    size: {
      type: String,
      default: null
    },
    layout: {
      type: String,
      default: null
    },
    span: {
      type: [Number, String],
      default: null
    },
    // Pass through all other props to the field component
    label: String,
    placeholder: String,
    helpText: String,
    tooltip: String,
    required: Boolean,
    disabled: Boolean,
    readonly: Boolean,
    loading: Boolean,
    clearable: Boolean,
    maxlength: [String, Number],
    minlength: [String, Number],
    min: [String, Number],
    max: [String, Number],
    step: [String, Number],
    autocomplete: String,
    validateOnBlur: Boolean,
    validateOnInput: Boolean,
    validateOnChange: Boolean,
    rules: Array,
    options: Array,
    rows: [String, Number],
    cols: [String, Number],
    showCharCount: Boolean,
    autoResize: Boolean,
    // File upload props
    multiple: Boolean,
    accept: String,
    maxSize: Number,
    maxFiles: Number,
    // Checkbox/Radio group props
    columns: Number
  },
  emits: ['update:modelValue', 'validate', 'blur', 'focus', 'change', 'clear', 'keydown'],
  inject: {
    baseForm: {
      default: null
    }
  },
  computed: {
    hasFieldComponent() {
      // 当未提供 name 时，作为纯包裹容器使用，渲染插槽内容，不绑定表单上下文
      return !!this.name
    },
    fieldComponent() {
      const components = {
        input: 'BaseInput',
        textarea: 'BaseTextarea',
        select: 'BaseSelect',
        file: 'BaseFileUpload',
        'checkbox-group': 'BaseCheckboxGroup',
        'radio-group': 'BaseRadioGroup'
      }
      return components[this.type] || 'BaseInput'
    },
    
    fieldValue() {
      // Use form context value if available, otherwise use prop
      if (!this.hasFieldComponent) return this.modelValue
      return this.baseForm?.getFieldValue(this.name) ?? this.modelValue
    },
    
    fieldError() {
      // Get error from form context if available
      if (!this.hasFieldComponent) return null
      return this.baseForm?.getFieldError(this.name) || null
    },
    
    fieldProps() {
      // Pass through all props except the ones we handle specially
      const { name, type, modelValue, size, layout, span, ...otherProps } = this.$props
      
      return {
        ...otherProps,
        size: size || this.baseForm?.size,
        disabled: this.disabled || this.baseForm?.disabled
      }
    }
  },
  methods: {
    handleValueChange(value) {
      // Update form context if available
      if (this.baseForm && this.hasFieldComponent) {
        this.baseForm.setFieldValue(this.name, value)
      }
      
      // Emit to parent
      this.$emit('update:modelValue', value)
    },
    
    handleValidate(result) {
      // Update form context if available
      if (this.baseForm && this.hasFieldComponent) {
        if (result.valid) {
          this.baseForm.clearFieldError(this.name)
        } else {
          this.baseForm.setFieldError(this.name, result.message)
        }
      }
      
      this.$emit('validate', result)
    },
    
    handleBlur(event) {
      this.$emit('blur', event)
    },
    
    handleFocus(event) {
      this.$emit('focus', event)
    }
  }
}
</script>

<style scoped>
/* No additional styles needed - styling comes from the field components */
</style>