#!/usr/bin/env node
/**
 * E2E Test runner script for Enhanced Reservation System
 */

const { execSync } = require('child_process')
const path = require('path')

console.log('🎭 Running Enhanced Reservation System E2E Tests')
console.log('=' .repeat(60))

const testSuites = [
  {
    name: 'Enhanced Reservation Flow',
    file: 'enhanced-reservation-flow.spec.js',
    description: 'Complete reservation workflow with venue selection'
  },
  {
    name: 'Computer Rental Flow',
    file: 'computer-rental-flow.spec.js',
    description: 'Computer rental application and management'
  },
  {
    name: 'Admin Management',
    file: 'admin-management.spec.js',
    description: 'Administrative functions and approvals'
  }
]

const browsers = ['chromium', 'firefox', 'webkit']

async function runTests() {
  let totalFailures = 0
  
  console.log('🚀 Starting E2E test environment...')
  
  try {
    // Run all tests
    console.log('\n📋 Running all E2E tests...')
    console.log('-'.repeat(40))
    
    const command = 'npx playwright test --reporter=html,json,junit'
    execSync(command, { 
      stdio: 'inherit', 
      cwd: path.dirname(__dirname)
    })
    
    console.log('✅ All E2E tests passed!')
    
  } catch (error) {
    console.log('❌ Some E2E tests failed')
    totalFailures++
    
    // Generate and show test report
    console.log('\n📊 Generating test report...')
    try {
      execSync('npx playwright show-report', { 
        stdio: 'inherit',
        cwd: path.dirname(__dirname)
      })
    } catch (reportError) {
      console.log('ℹ️ Could not open test report automatically')
    }
  }
  
  // Run tests on specific browsers if needed
  if (process.argv.includes('--cross-browser')) {
    console.log('\n🌐 Running cross-browser tests...')
    
    for (const browser of browsers) {
      console.log(`\n🔍 Testing on ${browser}...`)
      try {
        execSync(`npx playwright test --project=${browser}`, {
          stdio: 'inherit',
          cwd: path.dirname(__dirname)
        })
        console.log(`✅ ${browser}: All tests passed`)
      } catch (error) {
        console.log(`❌ ${browser}: Tests failed`)
        totalFailures++
      }
    }
  }
  
  // Run mobile tests if requested
  if (process.argv.includes('--mobile')) {
    console.log('\n📱 Running mobile tests...')
    
    const mobileProjects = ['Mobile Chrome', 'Mobile Safari']
    for (const project of mobileProjects) {
      console.log(`\n📱 Testing on ${project}...`)
      try {
        execSync(`npx playwright test --project="${project}"`, {
          stdio: 'inherit',
          cwd: path.dirname(__dirname)
        })
        console.log(`✅ ${project}: All tests passed`)
      } catch (error) {
        console.log(`❌ ${project}: Tests failed`)
        totalFailures++
      }
    }
  }
  
  console.log('\n' + '='.repeat(60))
  if (totalFailures === 0) {
    console.log('🎉 All E2E tests completed successfully!')
    console.log('📊 View detailed report: npx playwright show-report')
    process.exit(0)
  } else {
    console.log(`💥 ${totalFailures} test suite(s) failed`)
    console.log('📊 View detailed report: npx playwright show-report')
    process.exit(1)
  }
}

// Handle command line arguments
if (process.argv.includes('--help')) {
  console.log(`
Usage: node run-e2e-tests.js [options]

Options:
  --help          Show this help message
  --cross-browser Run tests on all browsers (Chrome, Firefox, Safari)
  --mobile        Run tests on mobile devices
  --headed        Run tests in headed mode (visible browser)
  --debug         Run tests in debug mode
  --ui            Run tests with Playwright UI mode

Examples:
  node run-e2e-tests.js                    # Run all tests
  node run-e2e-tests.js --cross-browser    # Test all browsers
  node run-e2e-tests.js --mobile           # Test mobile devices
  node run-e2e-tests.js --headed --debug   # Debug mode with visible browser
`)
  process.exit(0)
}

// Add additional Playwright options based on arguments
let playwrightArgs = []
if (process.argv.includes('--headed')) {
  playwrightArgs.push('--headed')
}
if (process.argv.includes('--debug')) {
  playwrightArgs.push('--debug')
}
if (process.argv.includes('--ui')) {
  playwrightArgs.push('--ui')
}

// Update command with additional args
if (playwrightArgs.length > 0) {
  process.env.PLAYWRIGHT_ARGS = playwrightArgs.join(' ')
}

runTests().catch(error => {
  console.error('💥 E2E test runner failed:', error)
  process.exit(1)
})