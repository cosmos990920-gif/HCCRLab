import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './styles/cardiff-theme.css' // Import our custom theme

// Import API services initialization
import { initializeApiServices } from './api/services/index'

const app = createApp(App)

// Use plugins
app.use(router)
app.use(ElementPlus)

// Initialize application services
async function initializeApp() {
  try {
    // Initialize API services
    await initializeApiServices()
    
    console.log('Application initialized successfully')
  } catch (error) {
    console.error('Application initialization failed:', error)
    // Continue with app mounting even if some services fail
  }
}

// Initialize services and mount the app
initializeApp().finally(() => {
  app.mount('#app')
})
