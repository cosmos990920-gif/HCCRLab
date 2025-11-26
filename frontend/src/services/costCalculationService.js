/**
 * Cost Calculation Service for Computer Rentals
 * Handles complex pricing rules and calculations
 */

export class CostCalculationService {
  constructor() {
    // Default pricing rules - can be loaded from API
    this.pricingRules = {
      deliveryFee: 10.00,
      weekendSurcharge: 0.15, // 15% surcharge for weekend rentals
      longTermDiscount: {
        threshold: 7, // days
        discount: 0.10 // 10% discount for rentals 7+ days
      },
      earlyBirdDiscount: {
        hoursInAdvance: 48, // 48 hours
        discount: 0.05 // 5% discount for bookings 48+ hours in advance
      },
      peakSeasonSurcharge: {
        months: [9, 10, 11, 12, 1, 2], // Academic year months
        surcharge: 0.20 // 20% surcharge during peak season
      },
      taxRate: 0.20 // 20% VAT
    }
  }

  /**
   * Calculate comprehensive rental cost
   * @param {Object} params - Calculation parameters
   * @returns {Object} Detailed cost breakdown
   */
  calculateRentalCost(params) {
    const {
      computerType,
      startDate,
      endDate,
      deliveryMethod = 'pickup',
      specifications = {},
      userType = 'student' // student, staff, external
    } = params

    if (!computerType || !startDate || !endDate) {
      return null
    }

    const start = new Date(startDate)
    const end = new Date(endDate)
    const rentalDays = Math.ceil((end - start) / (1000 * 60 * 60 * 24))

    if (rentalDays <= 0) {
      return null
    }

    // Base cost calculation
    let dailyRate = computerType.dailyRate || 0
    let deposit = computerType.deposit || 0

    // Apply specification upgrades
    const specificationCost = this.calculateSpecificationUpgrades(specifications, computerType)
    dailyRate += specificationCost.dailyUpgrade

    // Calculate base subtotal
    let subtotal = dailyRate * rentalDays

    // Apply discounts and surcharges
    const discounts = this.calculateDiscounts(subtotal, rentalDays, start, userType)
    const surcharges = this.calculateSurcharges(subtotal, start, end)

    // Calculate delivery fee
    const deliveryFee = deliveryMethod === 'delivery' ? this.pricingRules.deliveryFee : 0

    // Calculate totals
    const totalDiscounts = discounts.reduce((sum, discount) => sum + discount.amount, 0)
    const totalSurcharges = surcharges.reduce((sum, surcharge) => sum + surcharge.amount, 0)
    
    const adjustedSubtotal = subtotal - totalDiscounts + totalSurcharges
    const preVatTotal = adjustedSubtotal + deliveryFee + deposit
    const vatAmount = adjustedSubtotal * this.pricingRules.taxRate
    const finalTotal = preVatTotal + vatAmount

    return {
      // Basic costs
      dailyRate: dailyRate.toFixed(2),
      rentalDays,
      baseSubtotal: subtotal.toFixed(2),
      
      // Specification upgrades
      specificationUpgrades: specificationCost.upgrades,
      specificationTotal: specificationCost.total.toFixed(2),
      
      // Adjustments
      discounts,
      surcharges,
      totalDiscounts: totalDiscounts.toFixed(2),
      totalSurcharges: totalSurcharges.toFixed(2),
      adjustedSubtotal: adjustedSubtotal.toFixed(2),
      
      // Additional fees
      deliveryFee: deliveryFee.toFixed(2),
      deposit: deposit.toFixed(2),
      vatAmount: vatAmount.toFixed(2),
      
      // Totals
      preVatTotal: preVatTotal.toFixed(2),
      finalTotal: finalTotal.toFixed(2),
      
      // Metadata
      calculatedAt: new Date().toISOString(),
      pricingVersion: '1.0'
    }
  }

  /**
   * Calculate specification upgrade costs
   * @param {Object} specifications - Selected specifications
   * @param {Object} computerType - Base computer type
   * @returns {Object} Specification cost breakdown
   */
  calculateSpecificationUpgrades(specifications, computerType) {
    const upgrades = []
    let totalUpgrade = 0
    let dailyUpgrade = 0

    // RAM upgrades
    if (specifications.ram && specifications.ram !== computerType.defaultRam) {
      const ramUpgrade = this.getRamUpgradeCost(specifications.ram, computerType.defaultRam)
      if (ramUpgrade.cost > 0) {
        upgrades.push({
          type: 'RAM',
          description: `Upgrade to ${specifications.ram}`,
          dailyCost: ramUpgrade.cost,
          totalCost: ramUpgrade.cost
        })
        dailyUpgrade += ramUpgrade.cost
      }
    }

    // CPU upgrades
    if (specifications.cpu && specifications.cpu !== computerType.defaultCpu) {
      const cpuUpgrade = this.getCpuUpgradeCost(specifications.cpu, computerType.defaultCpu)
      if (cpuUpgrade.cost > 0) {
        upgrades.push({
          type: 'CPU',
          description: `Upgrade to ${specifications.cpu}`,
          dailyCost: cpuUpgrade.cost,
          totalCost: cpuUpgrade.cost
        })
        dailyUpgrade += cpuUpgrade.cost
      }
    }

    // GPU upgrades
    if (specifications.gpu && specifications.gpu !== 'integrated') {
      const gpuUpgrade = this.getGpuUpgradeCost(specifications.gpu)
      if (gpuUpgrade.cost > 0) {
        upgrades.push({
          type: 'GPU',
          description: `Add ${specifications.gpu}`,
          dailyCost: gpuUpgrade.cost,
          totalCost: gpuUpgrade.cost
        })
        dailyUpgrade += gpuUpgrade.cost
      }
    }

    totalUpgrade = upgrades.reduce((sum, upgrade) => sum + upgrade.totalCost, 0)

    return {
      upgrades,
      dailyUpgrade,
      total: totalUpgrade
    }
  }

  /**
   * Calculate applicable discounts
   * @param {number} subtotal - Base subtotal
   * @param {number} rentalDays - Number of rental days
   * @param {Date} startDate - Rental start date
   * @param {string} userType - Type of user
   * @returns {Array} Array of discount objects
   */
  calculateDiscounts(subtotal, rentalDays, startDate, userType) {
    const discounts = []

    // Long-term rental discount
    if (rentalDays >= this.pricingRules.longTermDiscount.threshold) {
      const discount = subtotal * this.pricingRules.longTermDiscount.discount
      discounts.push({
        type: 'long_term',
        description: `${this.pricingRules.longTermDiscount.discount * 100}% discount for ${rentalDays}+ day rental`,
        amount: discount,
        percentage: this.pricingRules.longTermDiscount.discount
      })
    }

    // Early bird discount
    const hoursUntilStart = (startDate - new Date()) / (1000 * 60 * 60)
    if (hoursUntilStart >= this.pricingRules.earlyBirdDiscount.hoursInAdvance) {
      const discount = subtotal * this.pricingRules.earlyBirdDiscount.discount
      discounts.push({
        type: 'early_bird',
        description: `${this.pricingRules.earlyBirdDiscount.discount * 100}% early booking discount`,
        amount: discount,
        percentage: this.pricingRules.earlyBirdDiscount.discount
      })
    }

    // Student discount (if applicable)
    if (userType === 'student') {
      const discount = subtotal * 0.10 // 10% student discount
      discounts.push({
        type: 'student',
        description: '10% student discount',
        amount: discount,
        percentage: 0.10
      })
    }

    return discounts
  }

  /**
   * Calculate applicable surcharges
   * @param {number} subtotal - Base subtotal
   * @param {Date} startDate - Rental start date
   * @param {Date} endDate - Rental end date
   * @returns {Array} Array of surcharge objects
   */
  calculateSurcharges(subtotal, startDate, endDate) {
    const surcharges = []

    // Weekend surcharge
    if (this.includesWeekend(startDate, endDate)) {
      const surcharge = subtotal * this.pricingRules.weekendSurcharge
      surcharges.push({
        type: 'weekend',
        description: `${this.pricingRules.weekendSurcharge * 100}% weekend surcharge`,
        amount: surcharge,
        percentage: this.pricingRules.weekendSurcharge
      })
    }

    // Peak season surcharge
    if (this.isPeakSeason(startDate)) {
      const surcharge = subtotal * this.pricingRules.peakSeasonSurcharge.surcharge
      surcharges.push({
        type: 'peak_season',
        description: `${this.pricingRules.peakSeasonSurcharge.surcharge * 100}% peak season surcharge`,
        amount: surcharge,
        percentage: this.pricingRules.peakSeasonSurcharge.surcharge
      })
    }

    return surcharges
  }

  /**
   * Get RAM upgrade cost
   * @param {string} targetRam - Target RAM specification
   * @param {string} baseRam - Base RAM specification
   * @returns {Object} Upgrade cost information
   */
  getRamUpgradeCost(targetRam, baseRam = '8GB') {
    const ramCosts = {
      '8GB': 0,
      '16GB': 2.00,
      '32GB': 5.00,
      '64GB': 10.00
    }

    const baseCost = ramCosts[baseRam] || 0
    const targetCost = ramCosts[targetRam] || 0
    const upgradeCost = Math.max(0, targetCost - baseCost)

    return {
      cost: upgradeCost,
      description: `RAM upgrade from ${baseRam} to ${targetRam}`
    }
  }

  /**
   * Get CPU upgrade cost
   * @param {string} targetCpu - Target CPU specification
   * @param {string} baseCpu - Base CPU specification
   * @returns {Object} Upgrade cost information
   */
  getCpuUpgradeCost(targetCpu, baseCpu = 'Intel i5') {
    const cpuCosts = {
      'Intel i5': 0,
      'Intel i7': 3.00,
      'Intel i9': 6.00,
      'AMD Ryzen 5': 1.00,
      'AMD Ryzen 7': 4.00,
      'AMD Ryzen 9': 7.00
    }

    const baseCost = cpuCosts[baseCpu] || 0
    const targetCost = cpuCosts[targetCpu] || 0
    const upgradeCost = Math.max(0, targetCost - baseCost)

    return {
      cost: upgradeCost,
      description: `CPU upgrade from ${baseCpu} to ${targetCpu}`
    }
  }

  /**
   * Get GPU upgrade cost
   * @param {string} gpu - GPU specification
   * @returns {Object} Upgrade cost information
   */
  getGpuUpgradeCost(gpu) {
    const gpuCosts = {
      'integrated': 0,
      'nvidia_gtx': 5.00,
      'nvidia_rtx': 8.00,
      'amd_radeon': 4.00
    }

    const cost = gpuCosts[gpu] || 0

    return {
      cost,
      description: `GPU upgrade to ${gpu}`
    }
  }

  /**
   * Check if rental period includes weekend
   * @param {Date} startDate - Start date
   * @param {Date} endDate - End date
   * @returns {boolean} True if includes weekend
   */
  includesWeekend(startDate, endDate) {
    const start = new Date(startDate)
    const end = new Date(endDate)
    
    for (let date = new Date(start); date <= end; date.setDate(date.getDate() + 1)) {
      const dayOfWeek = date.getDay()
      if (dayOfWeek === 0 || dayOfWeek === 6) { // Sunday or Saturday
        return true
      }
    }
    
    return false
  }

  /**
   * Check if date is in peak season
   * @param {Date} date - Date to check
   * @returns {boolean} True if in peak season
   */
  isPeakSeason(date) {
    const month = date.getMonth() + 1 // getMonth() returns 0-11
    return this.pricingRules.peakSeasonSurcharge.months.includes(month)
  }

  /**
   * Update pricing rules
   * @param {Object} newRules - New pricing rules
   */
  updatePricingRules(newRules) {
    this.pricingRules = { ...this.pricingRules, ...newRules }
  }

  /**
   * Get current pricing rules
   * @returns {Object} Current pricing rules
   */
  getPricingRules() {
    return { ...this.pricingRules }
  }
}

// Create singleton instance
export const costCalculationService = new CostCalculationService()

// Export default instance
export default costCalculationService