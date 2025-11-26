/**
 * Debounce utility function
 * Delays the execution of a function until after a specified delay
 * @param {Function} func - Function to debounce
 * @param {number} delay - Delay in milliseconds
 * @returns {Function} Debounced function
 */
export function debounce(func, delay = 300) {
  let timeoutId
  
  return function debounced(...args) {
    // Clear the previous timeout
    clearTimeout(timeoutId)
    
    // Set a new timeout
    timeoutId = setTimeout(() => {
      func.apply(this, args)
    }, delay)
  }
}

export default debounce