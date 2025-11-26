<template>
  <main :class="mainClasses">
    <div class="main-container">
      <slot />
    </div>
  </main>
</template>

<script>
export default {
  name: 'AppMain',
  props: {
    showSidebar: {
      type: Boolean,
      default: false
    },
    sidebarCollapsed: {
      type: Boolean,
      default: false
    }
  },
  computed: {
    mainClasses() {
      return [
        'app-main',
        {
          'main-with-sidebar': this.showSidebar,
          'main-sidebar-collapsed': this.showSidebar && this.sidebarCollapsed
        }
      ]
    }
  }
}
</script>

<style scoped>
.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0; /* Important for flex child to shrink */
  background: #f8f9fa;
  transition: margin-left 0.3s ease;
}

.main-container {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

/* Sidebar adjustments */
.main-with-sidebar {
  margin-left: 0;
}

.main-sidebar-collapsed {
  margin-left: 0;
}

/* Responsive design */
@media (max-width: 1024px) {
  .main-with-sidebar {
    margin-left: 0;
  }
}

@media (max-width: 768px) {
  .main-container {
    padding: 1rem;
  }
}

@media (max-width: 480px) {
  .main-container {
    padding: 0.75rem;
  }
}

/* Content area styling */
.main-container > * {
  width: 100%;
}

/* Ensure proper spacing for page content */
.main-container > :first-child {
  margin-top: 0;
}

.main-container > :last-child {
  margin-bottom: 0;
}

/* Loading and error states */
.main-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  color: #6b7280;
}

.main-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  color: #ef4444;
  text-align: center;
}

/* Smooth transitions */
.app-main * {
  transition: margin 0.3s ease, padding 0.3s ease;
}

/* Print styles */
@media print {
  .app-main {
    margin-left: 0 !important;
    background: white;
  }
  
  .main-container {
    padding: 0;
    max-width: none;
  }
}
</style>