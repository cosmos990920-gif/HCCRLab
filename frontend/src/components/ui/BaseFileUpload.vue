<template>
  <div class="base-file-upload" :class="{ 'has-error': hasError, 'is-disabled': disabled }">
    <label v-if="label" class="upload-label" :class="{ required: required }">
      {{ label }}
      <span v-if="tooltip" class="tooltip-trigger" @mouseenter="showTooltip = true" @mouseleave="showTooltip = false">
        <BaseIcon name="help" :size="14" />
        <div v-if="showTooltip" class="tooltip">{{ tooltip }}</div>
      </span>
    </label>
    
    <div 
      class="upload-area"
      :class="uploadAreaClasses"
      @click="triggerFileInput"
      @dragover.prevent="handleDragOver"
      @dragleave.prevent="handleDragLeave"
      @drop.prevent="handleDrop"
    >
      <input
        ref="fileInput"
        type="file"
        :accept="accept"
        :multiple="multiple"
        :disabled="disabled"
        class="file-input"
        @change="handleFileSelect"
      />
      
      <div v-if="!selectedFiles.length" class="upload-placeholder">
        <BaseIcon name="upload" :size="32" />
        <p class="upload-text">
          <span class="upload-primary">Click to upload</span>
          <span v-if="!disabled" class="upload-secondary">or drag and drop</span>
        </p>
        <p v-if="accept || maxSize" class="upload-hint">
          <span v-if="accept">{{ acceptText }}</span>
          <span v-if="accept && maxSize"> • </span>
          <span v-if="maxSize">Max {{ formatFileSize(maxSize) }}</span>
        </p>
      </div>
      
      <div v-else class="file-list">
        <div
          v-for="(file, index) in selectedFiles"
          :key="index"
          class="file-item"
        >
          <div class="file-info">
            <BaseIcon name="file" :size="16" />
            <div class="file-details">
              <span class="file-name">{{ file.name }}</span>
              <span class="file-size">{{ formatFileSize(file.size) }}</span>
            </div>
          </div>
          
          <button
            v-if="!disabled"
            type="button"
            class="remove-file"
            @click.stop="removeFile(index)"
          >
            <BaseIcon name="close" :size="16" />
          </button>
        </div>
        
        <button
          v-if="multiple && !disabled"
          type="button"
          class="add-more-btn"
          @click="triggerFileInput"
        >
          <BaseIcon name="plus" :size="16" />
          Add more files
        </button>
      </div>
    </div>
    
    <div v-if="helpText || hasError" class="upload-feedback">
      <p v-if="hasError" class="error-message">{{ errorMessage }}</p>
      <p v-else-if="helpText" class="help-text">{{ helpText }}</p>
    </div>
  </div>
</template>

<script>
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'BaseFileUpload',
  components: {
    BaseIcon
  },
  props: {
    modelValue: {
      type: [File, Array],
      default: null
    },
    label: {
      type: String,
      default: null
    },
    helpText: {
      type: String,
      default: null
    },
    tooltip: {
      type: String,
      default: null
    },
    required: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    },
    multiple: {
      type: Boolean,
      default: false
    },
    accept: {
      type: String,
      default: null
    },
    maxSize: {
      type: Number,
      default: 5 * 1024 * 1024 // 5MB
    },
    maxFiles: {
      type: Number,
      default: 10
    },
    validateOnChange: {
      type: Boolean,
      default: true
    },
    rules: {
      type: Array,
      default: () => []
    },
    errorMessage: {
      type: String,
      default: null
    }
  },
  emits: ['update:modelValue', 'change', 'validate'],
  data() {
    return {
      isDragOver: false,
      showTooltip: false,
      internalError: null
    }
  },
  computed: {
    selectedFiles() {
      if (!this.modelValue) return []
      return Array.isArray(this.modelValue) ? this.modelValue : [this.modelValue]
    },
    hasError() {
      return !!(this.errorMessage || this.internalError)
    },
    uploadAreaClasses() {
      return [
        'upload-dropzone',
        {
          'is-drag-over': this.isDragOver,
          'has-files': this.selectedFiles.length > 0,
          'has-error': this.hasError,
          'is-disabled': this.disabled
        }
      ]
    },
    acceptText() {
      if (!this.accept) return ''
      const types = this.accept.split(',').map(type => type.trim())
      return types.join(', ').toUpperCase()
    }
  },
  methods: {
    triggerFileInput() {
      if (!this.disabled) {
        this.$refs.fileInput.click()
      }
    },
    
    handleFileSelect(event) {
      const files = Array.from(event.target.files)
      this.processFiles(files)
      // Clear input to allow selecting the same file again
      event.target.value = ''
    },
    
    handleDragOver(event) {
      if (!this.disabled) {
        this.isDragOver = true
      }
    },
    
    handleDragLeave(event) {
      this.isDragOver = false
    },
    
    handleDrop(event) {
      this.isDragOver = false
      if (this.disabled) return
      
      const files = Array.from(event.dataTransfer.files)
      this.processFiles(files)
    },
    
    processFiles(newFiles) {
      let filesToAdd = newFiles
      
      // Filter files by accept attribute
      if (this.accept) {
        const acceptedTypes = this.accept.split(',').map(type => type.trim())
        filesToAdd = filesToAdd.filter(file => {
          return acceptedTypes.some(type => {
            if (type.startsWith('.')) {
              return file.name.toLowerCase().endsWith(type.toLowerCase())
            }
            return file.type.match(type.replace('*', '.*'))
          })
        })
      }
      
      // Check file size
      if (this.maxSize) {
        filesToAdd = filesToAdd.filter(file => file.size <= this.maxSize)
      }
      
      let updatedFiles
      if (this.multiple) {
        const currentFiles = this.selectedFiles
        const combinedFiles = [...currentFiles, ...filesToAdd]
        
        // Limit number of files
        updatedFiles = combinedFiles.slice(0, this.maxFiles)
      } else {
        updatedFiles = filesToAdd[0] || null
      }
      
      this.updateValue(updatedFiles)
    },
    
    removeFile(index) {
      if (this.multiple) {
        const updatedFiles = this.selectedFiles.filter((_, i) => i !== index)
        this.updateValue(updatedFiles.length > 0 ? updatedFiles : null)
      } else {
        this.updateValue(null)
      }
    },
    
    updateValue(value) {
      this.$emit('update:modelValue', value)
      this.$emit('change', value)
      
      if (this.validateOnChange) {
        this.validateField(value)
      }
    },
    
    validateField(value) {
      if (!this.rules.length) return true
      
      const filesToValidate = value ? (Array.isArray(value) ? value : [value]) : []
      
      for (const rule of this.rules) {
        for (const file of filesToValidate) {
          const result = rule(file)
          if (result !== true) {
            this.internalError = result
            this.$emit('validate', { valid: false, message: result })
            return false
          }
        }
      }
      
      this.internalError = null
      this.$emit('validate', { valid: true, message: null })
      return true
    },
    
    formatFileSize(bytes) {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }
  }
}
</script>

<style scoped>
.base-file-upload {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.upload-label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
}

.upload-label.required::after {
  content: '*';
  color: var(--color-error);
  margin-left: var(--space-1);
}

.tooltip-trigger {
  position: relative;
  display: inline-flex;
  align-items: center;
  cursor: help;
  color: var(--text-tertiary);
}

.tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  background: var(--cardiff-gray-900);
  color: var(--text-inverse);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-xs);
  white-space: nowrap;
  z-index: 1000;
  margin-bottom: var(--space-1);
}

.tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 4px solid transparent;
  border-top-color: var(--cardiff-gray-900);
}

.upload-area {
  position: relative;
}

.file-input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.upload-dropzone {
  border: 2px dashed var(--cardiff-gray-300);
  border-radius: var(--radius-lg);
  padding: var(--space-8);
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
  background: var(--bg-primary);
}

.upload-dropzone:hover:not(.is-disabled) {
  border-color: var(--cardiff-red);
  background: var(--cardiff-gray-50);
}

.upload-dropzone.is-drag-over {
  border-color: var(--cardiff-red);
  background: rgba(216, 32, 39, 0.05);
}

.upload-dropzone.has-error {
  border-color: var(--color-error);
}

.upload-dropzone.is-disabled {
  opacity: 0.6;
  cursor: not-allowed;
  background: var(--cardiff-gray-50);
}

.upload-dropzone.has-files {
  padding: var(--space-4);
  text-align: left;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
  color: var(--text-secondary);
}

.upload-text {
  margin: 0;
  font-size: var(--text-base);
}

.upload-primary {
  color: var(--cardiff-red);
  font-weight: 600;
}

.upload-secondary {
  color: var(--text-tertiary);
}

.upload-hint {
  margin: 0;
  font-size: var(--text-sm);
  color: var(--text-tertiary);
}

.file-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.file-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3);
  background: var(--cardiff-gray-50);
  border-radius: var(--radius-md);
  border: 1px solid var(--cardiff-gray-200);
}

.file-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex: 1;
  min-width: 0;
}

.file-details {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.file-name {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-size {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

.remove-file {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 1.5rem;
  height: 1.5rem;
  border: none;
  background: none;
  color: var(--text-tertiary);
  cursor: pointer;
  border-radius: var(--radius-sm);
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.remove-file:hover {
  background: var(--cardiff-gray-200);
  color: var(--color-error);
}

.add-more-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-3);
  border: 1px dashed var(--cardiff-gray-300);
  background: none;
  color: var(--cardiff-red);
  cursor: pointer;
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 500;
  transition: all 0.2s ease;
}

.add-more-btn:hover {
  border-color: var(--cardiff-red);
  background: rgba(216, 32, 39, 0.05);
}

.upload-feedback {
  min-height: 1.25rem;
}

.error-message {
  color: var(--color-error);
  font-size: var(--text-xs);
  margin: 0;
  line-height: 1.4;
}

.help-text {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  margin: 0;
  line-height: 1.4;
}

/* States */
.base-file-upload.has-error .upload-label {
  color: var(--color-error);
}

.base-file-upload.is-disabled {
  opacity: 0.6;
}

.base-file-upload.is-disabled .upload-label {
  color: var(--text-tertiary);
}

/* Responsive Design */
@media (max-width: 768px) {
  .upload-dropzone {
    padding: var(--space-6);
  }
  
  .upload-dropzone.has-files {
    padding: var(--space-3);
  }
  
  .file-item {
    padding: var(--space-2);
  }
  
  .file-details {
    gap: 0;
  }
}
</style>