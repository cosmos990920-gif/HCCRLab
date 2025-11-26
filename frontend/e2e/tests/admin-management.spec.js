import { test, expect } from '@playwright/test'

test.describe('Admin Management Features', () => {
  let page
  
  test.beforeEach(async ({ browser }) => {
    page = await browser.newPage()
    
    // Login as admin user
    await page.goto('/login')
    await page.fill('[data-testid="username-input"]', 'e2e_admin')
    await page.fill('[data-testid="password-input"]', 'AdminPass123!')
    await page.click('[data-testid="login-button"]')
    
    await expect(page).toHaveURL('/dashboard')
  })
  
  test.afterEach(async () => {
    await page.close()
  })

  test('should manage reservation approvals', async () => {
    // Navigate to admin reservation approvals
    await page.click('[data-testid="admin-menu"]')
    await page.click('[data-testid="reservation-approvals-link"]')
    await expect(page).toHaveURL('/admin/reservation-approvals')
    
    // Should show pending reservations
    await expect(page.locator('[data-testid="approvals-list"]')).toBeVisible()
    
    // Filter by pending status
    await page.click('[data-testid="status-filter"]')
    await page.click('[data-testid="status-option"][data-value="pending"]')
    
    // If there are pending reservations, test approval
    const pendingReservations = page.locator('[data-testid="reservation-item"][data-status="pending"]')
    const count = await pendingReservations.count()
    
    if (count > 0) {
      // Click on first pending reservation
      await pendingReservations.first().click()
      
      // Should open approval detail modal
      await expect(page.locator('[data-testid="approval-detail-modal"]')).toBeVisible()
      
      // Should show reservation details
      await expect(page.locator('[data-testid="reservation-details"]')).toBeVisible()
      await expect(page.locator('[data-testid="user-details"]')).toBeVisible()
      await expect(page.locator('[data-testid="device-details"]')).toBeVisible()
      
      // Approve the reservation
      await page.fill('[data-testid="approval-notes"]', 'E2E Test - Approved by automated test')
      await page.click('[data-testid="approve-button"]')
      
      // Should show success message
      await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
      await expect(page.locator('[data-testid="success-message"]')).toContainText('approved')
      
      // Modal should close
      await expect(page.locator('[data-testid="approval-detail-modal"]')).not.toBeVisible()
      
      // Reservation status should update
      await expect(pendingReservations.first().locator('[data-testid="status-badge"]')).toContainText('Approved')
    }
  })

  test('should reject reservations with reason', async () => {
    await page.goto('/admin/reservation-approvals')
    
    const pendingReservations = page.locator('[data-testid="reservation-item"][data-status="pending"]')
    const count = await pendingReservations.count()
    
    if (count > 0) {
      await pendingReservations.first().click()
      await expect(page.locator('[data-testid="approval-detail-modal"]')).toBeVisible()
      
      // Reject the reservation
      await page.click('[data-testid="reject-button"]')
      
      // Should show rejection reason form
      await expect(page.locator('[data-testid="rejection-reason-modal"]')).toBeVisible()
      await page.fill('[data-testid="rejection-reason"]', 'E2E Test - Device not available during requested time')
      await page.click('[data-testid="confirm-reject-button"]')
      
      // Should show success message
      await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
      await expect(page.locator('[data-testid="success-message"]')).toContainText('rejected')
      
      // Status should update
      await expect(pendingReservations.first().locator('[data-testid="status-badge"]')).toContainText('Rejected')
    }
  })

  test('should manage computer rental applications', async () => {
    await page.click('[data-testid="admin-menu"]')
    await page.click('[data-testid="computer-rentals-admin-link"]')
    await expect(page).toHaveURL('/admin/computer-rentals')
    
    // Should show rental applications
    await expect(page.locator('[data-testid="rentals-admin-list"]')).toBeVisible()
    
    // Test rental approval
    const pendingRentals = page.locator('[data-testid="rental-item"][data-status="pending"]')
    const count = await pendingRentals.count()
    
    if (count > 0) {
      await pendingRentals.first().click()
      
      await expect(page.locator('[data-testid="rental-detail-modal"]')).toBeVisible()
      
      // Should show rental information
      await expect(page.locator('[data-testid="rental-info"]')).toBeVisible()
      await expect(page.locator('[data-testid="computer-specs"]')).toBeVisible()
      await expect(page.locator('[data-testid="cost-breakdown"]')).toBeVisible()
      
      // Approve rental
      await page.fill('[data-testid="admin-notes"]', 'E2E Test - Rental approved')
      await page.click('[data-testid="approve-rental-button"]')
      
      await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
      await expect(pendingRentals.first().locator('[data-testid="status-badge"]')).toContainText('Approved')
    }
  })

  test('should manage business time rules', async () => {
    await page.click('[data-testid="admin-menu"]')
    await page.click('[data-testid="business-time-rules-link"]')
    await expect(page).toHaveURL('/admin/business-time-rules')
    
    // Should show existing rules
    await expect(page.locator('[data-testid="rules-table"]')).toBeVisible()
    
    // Create new working hours rule
    await page.click('[data-testid="add-rule-button"]')
    await expect(page.locator('[data-testid="create-rule-modal"]')).toBeVisible()
    
    // Fill rule details
    await page.fill('[data-testid="rule-name"]', 'E2E Test Extended Hours')
    await page.click('[data-testid="rule-type-select"]')
    await page.click('[data-testid="rule-type-option"][data-value="working_hours"]')
    
    await page.fill('[data-testid="start-time"]', '08:00')
    await page.fill('[data-testid="end-time"]', '20:00')
    
    // Select weekdays
    await page.check('[data-testid="weekday-checkbox"][data-day="0"]') // Monday
    await page.check('[data-testid="weekday-checkbox"][data-day="1"]') // Tuesday
    await page.check('[data-testid="weekday-checkbox"][data-day="2"]') // Wednesday
    await page.check('[data-testid="weekday-checkbox"][data-day="3"]') // Thursday
    await page.check('[data-testid="weekday-checkbox"][data-day="4"]') // Friday
    
    await page.check('[data-testid="allows-reservations"]')
    await page.fill('[data-testid="priority"]', '2')
    
    await page.click('[data-testid="create-rule-button"]')
    
    // Should show success and new rule in table
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(page.locator('[data-testid="rule-row"]').last()).toContainText('E2E Test Extended Hours')
  })

  test('should create holiday rule', async () => {
    await page.goto('/admin/business-time-rules')
    
    await page.click('[data-testid="add-rule-button"]')
    
    // Create holiday rule
    await page.fill('[data-testid="rule-name"]', 'E2E Test Holiday')
    await page.click('[data-testid="rule-type-select"]')
    await page.click('[data-testid="rule-type-option"][data-value="holiday"]')
    
    // Set holiday date (Christmas)
    await page.fill('[data-testid="start-date"]', '2024-12-25')
    await page.fill('[data-testid="end-date"]', '2024-12-25')
    
    // Holiday should not allow reservations
    await page.uncheck('[data-testid="allows-reservations"]')
    await page.fill('[data-testid="priority"]', '1') // High priority
    
    await page.click('[data-testid="create-rule-button"]')
    
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Verify holiday rule appears
    const holidayRule = page.locator('[data-testid="rule-row"]').filter({ hasText: 'E2E Test Holiday' })
    await expect(holidayRule).toBeVisible()
    await expect(holidayRule.locator('[data-testid="rule-type-badge"]')).toContainText('Holiday')
    await expect(holidayRule.locator('[data-testid="allows-reservations-badge"]')).toContainText('No')
  })

  test('should edit existing business rule', async () => {
    await page.goto('/admin/business-time-rules')
    
    // Find a rule to edit
    const ruleRow = page.locator('[data-testid="rule-row"]').first()
    await ruleRow.locator('[data-testid="edit-rule-button"]').click()
    
    await expect(page.locator('[data-testid="edit-rule-modal"]')).toBeVisible()
    
    // Modify rule name
    const currentName = await page.locator('[data-testid="rule-name"]').inputValue()
    await page.fill('[data-testid="rule-name"]', currentName + ' (Modified by E2E)')
    
    await page.click('[data-testid="save-rule-button"]')
    
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(ruleRow).toContainText('(Modified by E2E)')
  })

  test('should delete business rule with confirmation', async () => {
    await page.goto('/admin/business-time-rules')
    
    // Create a rule to delete
    await page.click('[data-testid="add-rule-button"]')
    await page.fill('[data-testid="rule-name"]', 'E2E Test Rule to Delete')
    await page.click('[data-testid="rule-type-select"]')
    await page.click('[data-testid="rule-type-option"][data-value="working_hours"]')
    await page.fill('[data-testid="start-time"]', '10:00')
    await page.fill('[data-testid="end-time"]', '16:00')
    await page.check('[data-testid="weekday-checkbox"][data-day="0"]')
    await page.fill('[data-testid="priority"]', '5')
    await page.click('[data-testid="create-rule-button"]')
    
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Now delete the rule
    const ruleToDelete = page.locator('[data-testid="rule-row"]').filter({ hasText: 'E2E Test Rule to Delete' })
    await ruleToDelete.locator('[data-testid="delete-rule-button"]').click()
    
    // Should show confirmation dialog
    await expect(page.locator('[data-testid="delete-confirmation"]')).toBeVisible()
    await page.click('[data-testid="confirm-delete-button"]')
    
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    
    // Rule should be removed from table
    await expect(ruleToDelete).not.toBeVisible()
  })

  test('should manage venue settings', async () => {
    await page.click('[data-testid="admin-menu"]')
    await page.click('[data-testid="venue-management-link"]')
    await expect(page).toHaveURL('/admin/venues')
    
    // Should show venue list
    await expect(page.locator('[data-testid="venues-table"]')).toBeVisible()
    
    // Edit venue capacity
    const venueRow = page.locator('[data-testid="venue-row"]').first()
    await venueRow.locator('[data-testid="edit-venue-button"]').click()
    
    await expect(page.locator('[data-testid="edit-venue-modal"]')).toBeVisible()
    
    // Change capacity
    await page.fill('[data-testid="venue-capacity"]', '3')
    await page.fill('[data-testid="venue-description"]', 'E2E Test - Updated venue capacity')
    
    await page.click('[data-testid="save-venue-button"]')
    
    await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
    await expect(venueRow.locator('[data-testid="venue-capacity"]')).toContainText('3')
  })

  test('should view approval statistics', async () => {
    await page.click('[data-testid="admin-menu"]')
    await page.click('[data-testid="approval-statistics-link"]')
    await expect(page).toHaveURL('/admin/approval-statistics')
    
    // Should show statistics dashboard
    await expect(page.locator('[data-testid="statistics-dashboard"]')).toBeVisible()
    
    // Should show key metrics
    await expect(page.locator('[data-testid="total-reservations"]')).toBeVisible()
    await expect(page.locator('[data-testid="pending-approvals"]')).toBeVisible()
    await expect(page.locator('[data-testid="approval-rate"]')).toBeVisible()
    
    // Should show charts
    await expect(page.locator('[data-testid="approval-trends-chart"]')).toBeVisible()
    await expect(page.locator('[data-testid="device-usage-chart"]')).toBeVisible()
    
    // Test date range filter
    await page.click('[data-testid="date-range-picker"]')
    await page.click('[data-testid="last-30-days"]')
    
    // Charts should update
    await expect(page.locator('[data-testid="loading-indicator"]')).toBeVisible()
    await expect(page.locator('[data-testid="loading-indicator"]')).not.toBeVisible()
  })

  test('should handle bulk approval operations', async () => {
    await page.goto('/admin/reservation-approvals')
    
    // Select multiple pending reservations
    const pendingReservations = page.locator('[data-testid="reservation-item"][data-status="pending"]')
    const count = await pendingReservations.count()
    
    if (count >= 2) {
      // Select first two reservations
      await pendingReservations.nth(0).locator('[data-testid="select-checkbox"]').check()
      await pendingReservations.nth(1).locator('[data-testid="select-checkbox"]').check()
      
      // Bulk actions should appear
      await expect(page.locator('[data-testid="bulk-actions"]')).toBeVisible()
      
      // Bulk approve
      await page.click('[data-testid="bulk-approve-button"]')
      
      // Should show bulk approval modal
      await expect(page.locator('[data-testid="bulk-approval-modal"]')).toBeVisible()
      await page.fill('[data-testid="bulk-approval-notes"]', 'E2E Test - Bulk approval')
      await page.click('[data-testid="confirm-bulk-approve"]')
      
      // Should show success message
      await expect(page.locator('[data-testid="success-message"]')).toBeVisible()
      await expect(page.locator('[data-testid="success-message"]')).toContainText('2 reservations approved')
    }
  })

  test('should export approval data', async () => {
    await page.goto('/admin/approval-statistics')
    
    // Test data export
    await page.click('[data-testid="export-data-button"]')
    await page.click('[data-testid="export-csv"]')
    
    // Should trigger download
    const downloadPromise = page.waitForEvent('download')
    await page.click('[data-testid="confirm-export"]')
    const download = await downloadPromise
    
    // Verify download
    expect(download.suggestedFilename()).toContain('approval-statistics')
    expect(download.suggestedFilename()).toContain('.csv')
  })
})