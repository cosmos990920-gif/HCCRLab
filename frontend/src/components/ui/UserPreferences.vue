<template>
  <div class="user-preferences">
    <el-card class="preferences-card">
      <template #header>
        <div class="card-header">
          <h3>
            <BaseIcon name="settings" />
            User Preferences
          </h3>
          <p class="subtitle">Customize your experience</p>
        </div>
      </template>

      <div class="preferences-content">
        <!-- Appearance Section -->
        <div class="preference-section">
          <h4 class="section-title">
            <BaseIcon name="palette" />
            Appearance
          </h4>
          
          <div class="preference-group">
            <label class="preference-label">Theme</label>
            <el-radio-group v-model="theme" class="theme-options">
              <el-radio-button
                v-for="option in themeOptions"
                :key="option.value"
                :label="option.value"
                class="theme-option"
              >
                <span class="theme-icon">{{ option.icon }}</span>
                {{ option.label }}
              </el-radio-button>
            </el-radio-group>
          </div>

          <div class="preference-group">
            <label class="preference-label">Font Size</label>
            <el-select v-model="fontSize" class="font-size-select">
              <el-option
                v-for="option in fontSizeOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              >
                <span :style="{ fontSize: option.size }">{{ option.label }}</span>
              </el-option>
            </el-select>
          </div>

          <div class="preference-group">
            <el-switch
              v-model="compactMode"
              class="preference-switch"
              active-text="Compact Mode"
              inactive-text="Standard Mode"
            />
            <p class="preference-description">
              Reduce spacing and padding for a more compact interface
            </p>
          </div>
        </div>

        <!-- Language Section -->
        <div class="preference-section">
          <h4 class="section-title">
            <BaseIcon name="language" />
            Language & Region
          </h4>
          
          <div class="preference-group">
            <label class="preference-label">Language</label>
            <el-select v-model="language" class="language-select">
              <el-option
                v-for="option in languageOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              >
                <span class="language-flag">{{ option.flag }}</span>
                {{ option.label }}
              </el-option>
            </el-select>
          </div>
        </div>

        <!-- Accessibility Section -->
        <div class="preference-section">
          <h4 class="section-title">
            <BaseIcon name="accessibility" />
            Accessibility
          </h4>
          
          <div class="preference-group">
            <el-switch
              v-model="reducedMotion"
              class="preference-switch"
              active-text="Reduce Motion"
              inactive-text="Normal Motion"
            />
            <p class="preference-description">
              Minimize animations and transitions for better accessibility
            </p>
          </div>

          <div class="preference-group">
            <el-switch
              v-model="highContrast"
              class="preference-switch"
              active-text="High Contrast"
              inactive-text="Normal Contrast"
            />
            <p class="preference-description">
              Increase contrast for better visibility
            </p>
          </div>
        </div>

        <!-- Notifications Section -->
        <div class="preference-section">
          <h4 class="section-title">
            <BaseIcon name="bell" />
            Notifications
          </h4>
          
          <div class="preference-group">
            <el-switch
              v-model="notifications.desktop"
              class="preference-switch"
              active-text="Desktop Notifications"
              inactive-text="No Desktop Notifications"
            />
            <p class="preference-description">
              Show browser notifications for important updates
            </p>
          </div>

          <div class="preference-group">
            <el-switch
              v-model="notifications.email"
              class="preference-switch"
              active-text="Email Notifications"
              inactive-text="No Email Notifications"
            />
            <p class="preference-description">
              Receive email notifications for reservation updates
            </p>
          </div>

          <div class="preference-group">
            <el-switch
              v-model="notifications.reservationReminders"
              class="preference-switch"
              active-text="Reservation Reminders"
              inactive-text="No Reminders"
            />
            <p class="preference-description">
              Get reminded about upcoming reservations
            </p>
          </div>

          <div class="preference-group">
            <el-switch
              v-model="notifications.systemUpdates"
              class="preference-switch"
              active-text="System Updates"
              inactive-text="No System Updates"
            />
            <p class="preference-description">
              Receive notifications about system maintenance and updates
            </p>
          </div>
        </div>

        <!-- Data & Privacy Section -->
        <div class="preference-section">
          <h4 class="section-title">
            <BaseIcon name="shield" />
            Data & Privacy
          </h4>
          
          <div class="preference-group">
            <el-switch
              v-model="autoSave"
              class="preference-switch"
              active-text="Auto-save Forms"
              inactive-text="Manual Save Only"
            />
            <p class="preference-description">
              Automatically save form data as you type
            </p>
          </div>
        </div>

        <!-- Actions -->
        <div class="preference-actions">
          <el-button @click="handleExport" type="default">
            <BaseIcon name="download" />
            Export Settings
          </el-button>
          
          <el-button @click="handleImport" type="default">
            <BaseIcon name="upload" />
            Import Settings
          </el-button>
          
          <el-button @click="handleReset" type="danger" plain>
            <BaseIcon name="refresh" />
            Reset to Defaults
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- Import Dialog -->
    <el-dialog
      v-model="showImportDialog"
      title="Import Settings"
      width="500px"
    >
      <div class="import-content">
        <p>Paste your exported settings JSON below:</p>
        <el-input
          v-model="importData"
          type="textarea"
          :rows="8"
          placeholder="Paste your settings JSON here..."
        />
      </div>
      
      <template #footer>
        <el-button @click="showImportDialog = false">Cancel</el-button>
        <el-button type="primary" @click="confirmImport">Import</el-button>
      </template>
    </el-dialog>

    <!-- Hidden file input for import -->
    <input
      ref="fileInput"
      type="file"
      accept=".json"
      style="display: none"
      @change="handleFileImport"
    />
  </div>
</template>

<script>
import { ref } from 'vue'
import { useUserPreferences } from '@/composables/useUserPreferences'
import { useToast } from '@/composables/useToast'
import BaseIcon from './BaseIcon.vue'

export default {
  name: 'UserPreferences',
  components: {
    BaseIcon
  },
  setup() {
    const { showToast } = useToast()
    const {
      theme,
      language,
      reducedMotion,
      highContrast,
      fontSize,
      compactMode,
      autoSave,
      notifications,
      themeOptions,
      languageOptions,
      fontSizeOptions,
      resetPreferences,
      exportPreferences,
      importPreferences
    } = useUserPreferences()

    const showImportDialog = ref(false)
    const importData = ref('')
    const fileInput = ref(null)

    const handleExport = () => {
      try {
        const preferences = exportPreferences()
        const dataStr = JSON.stringify(preferences, null, 2)
        const dataBlob = new Blob([dataStr], { type: 'application/json' })
        
        const link = document.createElement('a')
        link.href = URL.createObjectURL(dataBlob)
        link.download = `user-preferences-${new Date().toISOString().split('T')[0]}.json`
        link.click()
        
        showToast('Settings exported successfully', 'success')
      } catch (error) {
        console.error('Export failed:', error)
        showToast('Failed to export settings', 'error')
      }
    }

    const handleImport = () => {
      showImportDialog.value = true
      importData.value = ''
    }

    const confirmImport = () => {
      try {
        const preferences = JSON.parse(importData.value)
        const success = importPreferences(preferences)
        
        if (success) {
          showToast('Settings imported successfully', 'success')
          showImportDialog.value = false
        } else {
          showToast('Failed to import settings - invalid format', 'error')
        }
      } catch (error) {
        console.error('Import failed:', error)
        showToast('Failed to import settings - invalid JSON', 'error')
      }
    }

    const handleFileImport = (event) => {
      const file = event.target.files[0]
      if (!file) return

      const reader = new FileReader()
      reader.onload = (e) => {
        try {
          const preferences = JSON.parse(e.target.result)
          const success = importPreferences(preferences)
          
          if (success) {
            showToast('Settings imported successfully', 'success')
          } else {
            showToast('Failed to import settings - invalid format', 'error')
          }
        } catch (error) {
          console.error('File import failed:', error)
          showToast('Failed to import settings - invalid file', 'error')
        }
      }
      reader.readAsText(file)
    }

    const handleReset = () => {
      ElMessageBox.confirm(
        'This will reset all your preferences to default values. This action cannot be undone.',
        'Reset Preferences',
        {
          confirmButtonText: 'Reset',
          cancelButtonText: 'Cancel',
          type: 'warning'
        }
      ).then(() => {
        resetPreferences()
        showToast('Preferences reset to defaults', 'success')
      }).catch(() => {
        // User cancelled
      })
    }

    return {
      // Preferences
      theme,
      language,
      reducedMotion,
      highContrast,
      fontSize,
      compactMode,
      autoSave,
      notifications,
      
      // Options
      themeOptions,
      languageOptions,
      fontSizeOptions,
      
      // Dialog state
      showImportDialog,
      importData,
      fileInput,
      
      // Methods
      handleExport,
      handleImport,
      confirmImport,
      handleFileImport,
      handleReset
    }
  }
}
</script>

<style scoped>
.user-preferences {
  max-width: 800px;
  margin: 0 auto;
}

.preferences-card {
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.card-header {
  text-align: center;
}

.card-header h3 {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  margin: 0;
  color: var(--text-primary);
  font-size: var(--text-2xl);
}

.subtitle {
  margin: var(--space-2) 0 0 0;
  color: var(--text-secondary);
  font-size: var(--text-sm);
}

.preferences-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-8);
}

.preference-section {
  border-bottom: 1px solid var(--cardiff-gray-200);
  padding-bottom: var(--space-6);
}

.preference-section:last-of-type {
  border-bottom: none;
  padding-bottom: 0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin: 0 0 var(--space-4) 0;
  color: var(--text-primary);
  font-size: var(--text-lg);
  font-weight: 600;
}

.preference-group {
  margin-bottom: var(--space-4);
}

.preference-group:last-child {
  margin-bottom: 0;
}

.preference-label {
  display: block;
  margin-bottom: var(--space-2);
  color: var(--text-primary);
  font-weight: 500;
  font-size: var(--text-sm);
}

.preference-description {
  margin: var(--space-1) 0 0 0;
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  line-height: 1.4;
}

.theme-options {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.theme-option {
  display: flex;
  align-items: center;
  gap: var(--space-1);
}

.theme-icon {
  font-size: var(--text-base);
}

.font-size-select,
.language-select {
  width: 200px;
}

.language-flag {
  margin-right: var(--space-2);
}

.preference-switch {
  margin-bottom: var(--space-1);
}

.preference-actions {
  display: flex;
  gap: var(--space-3);
  justify-content: center;
  padding-top: var(--space-6);
  border-top: 1px solid var(--cardiff-gray-200);
  flex-wrap: wrap;
}

.import-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.import-content p {
  margin: 0;
  color: var(--text-secondary);
}

/* Responsive Design */
@media (max-width: 768px) {
  .user-preferences {
    margin: 0 var(--space-2);
  }
  
  .theme-options {
    flex-direction: column;
  }
  
  .font-size-select,
  .language-select {
    width: 100%;
  }
  
  .preference-actions {
    flex-direction: column;
    align-items: stretch;
  }
  
  .preference-actions .el-button {
    width: 100%;
  }
}

/* High Contrast Mode */
.high-contrast .preferences-card {
  border: 2px solid var(--text-primary);
}

.high-contrast .preference-section {
  border-bottom-color: var(--text-primary);
}

.high-contrast .preference-actions {
  border-top-color: var(--text-primary);
}

/* Compact Mode */
.compact-mode .preferences-content {
  gap: var(--space-4);
}

.compact-mode .preference-section {
  padding-bottom: var(--space-3);
}

.compact-mode .section-title {
  margin-bottom: var(--space-2);
}

.compact-mode .preference-group {
  margin-bottom: var(--space-2);
}

.compact-mode .preference-actions {
  padding-top: var(--space-3);
}

/* Reduced Motion */
.reduce-motion * {
  transition: none !important;
  animation: none !important;
}
</style>