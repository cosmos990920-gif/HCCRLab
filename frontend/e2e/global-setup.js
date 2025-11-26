import { chromium } from '@playwright/test'

async function globalSetup() {
  console.log('🚀 Starting E2E test environment setup...')
  
  // Launch browser for setup
  const browser = await chromium.launch()
  const context = await browser.newContext()
  const page = await context.newPage()
  
  try {
    // Wait for frontend to be ready
    console.log('⏳ Waiting for frontend server...')
    await page.goto('http://localhost:8080', { waitUntil: 'networkidle' })
    console.log('✅ Frontend server is ready')
    
    // Wait for backend to be ready
    console.log('⏳ Waiting for backend server...')
    await page.goto('http://localhost:8000/api/health/', { waitUntil: 'networkidle' })
    console.log('✅ Backend server is ready')
    
    // Setup test data
    await setupTestData(page)
    
    console.log('✅ E2E test environment setup complete')
    
  } catch (error) {
    console.error('❌ Failed to setup E2E test environment:', error)
    throw error
  } finally {
    await browser.close()
  }
}

async function setupTestData(page) {
  console.log('📊 Setting up test data...')
  
  try {
    // Create test users
    await createTestUsers(page)
    
    // Create test devices and locations
    await createTestDevices(page)
    
    // Create test venues
    await createTestVenues(page)
    
    // Create test business time rules
    await createTestBusinessRules(page)
    
    console.log('✅ Test data setup complete')
  } catch (error) {
    console.error('❌ Failed to setup test data:', error)
    throw error
  }
}

async function createTestUsers(page) {
  const testUsers = [
    {
      username: 'e2e_student',
      email: 'e2e.student@test.com',
      password: 'TestPass123!',
      firstName: 'E2E',
      lastName: 'Student',
      userType: 'student'
    },
    {
      username: 'e2e_admin',
      email: 'e2e.admin@test.com',
      password: 'AdminPass123!',
      firstName: 'E2E',
      lastName: 'Admin',
      userType: 'admin',
      isStaff: true
    }
  ]
  
  for (const user of testUsers) {
    try {
      const response = await page.request.post('http://localhost:8000/api/auth/register/', {
        data: user
      })
      
      if (response.ok()) {
        console.log(`✅ Created test user: ${user.username}`)
      } else {
        console.log(`ℹ️ Test user ${user.username} may already exist`)
      }
    } catch (error) {
      console.log(`ℹ️ Skipping user creation for ${user.username}:`, error.message)
    }
  }
}

async function createTestDevices(page) {
  // Login as admin first
  await page.request.post('http://localhost:8000/api/auth/login/', {
    data: {
      username: 'e2e_admin',
      password: 'AdminPass123!'
    }
  })
  
  const testDevices = [
    {
      name: 'E2E Test Laptop',
      description: 'Test laptop for E2E testing',
      category: 'Laptops',
      location: 'Test Lab',
      status: 'available'
    },
    {
      name: 'E2E Test Robot',
      description: 'Test robot for E2E testing',
      category: 'Robots',
      location: 'Test Lab',
      status: 'available'
    }
  ]
  
  for (const device of testDevices) {
    try {
      const response = await page.request.post('http://localhost:8000/api/devices/', {
        data: device
      })
      
      if (response.ok()) {
        console.log(`✅ Created test device: ${device.name}`)
      }
    } catch (error) {
      console.log(`ℹ️ Skipping device creation for ${device.name}`)
    }
  }
}

async function createTestVenues(page) {
  const testVenues = [
    {
      name: 'E2E Test Venue 1',
      number: 101,
      description: 'Test venue for E2E testing',
      capacity: 2,
      isActive: true
    },
    {
      name: 'E2E Test Venue 2',
      number: 102,
      description: 'Another test venue for E2E testing',
      capacity: 1,
      isActive: true
    }
  ]
  
  for (const venue of testVenues) {
    try {
      const response = await page.request.post('http://localhost:8000/api/venues/', {
        data: venue
      })
      
      if (response.ok()) {
        console.log(`✅ Created test venue: ${venue.name}`)
      }
    } catch (error) {
      console.log(`ℹ️ Skipping venue creation for ${venue.name}`)
    }
  }
}

async function createTestBusinessRules(page) {
  const testRules = [
    {
      name: 'E2E Working Hours',
      ruleType: 'working_hours',
      startTime: '09:00:00',
      endTime: '17:00:00',
      isRecurring: true,
      weekdays: [0, 1, 2, 3, 4], // Monday to Friday
      allowsReservations: true,
      priority: 1
    }
  ]
  
  for (const rule of testRules) {
    try {
      const response = await page.request.post('http://localhost:8000/api/business-time-rules/', {
        data: rule
      })
      
      if (response.ok()) {
        console.log(`✅ Created test business rule: ${rule.name}`)
      }
    } catch (error) {
      console.log(`ℹ️ Skipping business rule creation for ${rule.name}`)
    }
  }
}

export default globalSetup