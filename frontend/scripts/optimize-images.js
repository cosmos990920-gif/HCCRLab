#!/usr/bin/env node

/**
 * Image optimization script
 * Optimizes images for better performance across different browsers
 */

const fs = require('fs')
const path = require('path')

/**
 * Image optimization recommendations
 */
const IMAGE_OPTIMIZATION = {
  formats: {
    webp: {
      support: ['Chrome 23+', 'Firefox 65+', 'Edge 18+', 'Safari 14+'],
      benefits: 'Up to 35% smaller than JPEG',
      fallback: 'JPEG/PNG'
    },
    avif: {
      support: ['Chrome 85+', 'Firefox 93+'],
      benefits: 'Up to 50% smaller than JPEG',
      fallback: 'WebP or JPEG/PNG'
    },
    jpeg: {
      support: 'Universal',
      benefits: 'Good compression for photos',
      fallback: 'None needed'
    },
    png: {
      support: 'Universal',
      benefits: 'Lossless, good for graphics',
      fallback: 'None needed'
    },
    svg: {
      support: 'IE9+',
      benefits: 'Scalable, small file size',
      fallback: 'PNG for complex graphics'
    }
  },
  
  sizes: {
    thumbnail: { width: 150, height: 150 },
    small: { width: 300, height: 300 },
    medium: { width: 600, height: 600 },
    large: { width: 1200, height: 1200 },
    hero: { width: 1920, height: 1080 }
  },
  
  quality: {
    jpeg: 85,
    webp: 80,
    avif: 75
  }
}

/**
 * Generate responsive image HTML
 */
function generateResponsiveImageHTML(imageName, alt, sizes = '100vw') {
  const baseName = path.parse(imageName).name
  const ext = path.parse(imageName).ext
  
  return `
<!-- Responsive image with modern format support -->
<picture>
  <!-- AVIF format for modern browsers -->
  <source 
    srcset="
      /images/${baseName}-small.avif 300w,
      /images/${baseName}-medium.avif 600w,
      /images/${baseName}-large.avif 1200w
    "
    sizes="${sizes}"
    type="image/avif"
  />
  
  <!-- WebP format for most modern browsers -->
  <source 
    srcset="
      /images/${baseName}-small.webp 300w,
      /images/${baseName}-medium.webp 600w,
      /images/${baseName}-large.webp 1200w
    "
    sizes="${sizes}"
    type="image/webp"
  />
  
  <!-- Fallback JPEG/PNG for older browsers -->
  <img 
    src="/images/${baseName}-medium${ext}"
    srcset="
      /images/${baseName}-small${ext} 300w,
      /images/${baseName}-medium${ext} 600w,
      /images/${baseName}-large${ext} 1200w
    "
    sizes="${sizes}"
    alt="${alt}"
    loading="lazy"
    decoding="async"
  />
</picture>
  `.trim()
}

/**
 * Generate CSS for responsive images
 */
function generateResponsiveImageCSS() {
  return `
/* Responsive image styles */
.responsive-image {
  max-width: 100%;
  height: auto;
  display: block;
}

.responsive-image img {
  width: 100%;
  height: auto;
  display: block;
}

/* Image loading states */
.image-loading {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  min-height: 200px;
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

/* Lazy loading intersection observer fallback */
.lazy-image {
  opacity: 0;
  transition: opacity 0.3s ease;
}

.lazy-image.loaded {
  opacity: 1;
}

/* High contrast mode */
@media (prefers-contrast: high) {
  .responsive-image img {
    filter: contrast(1.2);
  }
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  .image-loading {
    animation: none;
    background: #f0f0f0;
  }
  
  .lazy-image {
    transition: none;
  }
}

/* Print styles */
@media print {
  .responsive-image img {
    max-width: 100% !important;
    page-break-inside: avoid;
  }
}
  `.trim()
}

/**
 * Generate JavaScript for lazy loading
 */
function generateLazyLoadingJS() {
  return `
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
  `.trim()
}

/**
 * Generate image optimization guide
 */
function generateOptimizationGuide() {
  const guide = {
    formats: IMAGE_OPTIMIZATION.formats,
    sizes: IMAGE_OPTIMIZATION.sizes,
    quality: IMAGE_OPTIMIZATION.quality,
    
    recommendations: [
      {
        category: 'Format Selection',
        items: [
          'Use AVIF for modern browsers (Chrome 85+, Firefox 93+)',
          'Use WebP as fallback for most browsers',
          'Use JPEG/PNG as final fallback for older browsers',
          'Use SVG for simple graphics and icons'
        ]
      },
      {
        category: 'Size Optimization',
        items: [
          'Generate multiple sizes for responsive images',
          'Use appropriate quality settings (JPEG: 85%, WebP: 80%, AVIF: 75%)',
          'Compress images before uploading',
          'Consider using a CDN for automatic optimization'
        ]
      },
      {
        category: 'Loading Strategy',
        items: [
          'Use lazy loading for images below the fold',
          'Preload critical images above the fold',
          'Use appropriate loading and decoding attributes',
          'Implement proper fallbacks for failed loads'
        ]
      },
      {
        category: 'Performance',
        items: [
          'Use responsive images with srcset and sizes',
          'Optimize images for different screen densities',
          'Consider using blur-up or skeleton loading states',
          'Monitor Core Web Vitals impact'
        ]
      }
    ],
    
    tools: [
      'ImageOptim (Mac) - GUI image optimization',
      'TinyPNG - Online PNG/JPEG compression',
      'Squoosh - Google\'s web-based image optimizer',
      'Sharp (Node.js) - Programmatic image processing',
      'ImageMagick - Command-line image manipulation'
    ],
    
    testing: [
      'Test on different devices and screen sizes',
      'Verify fallbacks work in older browsers',
      'Check loading performance with slow connections',
      'Validate accessibility with screen readers',
      'Monitor image loading errors in production'
    ]
  }
  
  return guide
}

/**
 * Create image optimization files
 */
function createOptimizationFiles() {
  console.log('🖼️  Creating image optimization files...\n')
  
  const outputDir = path.join(__dirname, '../src/utils')
  
  // Ensure output directory exists
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }
  
  // Generate responsive image CSS
  const cssPath = path.join(outputDir, 'responsive-images.css')
  fs.writeFileSync(cssPath, generateResponsiveImageCSS())
  console.log(`✅ CSS file created: ${cssPath}`)
  
  // Generate lazy loading JavaScript
  const jsPath = path.join(outputDir, 'lazy-loading.js')
  fs.writeFileSync(jsPath, generateLazyLoadingJS())
  console.log(`✅ JavaScript file created: ${jsPath}`)
  
  // Generate optimization guide
  const guidePath = path.join(__dirname, '../image-optimization-guide.json')
  fs.writeFileSync(guidePath, JSON.stringify(generateOptimizationGuide(), null, 2))
  console.log(`✅ Optimization guide created: ${guidePath}`)
  
  // Generate example HTML
  const exampleHTML = `
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Responsive Image Examples</title>
  <link rel="stylesheet" href="src/utils/responsive-images.css">
</head>
<body>
  <h1>Responsive Image Examples</h1>
  
  <h2>Hero Image</h2>
  <div class="responsive-image">
    ${generateResponsiveImageHTML('hero-image.jpg', 'Cardiff University Campus', '100vw')}
  </div>
  
  <h2>Content Image</h2>
  <div class="responsive-image">
    ${generateResponsiveImageHTML('content-image.jpg', 'Students using equipment', '(max-width: 768px) 100vw, 50vw')}
  </div>
  
  <h2>Thumbnail Grid</h2>
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
    <div class="responsive-image">
      ${generateResponsiveImageHTML('device-1.jpg', 'Device 1', '200px')}
    </div>
    <div class="responsive-image">
      ${generateResponsiveImageHTML('device-2.jpg', 'Device 2', '200px')}
    </div>
    <div class="responsive-image">
      ${generateResponsiveImageHTML('device-3.jpg', 'Device 3', '200px')}
    </div>
  </div>
  
  <script src="src/utils/lazy-loading.js"></script>
</body>
</html>
  `.trim()
  
  const examplePath = path.join(__dirname, '../responsive-image-examples.html')
  fs.writeFileSync(examplePath, exampleHTML)
  console.log(`✅ Example HTML created: ${examplePath}`)
}

/**
 * Display optimization summary
 */
function displayOptimizationSummary() {
  console.log('\n📊 Image Optimization Summary')
  console.log('=============================\n')
  
  console.log('🎯 Recommended Formats:')
  Object.entries(IMAGE_OPTIMIZATION.formats).forEach(([format, info]) => {
    console.log(`  ${format.toUpperCase()}: ${info.benefits}`)
    console.log(`    Support: ${Array.isArray(info.support) ? info.support.join(', ') : info.support}`)
    console.log(`    Fallback: ${info.fallback}\n`)
  })
  
  console.log('📐 Recommended Sizes:')
  Object.entries(IMAGE_OPTIMIZATION.sizes).forEach(([size, dimensions]) => {
    console.log(`  ${size}: ${dimensions.width}x${dimensions.height}px`)
  })
  
  console.log('\n⚙️  Quality Settings:')
  Object.entries(IMAGE_OPTIMIZATION.quality).forEach(([format, quality]) => {
    console.log(`  ${format.toUpperCase()}: ${quality}%`)
  })
}

// Main execution
if (require.main === module) {
  console.log('🚀 Starting image optimization setup...\n')
  
  createOptimizationFiles()
  displayOptimizationSummary()
  
  console.log('\n✅ Image optimization setup complete!')
  console.log('\nNext steps:')
  console.log('1. Review the optimization guide')
  console.log('2. Implement responsive images in your components')
  console.log('3. Test lazy loading functionality')
  console.log('4. Optimize existing images using recommended tools')
  console.log('5. Monitor performance impact')
}

module.exports = {
  generateResponsiveImageHTML,
  generateResponsiveImageCSS,
  generateLazyLoadingJS,
  generateOptimizationGuide,
  createOptimizationFiles
}