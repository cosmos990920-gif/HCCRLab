/**
 * Real-time performance monitoring for Enhanced Reservation System
 */

class PerformanceMonitor {
  constructor(options = {}) {
    this.options = {
      enableLogging: options.enableLogging !== false,
      enableReporting: options.enableReporting !== false,
      reportingInterval: options.reportingInterval || 30000, // 30 seconds
      thresholds: {
        fcp: 2000,      // First Contentful Paint
        lcp: 4000,      // Largest Contentful Paint
        fid: 100,       // First Input Delay
        cls: 0.1,       // Cumulative Layout Shift
        ttfb: 600,      // Time to First Byte
        ...options.thresholds
      }
    }
    
    this.metrics = new Map()
    this.observers = new Map()
    this.isSupported = this.checkSupport()
    
    if (this.isSupported) {
      this.init()
    }
  }
  
  checkSupport() {
    return (
      'performance' in window &&
      'PerformanceObserver' in window &&
      'getEntriesByType' in performance
    )
  }
  
  init() {
    this.observeNavigationTiming()
    this.observePaintTiming()
    this.observeLayoutShift()
    this.observeFirstInputDelay()
    this.observeLargestContentfulPaint()
    this.observeResourceTiming()
    this.observeLongTasks()
    
    if (this.options.enableReporting) {
      this.startPeriodicReporting()
    }
    
    // Report on page unload
    window.addEventListener('beforeunload', () => {
      this.reportMetrics('page_unload')
    })
  }
  
  observeNavigationTiming() {
    const navigationEntries = performance.getEntriesByType('navigation')
    if (navigationEntries.length > 0) {
      const nav = navigationEntries[0]
      
      this.recordMetric('ttfb', nav.responseStart - nav.requestStart)
      this.recordMetric('domContentLoaded', nav.domContentLoadedEventEnd - nav.navigationStart)
      this.recordMetric('loadComplete', nav.loadEventEnd - nav.navigationStart)
      this.recordMetric('domInteractive', nav.domInteractive - nav.navigationStart)
    }
  }
  
  observePaintTiming() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.name === 'first-contentful-paint') {
          this.recordMetric('fcp', entry.startTime)
        } else if (entry.name === 'first-paint') {
          this.recordMetric('fp', entry.startTime)
        }
      }
    })
    
    observer.observe({ entryTypes: ['paint'] })
    this.observers.set('paint', observer)
  }
  
  observeLayoutShift() {
    let clsValue = 0
    let sessionValue = 0
    let sessionEntries = []
    
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) {
          const firstSessionEntry = sessionEntries[0]
          const lastSessionEntry = sessionEntries[sessionEntries.length - 1]
          
          if (sessionValue && 
              entry.startTime - lastSessionEntry.startTime < 1000 &&
              entry.startTime - firstSessionEntry.startTime < 5000) {
            sessionValue += entry.value
            sessionEntries.push(entry)
          } else {
            sessionValue = entry.value
            sessionEntries = [entry]
          }
          
          if (sessionValue > clsValue) {
            clsValue = sessionValue
            this.recordMetric('cls', clsValue)
          }
        }
      }
    })
    
    observer.observe({ entryTypes: ['layout-shift'] })
    this.observers.set('layout-shift', observer)
  }
  
  observeFirstInputDelay() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.name === 'first-input') {
          const fid = entry.processingStart - entry.startTime
          this.recordMetric('fid', fid)
        }
      }
    })
    
    observer.observe({ entryTypes: ['first-input'] })
    this.observers.set('first-input', observer)
  }
  
  observeLargestContentfulPaint() {
    const observer = new PerformanceObserver((list) => {
      const entries = list.getEntries()
      const lastEntry = entries[entries.length - 1]
      this.recordMetric('lcp', lastEntry.startTime)
    })
    
    observer.observe({ entryTypes: ['largest-contentful-paint'] })
    this.observers.set('largest-contentful-paint', observer)
  }
  
  observeResourceTiming() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        // Track slow resources
        const duration = entry.responseEnd - entry.startTime
        if (duration > 1000) { // Resources taking more than 1 second
          this.recordMetric('slowResource', {
            name: entry.name,
            duration: duration,
            size: entry.transferSize,
            type: this.getResourceType(entry.name)
          })
        }
        
        // Track failed resources
        if (entry.responseStatus >= 400) {
          this.recordMetric('failedResource', {
            name: entry.name,
            status: entry.responseStatus,
            type: this.getResourceType(entry.name)
          })
        }
      }
    })
    
    observer.observe({ entryTypes: ['resource'] })
    this.observers.set('resource', observer)
  }
  
  observeLongTasks() {
    if ('PerformanceObserver' in window) {
      const observer = new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          this.recordMetric('longTask', {
            duration: entry.duration,
            startTime: entry.startTime,
            attribution: entry.attribution
          })
        }
      })
      
      observer.observe({ entryTypes: ['longtask'] })
      this.observers.set('longtask', observer)
    }
  }
  
  recordMetric(name, value) {
    const timestamp = performance.now()
    
    if (!this.metrics.has(name)) {
      this.metrics.set(name, [])
    }
    
    this.metrics.get(name).push({
      value,
      timestamp,
      url: window.location.pathname
    })
    
    if (this.options.enableLogging) {
      this.logMetric(name, value)
    }
    
    // Check thresholds
    this.checkThreshold(name, value)
  }
  
  logMetric(name, value) {
    const threshold = this.options.thresholds[name]
    const status = threshold && (typeof value === 'number') && value > threshold ? '⚠️' : '✅'
    
    console.log(`${status} Performance [${name}]:`, value)
  }
  
  checkThreshold(name, value) {
    const threshold = this.options.thresholds[name]
    
    if (threshold && typeof value === 'number' && value > threshold) {
      this.reportThresholdViolation(name, value, threshold)
    }
  }
  
  reportThresholdViolation(metric, value, threshold) {
    const violation = {
      metric,
      value,
      threshold,
      url: window.location.pathname,
      timestamp: Date.now(),
      userAgent: navigator.userAgent
    }
    
    // Send to analytics or monitoring service
    this.sendToAnalytics('performance_threshold_violation', violation)
    
    if (this.options.enableLogging) {
      console.warn(`🚨 Performance threshold violation:`, violation)
    }
  }
  
  getResourceType(url) {
    if (url.includes('.js')) return 'script'
    if (url.includes('.css')) return 'stylesheet'
    if (url.match(/\.(jpg|jpeg|png|gif|webp|svg)$/)) return 'image'
    if (url.includes('/api/')) return 'api'
    return 'other'
  }
  
  startPeriodicReporting() {
    setInterval(() => {
      this.reportMetrics('periodic')
    }, this.options.reportingInterval)
  }
  
  reportMetrics(trigger = 'manual') {
    const report = this.generateReport()
    
    if (this.options.enableReporting) {
      this.sendToAnalytics('performance_report', {
        ...report,
        trigger,
        timestamp: Date.now()
      })
    }
    
    return report
  }
  
  generateReport() {
    const report = {
      url: window.location.pathname,
      metrics: {},
      violations: [],
      summary: {}
    }
    
    // Process metrics
    for (const [name, entries] of this.metrics.entries()) {
      if (entries.length === 0) continue
      
      const values = entries
        .filter(entry => typeof entry.value === 'number')
        .map(entry => entry.value)
      
      if (values.length > 0) {
        report.metrics[name] = {
          latest: values[values.length - 1],
          average: values.reduce((a, b) => a + b, 0) / values.length,
          min: Math.min(...values),
          max: Math.max(...values),
          count: values.length
        }
        
        // Check for violations
        const threshold = this.options.thresholds[name]
        if (threshold && report.metrics[name].latest > threshold) {
          report.violations.push({
            metric: name,
            value: report.metrics[name].latest,
            threshold
          })
        }
      }
    }
    
    // Generate summary
    report.summary = {
      totalViolations: report.violations.length,
      performanceScore: this.calculatePerformanceScore(report.metrics),
      recommendations: this.generateRecommendations(report.metrics, report.violations)
    }
    
    return report
  }
  
  calculatePerformanceScore(metrics) {
    const weights = {
      fcp: 0.15,
      lcp: 0.25,
      fid: 0.25,
      cls: 0.25,
      ttfb: 0.10
    }
    
    let score = 100
    let totalWeight = 0
    
    for (const [metric, weight] of Object.entries(weights)) {
      if (metrics[metric]) {
        const value = metrics[metric].latest
        const threshold = this.options.thresholds[metric]
        
        if (threshold && value > threshold) {
          const penalty = Math.min(50, (value / threshold - 1) * 30)
          score -= penalty * weight
        }
        
        totalWeight += weight
      }
    }
    
    return Math.max(0, Math.round(score))
  }
  
  generateRecommendations(metrics, violations) {
    const recommendations = []
    
    violations.forEach(violation => {
      switch (violation.metric) {
        case 'fcp':
          recommendations.push('Optimize critical rendering path and reduce render-blocking resources')
          break
        case 'lcp':
          recommendations.push('Optimize largest contentful element loading (images, text blocks)')
          break
        case 'fid':
          recommendations.push('Reduce JavaScript execution time and optimize event handlers')
          break
        case 'cls':
          recommendations.push('Ensure proper sizing for images and ads, avoid dynamic content insertion')
          break
        case 'ttfb':
          recommendations.push('Optimize server response time and consider CDN usage')
          break
      }
    })
    
    // Check for long tasks
    if (metrics.longTask && metrics.longTask.count > 0) {
      recommendations.push('Break up long-running JavaScript tasks to improve responsiveness')
    }
    
    // Check for slow resources
    if (metrics.slowResource && metrics.slowResource.count > 0) {
      recommendations.push('Optimize slow-loading resources (compress images, minify assets)')
    }
    
    return [...new Set(recommendations)] // Remove duplicates
  }
  
  sendToAnalytics(eventName, data) {
    // Send to your analytics service
    // This is a placeholder - implement based on your analytics provider
    
    if (window.gtag) {
      window.gtag('event', eventName, {
        custom_parameter: JSON.stringify(data)
      })
    }
    
    // Or send to custom endpoint
    if (navigator.sendBeacon) {
      const payload = JSON.stringify({
        event: eventName,
        data,
        timestamp: Date.now()
      })
      
      navigator.sendBeacon('/api/analytics/performance', payload)
    }
  }
  
  // Public API methods
  getMetrics() {
    return this.generateReport()
  }
  
  getMetric(name) {
    const entries = this.metrics.get(name)
    if (!entries || entries.length === 0) return null
    
    return entries[entries.length - 1].value
  }
  
  clearMetrics() {
    this.metrics.clear()
  }
  
  destroy() {
    // Clean up observers
    for (const observer of this.observers.values()) {
      observer.disconnect()
    }
    this.observers.clear()
    this.metrics.clear()
  }
  
  // Utility methods for manual timing
  startTiming(name) {
    performance.mark(`${name}-start`)
  }
  
  endTiming(name) {
    performance.mark(`${name}-end`)
    performance.measure(name, `${name}-start`, `${name}-end`)
    
    const measure = performance.getEntriesByName(name, 'measure')[0]
    if (measure) {
      this.recordMetric(`custom_${name}`, measure.duration)
    }
  }
  
  // Component-specific timing helpers
  timeComponentRender(componentName, renderFunction) {
    this.startTiming(`component_${componentName}`)
    const result = renderFunction()
    this.endTiming(`component_${componentName}`)
    return result
  }
  
  timeAPICall(apiName, apiCall) {
    this.startTiming(`api_${apiName}`)
    
    if (apiCall instanceof Promise) {
      return apiCall.finally(() => {
        this.endTiming(`api_${apiName}`)
      })
    } else {
      const result = apiCall()
      this.endTiming(`api_${apiName}`)
      return result
    }
  }
}

// Vue plugin for easy integration
const PerformanceMonitorPlugin = {
  install(app, options = {}) {
    const monitor = new PerformanceMonitor(options)
    
    app.config.globalProperties.$performance = monitor
    app.provide('performance', monitor)
    
    // Add global mixin for component timing
    app.mixin({
      beforeCreate() {
        if (this.$options.name) {
          monitor.startTiming(`component_${this.$options.name}_create`)
        }
      },
      created() {
        if (this.$options.name) {
          monitor.endTiming(`component_${this.$options.name}_create`)
        }
      },
      beforeMount() {
        if (this.$options.name) {
          monitor.startTiming(`component_${this.$options.name}_mount`)
        }
      },
      mounted() {
        if (this.$options.name) {
          monitor.endTiming(`component_${this.$options.name}_mount`)
        }
      }
    })
  }
}

// Export for use
export { PerformanceMonitor, PerformanceMonitorPlugin }

// Auto-initialize if in browser environment
if (typeof window !== 'undefined' && !window.performanceMonitor) {
  window.performanceMonitor = new PerformanceMonitor({
    enableLogging: process.env.NODE_ENV === 'development'
  })
}