# Enhanced Form Components Documentation

This document provides comprehensive documentation for the enhanced form components system, including validation, auto-save, and multi-step form capabilities.

## Table of Contents

1. [Overview](#overview)
2. [Basic Form Components](#basic-form-components)
3. [Advanced Form Components](#advanced-form-components)
4. [Form Validation](#form-validation)
5. [Multi-Step Forms](#multi-step-forms)
6. [Auto-Save Functionality](#auto-save-functionality)
7. [Usage Examples](#usage-examples)

## Overview

The enhanced form system provides a comprehensive set of components for building modern, accessible, and user-friendly forms with the following features:

- **Standardized Components**: Consistent styling and behavior across all form elements
- **Real-time Validation**: Immediate feedback with clear error messages
- **Tooltips and Help Text**: Contextual guidance for users
- **Auto-save**: Automatic form data persistence and recovery
- **Multi-step Forms**: Complex workflows broken into manageable steps
- **Accessibility**: WCAG 2.1 AA compliant with proper ARIA labels
- **Responsive Design**: Works seamlessly across all device sizes

## Basic Form Components

### BaseInput

A versatile input component supporting various input types with validation and styling.

```vue
<BaseInput
  v-model="value"
  type="email"
  label="Email Address"
  placeholder="Enter your email"
  help-text="We'll never share your email"
  tooltip="Use your primary email address"
  required
  :rules="[validationRules.required(), validationRules.email()]"
  clearable
  loading
/>
```

**Props:**
- `type`: Input type (text, email, password, number, etc.)
- `label`: Field label
- `placeholder`: Placeholder text
- `helpText`: Help text displayed below the field
- `tooltip`: Tooltip text shown on hover
- `required`: Shows required indicator
- `disabled`: Disables the input
- `clearable`: Shows clear button
- `loading`: Shows loading spinner
- `rules`: Array of validation rules

### BaseTextarea

Multi-line text input with auto-resize and character counting capabilities.

```vue
<BaseTextarea
  v-model="description"
  label="Description"
  placeholder="Enter description..."
  help-text="Provide detailed information"
  :rows="4"
  :maxlength="500"
  show-char-count
  auto-resize
  required
  :rules="[validationRules.required(), validationRules.minLength(50)]"
/>
```

**Props:**
- `rows`: Number of visible rows
- `maxlength`: Maximum character limit
- `showCharCount`: Display character counter
- `autoResize`: Automatically adjust height

### BaseSelect

Dropdown selection component with search and grouping capabilities.

```vue
<BaseSelect
  v-model="category"
  label="Category"
  placeholder="Select a category"
  help-text="Choose the most appropriate category"
  required
  :options="[
    { label: 'Option 1', value: 'opt1' },
    { label: 'Option 2', value: 'opt2', disabled: true },
    { label: 'Option 3', value: 'opt3' }
  ]"
  :rules="[validationRules.required()]"
/>
```

**Props:**
- `options`: Array of options (string, number, or objects with label/value)
- `placeholder`: Placeholder text when no option is selected

## Advanced Form Components

### BaseFileUpload

File upload component with drag-and-drop, multiple file support, and validation.

```vue
<BaseFileUpload
  v-model="files"
  label="Upload Documents"
  help-text="PDF, DOC, or DOCX files only"
  tooltip="Supporting documents help us understand your needs"
  multiple
  accept=".pdf,.doc,.docx"
  :max-size="10 * 1024 * 1024"
  :max-files="5"
  :rules="[validationRules.file({ 
    allowedTypes: ['application/pdf'], 
    maxSize: 10 * 1024 * 1024 
  })]"
/>
```

**Props:**
- `multiple`: Allow multiple file selection
- `accept`: File type restrictions
- `maxSize`: Maximum file size in bytes
- `maxFiles`: Maximum number of files

### BaseCheckboxGroup

Checkbox group for multiple selections with flexible layouts.

```vue
<BaseCheckboxGroup
  v-model="selectedServices"
  label="Required Services"
  help-text="Select all services you need"
  layout="grid"
  :columns="2"
  :options="[
    { label: 'Consulting', value: 'consulting', description: 'Strategic advice' },
    { label: 'Development', value: 'development', description: 'Custom software' },
    { label: 'Testing', value: 'testing', description: 'Quality assurance' }
  ]"
  :rules="[validationRules.array({ minItems: 1 })]"
/>
```

**Props:**
- `layout`: Layout style (vertical, horizontal, grid)
- `columns`: Number of columns for grid layout
- `options`: Array of checkbox options with optional descriptions

### BaseRadioGroup

Radio button group for single selection with flexible layouts.

```vue
<BaseRadioGroup
  v-model="priority"
  label="Priority Level"
  help-text="Select the urgency level"
  layout="horizontal"
  :options="[
    { label: 'Low', value: 'low', description: 'No rush' },
    { label: 'Medium', value: 'medium', description: 'Standard priority' },
    { label: 'High', value: 'high', description: 'Needs attention soon' }
  ]"
  :rules="[validationRules.required()]"
/>
```

## Form Validation

### Validation Rules

The validation system provides a comprehensive set of built-in rules:

```javascript
import { validationRules, commonRules } from '@/utils/validation'

// Basic validation rules
validationRules.required('This field is required')
validationRules.email('Please enter a valid email')
validationRules.minLength(5, 'Must be at least 5 characters')
validationRules.maxLength(100, 'Must be no more than 100 characters')
validationRules.pattern(/^[A-Z]/, 'Must start with uppercase letter')

// File validation
validationRules.file({
  maxSize: 5 * 1024 * 1024, // 5MB
  allowedTypes: ['image/jpeg', 'image/png'],
  message: 'Please select a valid image file'
})

// Array validation (for checkboxes/multi-select)
validationRules.array({
  minItems: 1,
  maxItems: 5,
  message: 'Please select 1-5 options'
})

// Conditional validation
validationRules.when(
  (allValues) => allValues.type === 'premium',
  [validationRules.required(), validationRules.minLength(10)]
)

// Common rule combinations
commonRules.requiredEmail
commonRules.requiredText(5)
commonRules.password(8)
commonRules.confirmPassword(originalPassword)
commonRules.phoneNumber
commonRules.imageFile
commonRules.documentFile
```

### Form Validator Class

```javascript
import { FormValidator } from '@/utils/validation'

const validator = new FormValidator()
  .addField('email', commonRules.requiredEmail)
  .addField('password', commonRules.password(8))
  .addField('confirmPassword', commonRules.confirmPassword(password))

// Validate single field
const result = validator.validateField('email', 'user@example.com')
// { valid: true, message: null }

// Validate all fields
const allResults = validator.validateAll(formData)
// { valid: false, errors: { password: 'Password is required' } }
```

## Multi-Step Forms

### BaseMultiStepForm

Create complex multi-step workflows with progress tracking and validation.

```vue
<BaseMultiStepForm
  :steps="[
    { title: 'Personal Info', description: 'Basic information about you' },
    { title: 'Preferences', description: 'Your preferences and settings' },
    { title: 'Review', description: 'Review and confirm your information' }
  ]"
  :validate-on-next="true"
  :auto-save="true"
  submit-text="Complete Registration"
  @step-change="handleStepChange"
  @submit="handleSubmit"
>
  <template #step-0="{ formData, setFieldValue }">
    <!-- Step 1 content -->
    <BaseFormField name="firstName" type="input" label="First Name" />
    <BaseFormField name="lastName" type="input" label="Last Name" />
  </template>
  
  <template #step-1="{ formData, setFieldValue }">
    <!-- Step 2 content -->
    <BaseFormField name="notifications" type="checkbox-group" label="Notifications" />
  </template>
  
  <template #step-2="{ formData }">
    <!-- Step 3 content - Review -->
    <div class="review-section">
      <h3>Review Your Information</h3>
      <p>Name: {{ formData.firstName }} {{ formData.lastName }}</p>
    </div>
  </template>
</BaseMultiStepForm>
```

**Props:**
- `steps`: Array of step configurations
- `validateOnNext`: Validate current step before proceeding
- `allowSkip`: Allow skipping to any step
- `autoSave`: Enable auto-save functionality
- `submitText`: Text for final submit button

## Auto-Save Functionality

### Automatic Form Persistence

Forms can automatically save user input and restore it on page reload:

```vue
<BaseForm
  :auto-save="true"
  auto-save-interval="30000"
  @auto-save-restore="handleRestore"
>
  <!-- Form fields -->
</BaseForm>
```

### Manual Auto-Save Control

```javascript
import { AutoSave } from '@/utils/validation'

const autoSave = new AutoSave('my-form-key', 30000)

// Start auto-saving
autoSave.startAutoSave(() => formData)

// Check for saved data
if (autoSave.hasSavedData()) {
  const savedData = autoSave.getSavedData()
  // Restore form data
}

// Clear saved data
autoSave.clear()
```

## Usage Examples

### Complete Form with All Features

```vue
<template>
  <BaseForm
    :validator="formValidator"
    :auto-save="true"
    @submit="handleSubmit"
  >
    <template #default="{ validate, errors, hasErrors }">
      <!-- Basic fields -->
      <BaseFormField
        name="email"
        type="input"
        input-type="email"
        label="Email"
        required
        :rules="commonRules.requiredEmail"
        v-model="formData.email"
      />
      
      <!-- File upload -->
      <BaseFormField
        name="avatar"
        type="file"
        label="Profile Picture"
        accept="image/*"
        :max-size="5 * 1024 * 1024"
        :rules="commonRules.imageFile"
        v-model="formData.avatar"
      />
      
      <!-- Checkbox group -->
      <BaseFormField
        name="interests"
        type="checkbox-group"
        label="Interests"
        layout="grid"
        :columns="2"
        :options="interestOptions"
        :rules="commonRules.requiredSelection(1)"
        v-model="formData.interests"
      />
      
      <!-- Submit button -->
      <BaseButton
        type="submit"
        variant="primary"
        :disabled="hasErrors"
      >
        Submit
      </BaseButton>
    </template>
  </BaseForm>
</template>

<script>
import { FormValidator, commonRules } from '@/utils/validation'

export default {
  data() {
    return {
      formData: {
        email: '',
        avatar: null,
        interests: []
      },
      formValidator: new FormValidator()
        .addField('email', commonRules.requiredEmail)
        .addField('avatar', commonRules.imageFile)
        .addField('interests', commonRules.requiredSelection(1))
    }
  },
  methods: {
    handleSubmit() {
      console.log('Form submitted:', this.formData)
    }
  }
}
</script>
```

### Custom Validation Rules

```javascript
// Custom validation rule
const customRule = validationRules.custom(
  (value) => value.includes('@company.com'),
  'Must be a company email address'
)

// Conditional validation
const conditionalRule = validationRules.when(
  (allValues) => allValues.accountType === 'premium',
  [validationRules.required(), validationRules.minLength(10)]
)
```

## Best Practices

1. **Always provide labels and help text** for better accessibility
2. **Use tooltips for additional context** without cluttering the interface
3. **Group related fields** using form sections
4. **Validate on blur for better UX** rather than on every keystroke
5. **Provide clear error messages** that tell users how to fix issues
6. **Use auto-save for long forms** to prevent data loss
7. **Test with keyboard navigation** to ensure accessibility
8. **Consider mobile users** with appropriate input types and sizing

## Accessibility Features

- **ARIA labels and descriptions** for screen readers
- **Keyboard navigation support** for all interactive elements
- **Focus management** with visible focus indicators
- **Color contrast compliance** meeting WCAG 2.1 AA standards
- **Semantic HTML structure** for better screen reader support
- **Error announcements** for dynamic validation feedback

## Browser Support

The form components support all modern browsers:
- Chrome 70+
- Firefox 65+
- Safari 12+
- Edge 79+

For older browser support, consider adding appropriate polyfills for:
- CSS Grid (for grid layouts)
- File API (for file uploads)
- Local Storage (for auto-save)