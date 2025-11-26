import { test, expect } from '@playwright/test'

test.describe('Enhanced Reservation Flow', () => {
  let page
  
  test.beforeEach(async ({ browser }) => {
    page = await browser.newPage()
    
    // Login as student user
    await page.goto('/login')
    await page.fill('[data-testid="username-input"]', 'e2e_student')
    await page.fill('[data-testid="password-input"]', 'TestPass123!')
    await page.click('[data-testid="login-button"]')
    
    // Wait for login to complete
    await expect(page).toHaveURL('/dashboard')
  })
  
  test.afterEach(async () => {
    await page.close()
  })

  test('should complete full enhanced reservation flow', async () => {
    // Step 1: Navigate to device browser
    await page.click('[data-testid="browse-devices-link"]')
    await expect(page).toHaveURL('/devices')
    
    // Step 2: Select a device
    await page.waitForSelector('[data-testid="device-card"]')
    const deviceCard = page.locator('[data-testid="device-card"]').first()
    await expect(deviceCard).toBeVisible()
    
    const deviceName = await deviceCard.locator('[data-testid="device-name"]').textContent()
    await deviceCard.click()
    
    // Step 3: Start enhanced reservation
    await page.click('[data-testid="enhanced-reserve-button"]')
    await expect(page).toHaveURL(/\/reservations\/enhanced/)
    
    // Step 4: Verify device selection step
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Device Selected')
    await expect(page.locator('[data-testid="selected-device-name"]')).toContainText(deviceName)
    
    // Step 5: Fill reservation information
    await page.click('[data-testid="next-button"]')
    
    // Fill start time (2 hours from now)
    const startTime = new Date(Date.now() + 2 * 60 * 60 * 1000)
    const endTime = new Date(startTime.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', startTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', endTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test Reservation - Enhanced Flow')
    
    // Wait for time validation
    await expect(page.locator('[data-testid="validation-success"]')).toBeVisible({ timeout: 10000 })
    
    await page.click('[data-testid="next-button"]')
    
    // Step 6: Select venue
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Venue Selection')
    
    await page.waitForSelector('[data-testid="venue-card"]')
    const venueCard = page.locator('[data-testid="venue-card"]').first()
    await expect(venueCard).toBeVisible()
    
    await venueCard.click()
    await expect(venueCard).toHaveClass(/selected/)
    
    await page.click('[data-testid="next-button"]')
    
    // Step 7: Confirm location with floor plan
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Location Confirmation')
    
    // Verify floor plan is displayed
    await expect(page.locator('[data-testid="floor-plan-image"]')).toBeVisible()
    await expect(page.locator('[data-testid="selected-venue-highlight"]')).toBeVisible()
    
    await page.click('[data-testid="confirm-location-button"]')
    
    // Step 8: Final confirmation
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Final Confirmation')
    
    // Verify reservation summary
    await expect(page.locator('[data-testid="reservation-summary"]')).toBeVisible()
    await expect(page.locator('[data-testid="summary-device-name"]')).toContainText(deviceName)
    await expect(page.locator('[data-testid="summary-purpose"]')).toContainText('E2E Test Reservation')
    
    // Submit reservation
    await page.click('[data-testid="submit-reservation-button"]')
    
    // Step 9: Verify success
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(page.locator('[data-testid="success-message"]')).toContainText('successfully submitted')
    
    // Verify reservation appears in user's reservations
    await page.click('[data-testid="view-reservations-button"]')
    await expect(page).toHaveURL('/my-reservations')
    
    await expect(page.locator('[data-testid="reservation-item"]').first()).toBeVisible()
    await expect(page.locator('[data-testid="reservation-device-name"]').first()).toContainText(deviceName)
  })

  test('should handle 24-hour limit validation', async () => {
    await page.goto('/devices')
    
    // Select device and start reservation
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    
    // Navigate to reservation info step
    await page.click('[data-testid="next-button"]')
    
    // Try to set start time beyond 24 hours
    const farFuture = new Date(Date.now() + 48 * 60 * 60 * 1000) // 48 hours ahead
    const endTime = new Date(farFuture.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', farFuture.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', endTime.toISOString().slice(0, 16))
    
    // Should show validation error
    await expect(page.locator('[data-testid="validation-error"]')).toBeVisible()
    await expect(page.locator('[data-testid="validation-error"]')).toContainText('24 hours in advance')
    
    // Next button should be disabled
    await expect(page.locator('[data-testid="next-button"]')).toBeDisabled()
  })

  test('should detect and handle time conflicts', async () => {
    // First, create a reservation
    await page.goto('/devices')
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    
    // Complete first reservation
    await page.click('[data-testid="next-button"]')
    
    const conflictTime = new Date(Date.now() + 4 * 60 * 60 * 1000) // 4 hours from now
    const conflictEndTime = new Date(conflictTime.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', conflictTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', conflictEndTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - First Reservation')
    
    await page.click('[data-testid="next-button"]')
    await page.locator('[data-testid="venue-card"]').first().click()
    await page.click('[data-testid="next-button"]')
    await page.click('[data-testid="confirm-location-button"]')
    await page.click('[data-testid="submit-reservation-button"]')
    
    // Wait for success
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Now try to create conflicting reservation
    await page.goto('/devices')
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    await page.click('[data-testid="next-button"]')
    
    // Use overlapping time
    const overlapStart = new Date(conflictTime.getTime() + 60 * 60 * 1000) // 1 hour overlap
    const overlapEnd = new Date(overlapStart.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', overlapStart.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', overlapEnd.toISOString().slice(0, 16))
    
    // Should detect conflict
    await expect(page.locator('[data-testid="conflict-warning"]')).toBeVisible()
    await expect(page.locator('[data-testid="alternative-times"]')).toBeVisible()
    
    // Should be able to select alternative time
    await page.click('[data-testid="alternative-time-button"]')
    
    // Validation should now pass
    await expect(page.locator('[data-testid="validation-success"]')).toBeVisible()
  })

  test('should handle venue capacity limits', async () => {
    await page.goto('/devices')
    
    // Select device and start reservation
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    
    // Navigate to venue selection
    await page.click('[data-testid="next-button"]')
    
    const startTime = new Date(Date.now() + 6 * 60 * 60 * 1000)
    const endTime = new Date(startTime.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', startTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', endTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Venue Capacity')
    
    await page.click('[data-testid="next-button"]')
    
    // Check venue availability indicators
    const venueCards = page.locator('[data-testid="venue-card"]')
    const firstVenue = venueCards.first()
    
    await expect(firstVenue.locator('[data-testid="venue-capacity"]')).toBeVisible()
    await expect(firstVenue.locator('[data-testid="venue-availability"]')).toBeVisible()
    
    // Select venue with capacity
    await firstVenue.click()
    
    // Should show capacity information
    await expect(page.locator('[data-testid="capacity-info"]')).toBeVisible()
  })

  test('should support workflow navigation (back/forward)', async () => {
    await page.goto('/devices')
    
    // Start reservation flow
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    
    // Navigate forward through steps
    await page.click('[data-testid="next-button"]') // To info step
    
    const startTime = new Date(Date.now() + 2 * 60 * 60 * 1000)
    const endTime = new Date(startTime.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', startTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', endTime.toISOString().slice(0, 16))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Navigation')
    
    await page.click('[data-testid="next-button"]') // To venue step
    await page.locator('[data-testid="venue-card"]').first().click()
    await page.click('[data-testid="next-button"]') // To confirmation step
    
    // Navigate back
    await page.click('[data-testid="back-button"]')
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Venue Selection')
    
    await page.click('[data-testid="back-button"]')
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Information')
    
    // Verify form data is preserved
    await expect(page.locator('[data-testid="purpose-textarea"]')).toHaveValue('E2E Test - Navigation')
    
    // Navigate forward again
    await page.click('[data-testid="next-button"]')
    await expect(page.locator('[data-testid="step-indicator"]')).toContainText('Venue Selection')
    
    // Venue selection should be preserved
    await expect(page.locator('[data-testid="venue-card"].selected')).toBeVisible()
  })

  test('should handle business hours restrictions', async () => {
    await page.goto('/devices')
    
    // Start reservation flow
    await page.locator('[data-testid="device-card"]').first().click()
    await page.click('[data-testid="enhanced-reserve-button"]')
    await page.click('[data-testid="next-button"]')
    
    // Try to book outside business hours (e.g., 10 PM)
    const tonight = new Date()
    tonight.setHours(22, 0, 0, 0) // 10 PM
    const lateEnd = new Date(tonight.getTime() + 2 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-time-input"]', tonight.toISOString().slice(0, 16))
    await page.fill('[data-testid="end-time-input"]', lateEnd.toISOString().slice(0, 16))
    
    // Should show business hours warning
    await expect(page.locator('[data-testid="business-hours-warning"]')).toBeVisible()
    await expect(page.locator('[data-testid="business-hours-info"]')).toBeVisible()
    
    // Should show working hours information
    await expect(page.locator('[data-testid="business-hours-info"]')).toContainText('09:00')
    await expect(page.locator('[data-testid="business-hours-info"]')).toContainText('17:00')
  })
})