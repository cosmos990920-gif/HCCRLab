<template>
  <div id="app">
    <!-- Skip Links for Accessibility -->
    <div class="skip-links">
      <a href="#main-content" class="skip-link" @click="skipToMain">
        Skip to main content
      </a>
      <a href="#main-navigation" class="skip-link" @click="skipToNavigation">
        Skip to navigation
      </a>
    </div>

    <AppHeader />
    
    <div class="app-layout">
      <main id="main-content" role="main" tabindex="-1">
        <router-view />
      </main>
    </div>
    
    <!-- Live Region for Announcements -->
    <div id="announcements" aria-live="polite" aria-atomic="true" class="sr-only"></div>
    <div id="urgent-announcements" aria-live="assertive" aria-atomic="true" class="sr-only"></div>
  </div>
</template>

<script>
import { ref } from 'vue'
import AppHeader from './components/layout/AppHeader.vue'

export default {
  name: 'App',
  components: {
    AppHeader
  },
  setup() {
    const skipToMain = () => {
      const mainContent = document.querySelector('#main-content')
      if (mainContent) {
        mainContent.focus()
        mainContent.scrollIntoView()
      }
    }

    const skipToNavigation = () => {
      const navigation = document.querySelector('#main-navigation')
      if (navigation) {
        navigation.focus()
        navigation.scrollIntoView()
      }
    }

    return {
      skipToMain,
      skipToNavigation
    }
  }
}
</script>

<style>
* {
  box-sizing: border-box;
}

#app {
  font-family: var(--font-family-base);
  color: var(--text-primary);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-layout {
  display: flex;
  flex: 1;
  position: relative;
  width: 100%;
}

main {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

/* Global styles */
body {
  margin: 0;
  padding: 0;
  background: #f8f9fa;
}

/* Scrollbar styling */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* Focus styles for accessibility */
*:focus {
  outline: 2px solid var(--cardiff-red);
  outline-offset: 2px;
}

/* Skip Links for Accessibility */
.skip-links {
  position: absolute;
  top: -100px;
  left: 0;
  z-index: 9999;
}

.skip-link {
  position: absolute;
  top: 0;
  left: 0;
  background: var(--cardiff-red);
  color: white;
  padding: 0.5rem 1rem;
  text-decoration: none;
  font-weight: 600;
  border-radius: 0 0 4px 0;
  transform: translateY(-100%);
  transition: transform 0.3s ease;
}

.skip-link:focus {
  transform: translateY(0);
  outline: 2px solid white;
  outline-offset: 2px;
}

.skip-link:hover {
  background: var(--cardiff-red-dark);
}

/* Utility classes */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.text-center {
  text-align: center;
}

.text-left {
  text-align: left;
}

.text-right {
  text-align: right;
}

.mb-0 { margin-bottom: 0; }
.mb-1 { margin-bottom: 0.25rem; }
.mb-2 { margin-bottom: 0.5rem; }
.mb-3 { margin-bottom: 1rem; }
.mb-4 { margin-bottom: 1.5rem; }
.mb-5 { margin-bottom: 2rem; }

.mt-0 { margin-top: 0; }
.mt-1 { margin-top: 0.25rem; }
.mt-2 { margin-top: 0.5rem; }
.mt-3 { margin-top: 1rem; }
.mt-4 { margin-top: 1.5rem; }
.mt-5 { margin-top: 2rem; }

.p-0 { padding: 0; }
.p-1 { padding: 0.25rem; }
.p-2 { padding: 0.5rem; }
.p-3 { padding: 1rem; }
.p-4 { padding: 1.5rem; }
.p-5 { padding: 2rem; }

/* Preferences Dialog Styling */
.preferences-dialog {
  border-radius: var(--radius-lg);
}

.preferences-dialog .el-dialog__header {
  background: var(--bg-primary);
  border-bottom: 1px solid var(--cardiff-gray-200);
  padding: var(--space-6);
}

.preferences-dialog .el-dialog__body {
  padding: 0;
}

/* Animation Classes */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease;
}

.slide-enter-from {
  transform: translateX(-100%);
}

.slide-leave-to {
  transform: translateX(100%);
}

/* Micro-interactions */
.interactive {
  transition: all 0.2s ease;
  cursor: pointer;
}

.interactive:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.interactive:active {
  transform: translateY(0);
  box-shadow: var(--shadow-sm);
}

/* Ripple effect container */
.ripple-container {
  position: relative;
  overflow: hidden;
}

/* Loading states */
.loading-shimmer {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
  .fade-enter-active,
  .fade-leave-active,
  .slide-enter-active,
  .slide-leave-active,
  .interactive,
  .loading-shimmer {
    transition: none !important;
    animation: none !important;
  }
  
  .interactive:hover {
    transform: none !important;
  }
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .preferences-dialog .el-dialog__header {
    border-bottom-width: 2px;
    border-bottom-color: var(--text-primary);
  }
  
  .interactive {
    border: 2px solid transparent;
  }
  
  .interactive:hover,
  .interactive:focus {
    border-color: var(--cardiff-red);
  }
}

/* Print styles */
@media print {
  .skip-links,
  .preferences-dialog,
  .el-dialog__wrapper {
    display: none !important;
  }
}
</style>
