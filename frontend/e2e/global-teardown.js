import { chromium } from '@playwright/test'

async function globalTeardown() {
  console.log('🧹 Starting E2E test environment cleanup...')
  
  const browser = await chromium.launch()
  const context = await browser.newContext()
  const page = await context.newPage()
  
  try {
    // Login as admin for cleanup
    await page.request.post('http://localhost:8000/api/auth/login/', {
      data: {
        username: 'e2e_admin',
        password: 'AdminPass123!'
      }
    })
    
    // Clean up test data
    await cleanupTestData(page)
    
    console.log('✅ E2E test environment cleanup complete')
    
  } catch (error) {
    console.error('❌ Failed to cleanup E2E test environment:', error)
    // Don't throw error in cleanup to avoid masking test failures
  } finally {
    await browser.close()
  }
}

async function cleanupTestData(page) {
  console.log('🗑️ Cleaning up test data...')
  
  try {
    // Clean up test reservations
    await cleanupTestReservations(page)
    
    // Clean up test computer rentals
    await cleanupTestComputerRentals(page)
    
    // Clean up test business rules
    await cleanupTestBusinessRules(page)
    
    // Clean up test venues
    await cleanupTestVenues(page)
    
    // Clean up test devices
    await cleanupTestDevices(page)
    
    // Clean up test users (optional - might want to keep for debugging)
    // await cleanupTestUsers(page)
    
    console.log('✅ Test data cleanup complete')
  } catch (error) {
    console.error('❌ Failed to cleanup test data:', error)
  }
}

async function cleanupTestReservations(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/reservations/')
    if (response.ok()) {
      const reservations = await response.json()
      
      for (const reservation of reservations.results || []) {
        if (reservation.purpose && reservation.purpose.includes('E2E')) {
          await page.request.delete(`http://localhost:8000/api/reservations/${reservation.id}/`)
          console.log(`🗑️ Deleted test reservation: ${reservation.id}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping reservation cleanup:', error.message)
  }
}

async function cleanupTestComputerRentals(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/computer-rentals/')
    if (response.ok()) {
      const rentals = await response.json()
      
      for (const rental of rentals.results || []) {
        if (rental.purpose && rental.purpose.includes('E2E')) {
          await page.request.delete(`http://localhost:8000/api/computer-rentals/${rental.id}/`)
          console.log(`🗑️ Deleted test computer rental: ${rental.id}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping computer rental cleanup:', error.message)
  }
}

async function cleanupTestBusinessRules(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/business-time-rules/')
    if (response.ok()) {
      const rules = await response.json()
      
      for (const rule of rules.results || []) {
        if (rule.name && rule.name.includes('E2E')) {
          await page.request.delete(`http://localhost:8000/api/business-time-rules/${rule.id}/`)
          console.log(`🗑️ Deleted test business rule: ${rule.name}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping business rule cleanup:', error.message)
  }
}

async function cleanupTestVenues(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/venues/')
    if (response.ok()) {
      const venues = await response.json()
      
      for (const venue of venues.results || []) {
        if (venue.name && venue.name.includes('E2E')) {
          await page.request.delete(`http://localhost:8000/api/venues/${venue.id}/`)
          console.log(`🗑️ Deleted test venue: ${venue.name}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping venue cleanup:', error.message)
  }
}

async function cleanupTestDevices(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/devices/')
    if (response.ok()) {
      const devices = await response.json()
      
      for (const device of devices.results || []) {
        if (device.name && device.name.includes('E2E')) {
          await page.request.delete(`http://localhost:8000/api/devices/${device.id}/`)
          console.log(`🗑️ Deleted test device: ${device.name}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping device cleanup:', error.message)
  }
}

async function cleanupTestUsers(page) {
  try {
    const response = await page.request.get('http://localhost:8000/api/users/')
    if (response.ok()) {
      const users = await response.json()
      
      for (const user of users.results || []) {
        if (user.username && user.username.includes('e2e_')) {
          await page.request.delete(`http://localhost:8000/api/users/${user.id}/`)
          console.log(`🗑️ Deleted test user: ${user.username}`)
        }
      }
    }
  } catch (error) {
    console.log('ℹ️ Skipping user cleanup:', error.message)
  }
}

export default globalTeardown