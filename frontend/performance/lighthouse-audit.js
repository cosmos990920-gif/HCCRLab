#!/usr/bin/env node
/**
 * Lighthouse performance audit for Enhanced Reservation System
 */

const lighthouse = require('lighthouse')
const chromeLauncher = require('chrome-launcher')
const fs = require('fs')
const path = require('path')

// Configuration for different page types
const auditConfigs = [
  {
    name: 'Homepage',
    url: 'http://localhost:8080/',
    thresholds: {
      performance: 90,
      accessibility: 95,
      'best-practices': 90,
      seo: 85
    }
  },
  {
    name: 'Device Browser',
    url: 'http://localhost:8080/devices',
    thresholds: {
      performance: 85,
      accessibility: 95,
      'best-practices': 90,
      seo: 80
    }
  },
  {
    name: 'Enhanced Reservation Flow',
    url: 'http://localhost:8080/reservations/enhanced',
    thresholds: {
      performance: 80,
      accessibility: 95,
      'best-practices': 90,
      seo: 75
    }
  },
  {
    name: 'Computer Rentals',
    url: 'http://localhost:8080/computer-rentals',
    thresholds: {
      performance: 85,
      accessibility: 95,
      'best-practices': 90,
      seo: 80
    }
  },
  {
    name: 'Admin Dashboard',
    url: 'http://localhost:8080/admin/dashboard',
    thresholds: {
      performance: 75,
      accessibility: 95,
      'best-practices': 90,
      seo: 70
    }
  }
]

// Lighthouse configuration
const lighthouseConfig = {
  extends: 'lighthouse:default',
  settings: {
    onlyAudits: [
      'first-contentful-paint',
      'largest-contentful-paint',
      'first-meaningful-paint',
      'speed-index',
      'interactive',
      'cumulative-layout-shift',
      'total-blocking-time',
      'accessibility',
      'best-practices',
      'seo'
    ],
    emulatedFormFactor: 'desktop',
    throttling: {
      rttMs: 40,
      throughputKbps: 10240,
      cpuSlowdownMultiplier: 1,
      requestLatencyMs: 0,
      downloadThroughputKbps: 0,
      uploadThroughputKbps: 0
    },
    screenEmulation: {
      mobile: false,
      width: 1350,
      height: 940,
      deviceScaleFactor: 1,
      disabled: false
    }
  }
}

async function runLighthouseAudit(config) {
  console.log(`🔍 Auditing: ${config.name}`)
  console.log(`   URL: ${config.url}`)
  
  const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless'] })
  
  try {
    const runnerResult = await lighthouse(config.url, {
      port: chrome.port,
      ...lighthouseConfig
    })
    
    const report = runnerResult.lhr
    
    // Extract key metrics
    const metrics = {
      performance: Math.round(report.categories.performance.score * 100),
      accessibility: Math.round(report.categories.accessibility.score * 100),
      bestPractices: Math.round(report.categories['best-practices'].score * 100),
      seo: Math.round(report.categories.seo.score * 100),
      firstContentfulPaint: report.audits['first-contentful-paint'].numericValue,
      largestContentfulPaint: report.audits['largest-contentful-paint'].numericValue,
      speedIndex: report.audits['speed-index'].numericValue,
      interactive: report.audits['interactive'].numericValue,
      cumulativeLayoutShift: report.audits['cumulative-layout-shift'].numericValue,
      totalBlockingTime: report.audits['total-blocking-time'].numericValue
    }
    
    // Check thresholds
    const results = {
      name: config.name,
      url: config.url,
      metrics,
      passed: true,
      issues: []
    }
    
    // Check each threshold
    Object.entries(config.thresholds).forEach(([key, threshold]) => {
      const actualValue = key === 'best-practices' ? metrics.bestPractices : metrics[key]
      if (actualValue < threshold) {
        results.passed = false
        results.issues.push({
          metric: key,
          expected: threshold,
          actual: actualValue,
          difference: threshold - actualValue
        })
      }
    })
    
    // Performance budget checks
    const performanceIssues = []
    
    if (metrics.firstContentfulPaint > 2000) {
      performanceIssues.push(`First Contentful Paint: ${Math.round(metrics.firstContentfulPaint)}ms (should be < 2000ms)`)
    }
    
    if (metrics.largestContentfulPaint > 4000) {
      performanceIssues.push(`Largest Contentful Paint: ${Math.round(metrics.largestContentfulPaint)}ms (should be < 4000ms)`)
    }
    
    if (metrics.interactive > 5000) {
      performanceIssues.push(`Time to Interactive: ${Math.round(metrics.interactive)}ms (should be < 5000ms)`)
    }
    
    if (metrics.cumulativeLayoutShift > 0.1) {
      performanceIssues.push(`Cumulative Layout Shift: ${metrics.cumulativeLayoutShift.toFixed(3)} (should be < 0.1)`)
    }
    
    if (metrics.totalBlockingTime > 300) {
      performanceIssues.push(`Total Blocking Time: ${Math.round(metrics.totalBlockingTime)}ms (should be < 300ms)`)
    }
    
    if (performanceIssues.length > 0) {
      results.performanceIssues = performanceIssues
    }
    
    return results
    
  } finally {
    await chrome.kill()
  }
}

async function generateReport(results) {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
  const reportDir = path.join(__dirname, 'reports')
  
  // Ensure reports directory exists
  if (!fs.existsSync(reportDir)) {
    fs.mkdirSync(reportDir, { recursive: true })
  }
  
  // Generate HTML report
  const htmlReport = generateHTMLReport(results, timestamp)
  const htmlPath = path.join(reportDir, `lighthouse-report-${timestamp}.html`)
  fs.writeFileSync(htmlPath, htmlReport)
  
  // Generate JSON report
  const jsonPath = path.join(reportDir, `lighthouse-report-${timestamp}.json`)
  fs.writeFileSync(jsonPath, JSON.stringify(results, null, 2))
  
  console.log(`\n📊 Reports generated:`)
  console.log(`   HTML: ${htmlPath}`)
  console.log(`   JSON: ${jsonPath}`)
  
  return { htmlPath, jsonPath }
}

function generateHTMLReport(results, timestamp) {
  const passedCount = results.filter(r => r.passed).length
  const totalCount = results.length
  const overallPassed = passedCount === totalCount
  
  return `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Lighthouse Performance Report - ${timestamp}</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; margin-bottom: 40px; }
        .header h1 { color: #1a73e8; margin: 0; }
        .header .timestamp { color: #666; margin-top: 10px; }
        .summary { display: flex; justify-content: center; gap: 20px; margin-bottom: 40px; }
        .summary-card { background: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center; min-width: 120px; }
        .summary-card.passed { border-left: 4px solid #34a853; }
        .summary-card.failed { border-left: 4px solid #ea4335; }
        .summary-card h3 { margin: 0 0 10px 0; font-size: 24px; }
        .summary-card p { margin: 0; color: #666; }
        .results { display: grid; gap: 30px; }
        .result-card { border: 1px solid #e0e0e0; border-radius: 8px; overflow: hidden; }
        .result-card.passed { border-left: 4px solid #34a853; }
        .result-card.failed { border-left: 4px solid #ea4335; }
        .result-header { background: #f8f9fa; padding: 20px; border-bottom: 1px solid #e0e0e0; }
        .result-header h3 { margin: 0; color: #202124; }
        .result-header .url { color: #666; font-size: 14px; margin-top: 5px; }
        .result-body { padding: 20px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .metric { background: #f8f9fa; padding: 15px; border-radius: 6px; }
        .metric-name { font-weight: 500; color: #202124; margin-bottom: 5px; }
        .metric-value { font-size: 18px; font-weight: 600; }
        .metric-value.good { color: #34a853; }
        .metric-value.average { color: #fbbc04; }
        .metric-value.poor { color: #ea4335; }
        .issues { margin-top: 20px; }
        .issues h4 { color: #ea4335; margin-bottom: 10px; }
        .issue { background: #fef7f0; border: 1px solid #fce8e6; padding: 10px; border-radius: 4px; margin-bottom: 8px; }
        .performance-issues { margin-top: 15px; }
        .performance-issues h4 { color: #f57c00; margin-bottom: 10px; }
        .performance-issue { background: #fff8e1; border: 1px solid #ffecb3; padding: 10px; border-radius: 4px; margin-bottom: 8px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Enhanced Reservation System - Performance Report</h1>
            <div class="timestamp">Generated: ${new Date(timestamp).toLocaleString()}</div>
        </div>
        
        <div class="summary">
            <div class="summary-card ${overallPassed ? 'passed' : 'failed'}">
                <h3>${overallPassed ? '✅' : '❌'}</h3>
                <p>Overall Status</p>
            </div>
            <div class="summary-card">
                <h3>${passedCount}/${totalCount}</h3>
                <p>Pages Passed</p>
            </div>
            <div class="summary-card">
                <h3>${Math.round((passedCount / totalCount) * 100)}%</h3>
                <p>Success Rate</p>
            </div>
        </div>
        
        <div class="results">
            ${results.map(result => `
                <div class="result-card ${result.passed ? 'passed' : 'failed'}">
                    <div class="result-header">
                        <h3>${result.passed ? '✅' : '❌'} ${result.name}</h3>
                        <div class="url">${result.url}</div>
                    </div>
                    <div class="result-body">
                        <div class="metrics">
                            <div class="metric">
                                <div class="metric-name">Performance</div>
                                <div class="metric-value ${getScoreClass(result.metrics.performance)}">${result.metrics.performance}</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">Accessibility</div>
                                <div class="metric-value ${getScoreClass(result.metrics.accessibility)}">${result.metrics.accessibility}</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">Best Practices</div>
                                <div class="metric-value ${getScoreClass(result.metrics.bestPractices)}">${result.metrics.bestPractices}</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">SEO</div>
                                <div class="metric-value ${getScoreClass(result.metrics.seo)}">${result.metrics.seo}</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">FCP</div>
                                <div class="metric-value">${Math.round(result.metrics.firstContentfulPaint)}ms</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">LCP</div>
                                <div class="metric-value">${Math.round(result.metrics.largestContentfulPaint)}ms</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">TTI</div>
                                <div class="metric-value">${Math.round(result.metrics.interactive)}ms</div>
                            </div>
                            <div class="metric">
                                <div class="metric-name">CLS</div>
                                <div class="metric-value">${result.metrics.cumulativeLayoutShift.toFixed(3)}</div>
                            </div>
                        </div>
                        
                        ${result.issues && result.issues.length > 0 ? `
                            <div class="issues">
                                <h4>❌ Threshold Issues</h4>
                                ${result.issues.map(issue => `
                                    <div class="issue">
                                        <strong>${issue.metric}:</strong> ${issue.actual} (expected: ${issue.expected}, difference: -${issue.difference})
                                    </div>
                                `).join('')}
                            </div>
                        ` : ''}
                        
                        ${result.performanceIssues && result.performanceIssues.length > 0 ? `
                            <div class="performance-issues">
                                <h4>⚠️ Performance Issues</h4>
                                ${result.performanceIssues.map(issue => `
                                    <div class="performance-issue">${issue}</div>
                                `).join('')}
                            </div>
                        ` : ''}
                    </div>
                </div>
            `).join('')}
        </div>
    </div>
</body>
</html>
  `
  
  function getScoreClass(score) {
    if (score >= 90) return 'good'
    if (score >= 70) return 'average'
    return 'poor'
  }
}

async function main() {
  console.log('🚀 Starting Lighthouse Performance Audit')
  console.log('=' .repeat(50))
  
  const results = []
  let allPassed = true
  
  for (const config of auditConfigs) {
    try {
      const result = await runLighthouseAudit(config)
      results.push(result)
      
      // Print results
      console.log(`\n📊 Results for ${result.name}:`)
      console.log(`   Performance: ${result.metrics.performance}`)
      console.log(`   Accessibility: ${result.metrics.accessibility}`)
      console.log(`   Best Practices: ${result.metrics.bestPractices}`)
      console.log(`   SEO: ${result.metrics.seo}`)
      console.log(`   Status: ${result.passed ? '✅ PASSED' : '❌ FAILED'}`)
      
      if (!result.passed) {
        allPassed = false
        console.log(`   Issues:`)
        result.issues.forEach(issue => {
          console.log(`     - ${issue.metric}: ${issue.actual} (expected: ${issue.expected})`)
        })
      }
      
      if (result.performanceIssues) {
        console.log(`   Performance Issues:`)
        result.performanceIssues.forEach(issue => {
          console.log(`     - ${issue}`)
        })
      }
      
    } catch (error) {
      console.error(`❌ Error auditing ${config.name}:`, error.message)
      results.push({
        name: config.name,
        url: config.url,
        error: error.message,
        passed: false
      })
      allPassed = false
    }
  }
  
  // Generate reports
  const reportPaths = await generateReport(results)
  
  console.log('\n' + '='.repeat(50))
  console.log(`📊 Audit Summary:`)
  console.log(`   Total pages: ${results.length}`)
  console.log(`   Passed: ${results.filter(r => r.passed).length}`)
  console.log(`   Failed: ${results.filter(r => !r.passed).length}`)
  console.log(`   Overall: ${allPassed ? '✅ PASSED' : '❌ FAILED'}`)
  
  if (!allPassed) {
    process.exit(1)
  }
}

// Handle command line arguments
if (require.main === module) {
  main().catch(error => {
    console.error('💥 Lighthouse audit failed:', error)
    process.exit(1)
  })
}

module.exports = { runLighthouseAudit, generateReport }