import { test, expect } from '@playwright/test'

test.describe('Computer Rental Flow', () => {
  let page
  
  test.beforeEach(async ({ browser }) => {
    page = await browser.newPage()
    
    // Login as student user
    await page.goto('/login')
    await page.fill('[data-testid="username-input"]', 'e2e_student')
    await page.fill('[data-testid="password-input"]', 'TestPass123!')
    await page.click('[data-testid="login-button"]')
    
    await expect(page).toHaveURL('/dashboard')
  })
  
  test.afterEach(async () => {
    await page.close()
  })

  test('should complete full computer rental application', async () => {
    // Navigate to computer rentals
    await page.click('[data-testid="computer-rentals-link"]')
    await expect(page).toHaveURL('/computer-rentals')
    
    // Start new rental application
    await page.click('[data-testid="new-rental-button"]')
    await expect(page.locator('[data-testid="rental-form-modal"]')).toBeVisible()
    
    // Fill computer type
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_basic"]')
    
    // Fill rental dates
    const startDate = new Date(Date.now() + 24 * 60 * 60 * 1000) // Tomorrow
    const endDate = new Date(startDate.getTime() + 7 * 24 * 60 * 60 * 1000) // 7 days later
    
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    
    // Fill purpose
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Computer Rental Application')
    
    // Select delivery method
    await page.click('[data-testid="delivery-method-select"]')
    await page.click('[data-testid="delivery-option"][data-value="pickup"]')
    
    // Wait for cost calculation
    await expect(page.locator('[data-testid="cost-preview"]')).toBeVisible({ timeout: 10000 })
    
    // Verify cost calculation
    await expect(page.locator('[data-testid="rental-days"]')).toContainText('7')
    await expect(page.locator('[data-testid="daily-rate"]')).toContainText('$')
    await expect(page.locator('[data-testid="total-cost"]')).toContainText('$')
    
    // Submit application
    await page.click('[data-testid="submit-rental-button"]')
    
    // Verify success
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(page.locator('[data-testid="success-message"]')).toContainText('successfully submitted')
    
    // Verify rental appears in user's rentals
    await page.click('[data-testid="view-rentals-button"]')
    await expect(page).toHaveURL('/my-computer-rentals')
    
    await expect(page.locator('[data-testid="rental-item"]').first()).toBeVisible()
    await expect(page.locator('[data-testid="rental-status"]').first()).toContainText('Pending')
  })

  test('should handle delivery address for delivery option', async () => {
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    // Fill basic information
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_advanced"]')
    
    const startDate = new Date(Date.now() + 24 * 60 * 60 * 1000)
    const endDate = new Date(startDate.getTime() + 3 * 24 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    
    // Select delivery option
    await page.click('[data-testid="delivery-method-select"]')
    await page.click('[data-testid="delivery-option"][data-value="delivery"]')
    
    // Delivery address field should appear
    await expect(page.locator('[data-testid="delivery-address"]')).toBeVisible()
    
    // Fill delivery address
    await page.fill('[data-testid="delivery-address"]', '123 Test Street, Test City, TC 12345')
    
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Delivery Option')
    
    // Submit should work with delivery address
    await page.click('[data-testid="submit-rental-button"]')
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
  })

  test('should validate rental dates', async () => {
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    // Try past start date
    const yesterday = new Date(Date.now() - 24 * 60 * 60 * 1000)
    const tomorrow = new Date(Date.now() + 24 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-date-picker"]', yesterday.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', tomorrow.toISOString().slice(0, 10))
    
    // Should show validation error
    await expect(page.locator('[data-testid="date-validation-error"]')).toBeVisible()
    await expect(page.locator('[data-testid="date-validation-error"]')).toContainText('cannot be in the past')
    
    // Try end date before start date
    const dayAfterTomorrow = new Date(Date.now() + 2 * 24 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-date-picker"]', dayAfterTomorrow.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', tomorrow.toISOString().slice(0, 10))
    
    await expect(page.locator('[data-testid="date-validation-error"]')).toContainText('End date must be after start date')
    
    // Submit button should be disabled
    await expect(page.locator('[data-testid="submit-rental-button"]')).toBeDisabled()
  })

  test('should calculate costs for different computer types', async () => {
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    const startDate = new Date(Date.now() + 24 * 60 * 60 * 1000)
    const endDate = new Date(startDate.getTime() + 5 * 24 * 60 * 60 * 1000) // 5 days
    
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    
    // Test basic laptop cost
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_basic"]')
    
    await expect(page.locator('[data-testid="cost-preview"]')).toBeVisible()
    const basicCost = await page.locator('[data-testid="total-cost"]').textContent()
    
    // Test advanced laptop cost (should be higher)
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_advanced"]')
    
    await expect(page.locator('[data-testid="cost-preview"]')).toBeVisible()
    const advancedCost = await page.locator('[data-testid="total-cost"]').textContent()
    
    // Advanced should cost more than basic
    const basicAmount = parseFloat(basicCost.replace(/[^0-9.]/g, ''))
    const advancedAmount = parseFloat(advancedCost.replace(/[^0-9.]/g, ''))
    
    expect(advancedAmount).toBeGreaterThan(basicAmount)
  })

  test('should handle rental cancellation', async () => {
    // First create a rental
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_basic"]')
    
    const startDate = new Date(Date.now() + 48 * 60 * 60 * 1000) // 2 days from now
    const endDate = new Date(startDate.getTime() + 3 * 24 * 60 * 60 * 1000)
    
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Cancellation Test')
    
    await page.click('[data-testid="delivery-method-select"]')
    await page.click('[data-testid="delivery-option"][data-value="pickup"]')
    
    await page.click('[data-testid="submit-rental-button"]')
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Go to my rentals
    await page.click('[data-testid="view-rentals-button"]')
    
    // Find the rental and cancel it
    const rentalItem = page.locator('[data-testid="rental-item"]').first()
    await expect(rentalItem).toBeVisible()
    
    await rentalItem.locator('[data-testid="cancel-rental-button"]').click()
    
    // Confirm cancellation
    await expect(page.locator('[data-testid="cancel-confirmation-modal"]')).toBeVisible()
    await page.fill('[data-testid="cancellation-reason"]', 'E2E Test - No longer needed')
    await page.click('[data-testid="confirm-cancel-button"]')
    
    // Verify cancellation
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(rentalItem.locator('[data-testid="rental-status"]')).toContainText('Cancelled')
  })

  test('should handle rental extension request', async () => {
    // Create and approve a rental first (this would normally be done by admin)
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_basic"]')
    
    const startDate = new Date(Date.now() + 24 * 60 * 60 * 1000)
    const endDate = new Date(startDate.getTime() + 2 * 24 * 60 * 60 * 1000) // Short rental
    
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Extension Test')
    
    await page.click('[data-testid="delivery-method-select"]')
    await page.click('[data-testid="delivery-option"][data-value="pickup"]')
    
    await page.click('[data-testid="submit-rental-button"]')
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Go to my rentals
    await page.click('[data-testid="view-rentals-button"]')
    
    // Request extension
    const rentalItem = page.locator('[data-testid="rental-item"]').first()
    await rentalItem.locator('[data-testid="extend-rental-button"]').click()
    
    // Fill extension form
    await expect(page.locator('[data-testid="extension-modal"]')).toBeVisible()
    
    const newEndDate = new Date(endDate.getTime() + 3 * 24 * 60 * 60 * 1000) // 3 more days
    await page.fill('[data-testid="new-end-date"]', newEndDate.toISOString().slice(0, 10))
    await page.fill('[data-testid="extension-reason"]', 'E2E Test - Need more time for project')
    
    // Should show additional cost
    await expect(page.locator('[data-testid="extension-cost"]')).toBeVisible()
    
    await page.click('[data-testid="submit-extension-button"]')
    
    // Verify extension request
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(page.locator('[data-testid="success-message"]')).toContainText('extension request')
  })

  test('should display rental history and status tracking', async () => {
    await page.goto('/my-computer-rentals')
    
    // Should show rental history
    await expect(page.locator('[data-testid="rentals-list"]')).toBeVisible()
    
    // Filter by status
    await page.click('[data-testid="status-filter"]')
    await page.click('[data-testid="status-option"][data-value="pending"]')
    
    // Should filter rentals
    const visibleRentals = page.locator('[data-testid="rental-item"]:visible')
    await expect(visibleRentals.first().locator('[data-testid="rental-status"]')).toContainText('Pending')
    
    // View rental details
    await visibleRentals.first().click()
    
    await expect(page.locator('[data-testid="rental-details-modal"]')).toBeVisible()
    await expect(page.locator('[data-testid="rental-timeline"]')).toBeVisible()
    
    // Should show rental timeline/status history
    await expect(page.locator('[data-testid="timeline-item"]')).toHaveCount({ min: 1 })
  })

  test('should handle form validation errors', async () => {
    await page.goto('/computer-rentals')
    await page.click('[data-testid="new-rental-button"]')
    
    // Try to submit without required fields
    await page.click('[data-testid="submit-rental-button"]')
    
    // Should show validation errors
    await expect(page.locator('[data-testid="computer-type-error"]')).toBeVisible()
    await expect(page.locator('[data-testid="start-date-error"]')).toBeVisible()
    await expect(page.locator('[data-testid="end-date-error"]')).toBeVisible()
    await expect(page.locator('[data-testid="purpose-error"]')).toBeVisible()
    
    // Fill required fields one by one and verify errors disappear
    await page.click('[data-testid="computer-type-select"]')
    await page.click('[data-testid="computer-type-option"][data-value="laptop_basic"]')
    await expect(page.locator('[data-testid="computer-type-error"]')).not.toBeVisible()
    
    const startDate = new Date(Date.now() + 24 * 60 * 60 * 1000)
    await page.fill('[data-testid="start-date-picker"]', startDate.toISOString().slice(0, 10))
    await expect(page.locator('[data-testid="start-date-error"]')).not.toBeVisible()
    
    const endDate = new Date(startDate.getTime() + 24 * 60 * 60 * 1000)
    await page.fill('[data-testid="end-date-picker"]', endDate.toISOString().slice(0, 10))
    await expect(page.locator('[data-testid="end-date-error"]')).not.toBeVisible()
    
    await page.fill('[data-testid="purpose-textarea"]', 'E2E Test - Validation')
    await expect(page.locator('[data-testid="purpose-error"]')).not.toBeVisible()
    
    // Submit button should now be enabled
    await expect(page.locator('[data-testid="submit-rental-button"]')).not.toBeDisabled()
  })
})