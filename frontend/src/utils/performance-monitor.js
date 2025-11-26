/**
 * 前端性能监控工具
 * 用于检测和记录慢速 API 请求
 */

class PerformanceMonitor {
  constructor() {
    this.slowRequestThreshold = 2000 // 2秒
    this.requests = []
    this.maxRecords = 50
  }

  /**
   * 记录 API 请求性能
   */
  recordRequest(url, duration, queryCount = 0) {
    const record = {
      url,
      duration,
      queryCount,
      timestamp: new Date().toISOString(),
      isSlow: duration > this.slowRequestThreshold
    }

    this.requests.unshift(record)
    
    // 保持记录数量在限制内
    if (this.requests.length > this.maxRecords) {
      this.requests = this.requests.slice(0, this.maxRecords)
    }

    // 如果是慢请求，在控制台警告
    if (record.isSlow) {
      console.warn(
        `⚠️ Slow API Request Detected:\n` +
        `URL: ${url}\n` +
        `Duration: ${duration}ms\n` +
        `Query Count: ${queryCount || 'N/A'}`
      )
    }

    return record
  }

  /**
   * 获取慢请求列表
   */
  getSlowRequests() {
    return this.requests.filter(r => r.isSlow)
  }

  /**
   * 获取所有请求记录
   */
  getAllRequests() {
    return this.requests
  }

  /**
   * 获取性能统计
   */
  getStatistics() {
    if (this.requests.length === 0) {
      return {
        totalRequests: 0,
        slowRequests: 0,
        averageDuration: 0,
        maxDuration: 0,
        minDuration: 0
      }
    }

    const durations = this.requests.map(r => r.duration)
    const slowRequests = this.requests.filter(r => r.isSlow)

    return {
      totalRequests: this.requests.length,
      slowRequests: slowRequests.length,
      slowRequestPercentage: ((slowRequests.length / this.requests.length) * 100).toFixed(2),
      averageDuration: (durations.reduce((a, b) => a + b, 0) / durations.length).toFixed(2),
      maxDuration: Math.max(...durations),
      minDuration: Math.min(...durations)
    }
  }

  /**
   * 清除所有记录
   */
  clear() {
    this.requests = []
  }

  /**
   * 打印性能报告
   */
  printReport() {
    const stats = this.getStatistics()
    console.group('📊 Performance Report')
    console.log(`Total Requests: ${stats.totalRequests}`)
    console.log(`Slow Requests: ${stats.slowRequests} (${stats.slowRequestPercentage}%)`)
    console.log(`Average Duration: ${stats.averageDuration}ms`)
    console.log(`Max Duration: ${stats.maxDuration}ms`)
    console.log(`Min Duration: ${stats.minDuration}ms`)
    
    if (this.getSlowRequests().length > 0) {
      console.group('🐌 Slow Requests')
      this.getSlowRequests().forEach((req, index) => {
        console.log(`${index + 1}. ${req.url} - ${req.duration}ms`)
      })
      console.groupEnd()
    }
    
    console.groupEnd()
  }
}

// 创建全局实例
const performanceMonitor = new PerformanceMonitor()

// 在开发环境下暴露到 window 对象
if (process.env.NODE_ENV === 'development') {
  window.performanceMonitor = performanceMonitor
}

export default performanceMonitor
