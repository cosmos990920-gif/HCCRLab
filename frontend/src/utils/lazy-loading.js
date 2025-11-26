// Lazy loading with Intersection Observer
class LazyImageLoader {
  constructor() {
    this.imageObserver = null
    this.init()
  }

  init() {
    if ('IntersectionObserver' in window) {
      this.imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            this.loadImage(entry.target)
            observer.unobserve(entry.target)
          }
        })
      }, {
        rootMargin: '50px 0px',
        threshold: 0.01
      })
    }

    this.observeImages()
  }

  observeImages() {
    const lazyImages = document.querySelectorAll('img[data-src], picture source[data-srcset]')
    
    if (this.imageObserver) {
      lazyImages.forEach(img => this.imageObserver.observe(img))
    } else {
      // Fallback for browsers without IntersectionObserver
      lazyImages.forEach(img => this.loadImage(img))
    }
  }

  loadImage(element) {
    if (element.tagName === 'IMG') {
      if (element.dataset.src) {
        element.src = element.dataset.src
        element.removeAttribute('data-src')
      }
      if (element.dataset.srcset) {
        element.srcset = element.dataset.srcset
        element.removeAttribute('data-srcset')
      }
    } else if (element.tagName === 'SOURCE') {
      if (element.dataset.srcset) {
        element.srcset = element.dataset.srcset
        element.removeAttribute('data-srcset')
      }
    }

    element.classList.add('loaded')
    
    // Handle loading states
    element.addEventListener('load', () => {
      element.classList.remove('image-loading')
    })
    
    element.addEventListener('error', () => {
      element.classList.add('image-error')
      console.warn('Failed to load image:', element.src || element.srcset)
    })
  }

  // Method to manually trigger loading for specific images
  loadImageNow(selector) {
    const elements = document.querySelectorAll(selector)
    elements.forEach(element => this.loadImage(element))
  }
}

// Initialize lazy loading when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    window.lazyImageLoader = new LazyImageLoader()
  })
} else {
  window.lazyImageLoader = new LazyImageLoader()
}