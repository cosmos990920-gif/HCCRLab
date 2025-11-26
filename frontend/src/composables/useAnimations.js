// Animation and micro-interaction composable

import { ref, onMounted, onUnmounted } from 'vue'

/**
 * Composable for managing animations and micro-interactions
 */
export function useAnimations() {
    const prefersReducedMotion = ref(false)
    const animationDuration = ref(300)

    // Check for reduced motion preference
    const checkReducedMotion = () => {
        if (typeof window !== 'undefined') {
            const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
            prefersReducedMotion.value = mediaQuery.matches

            // Listen for changes
            const handleChange = (e) => {
                prefersReducedMotion.value = e.matches
                animationDuration.value = e.matches ? 0 : 300
            }

            mediaQuery.addEventListener('change', handleChange)

            return () => {
                mediaQuery.removeEventListener('change', handleChange)
            }
        }
        return () => { }
    }

    onMounted(() => {
        const cleanup = checkReducedMotion()
        onUnmounted(cleanup)
    })

    /**
     * Animate element entrance
     * @param {HTMLElement} element - Element to animate
     * @param {string} animation - Animation type
     */
    const animateIn = (element, animation = 'fadeIn') => {
        if (!element || prefersReducedMotion.value) return

        const animations = {
            fadeIn: [
                { opacity: 0, transform: 'translateY(20px)' },
                { opacity: 1, transform: 'translateY(0)' }
            ],
            slideIn: [
                { transform: 'translateX(-100%)' },
                { transform: 'translateX(0)' }
            ],
            scaleIn: [
                { transform: 'scale(0.8)', opacity: 0 },
                { transform: 'scale(1)', opacity: 1 }
            ],
            bounceIn: [
                { transform: 'scale(0.3)', opacity: 0 },
                { transform: 'scale(1.05)', opacity: 0.8 },
                { transform: 'scale(1)', opacity: 1 }
            ]
        }

        const keyframes = animations[animation] || animations.fadeIn

        element.animate(keyframes, {
            duration: animationDuration.value,
            easing: 'cubic-bezier(0.4, 0, 0.2, 1)',
            fill: 'forwards'
        })
    }

    /**
     * Animate element exit
     * @param {HTMLElement} element - Element to animate
     * @param {string} animation - Animation type
     * @returns {Promise} Promise that resolves when animation completes
     */
    const animateOut = (element, animation = 'fadeOut') => {
        if (!element || prefersReducedMotion.value) {
            return Promise.resolve()
        }

        const animations = {
            fadeOut: [
                { opacity: 1, transform: 'translateY(0)' },
                { opacity: 0, transform: 'translateY(-20px)' }
            ],
            slideOut: [
                { transform: 'translateX(0)' },
                { transform: 'translateX(100%)' }
            ],
            scaleOut: [
                { transform: 'scale(1)', opacity: 1 },
                { transform: 'scale(0.8)', opacity: 0 }
            ]
        }

        const keyframes = animations[animation] || animations.fadeOut

        return element.animate(keyframes, {
            duration: animationDuration.value,
            easing: 'cubic-bezier(0.4, 0, 0.2, 1)',
            fill: 'forwards'
        }).finished
    }

    /**
     * Stagger animations for multiple elements
     * @param {NodeList|Array} elements - Elements to animate
     * @param {string} animation - Animation type
     * @param {number} delay - Delay between animations in ms
     */
    const staggerIn = (elements, animation = 'fadeIn', delay = 100) => {
        if (!elements || prefersReducedMotion.value) return

        Array.from(elements).forEach((element, index) => {
            setTimeout(() => {
                animateIn(element, animation)
            }, index * delay)
        })
    }

    /**
     * Pulse animation for attention
     * @param {HTMLElement} element - Element to animate
     * @param {number} intensity - Pulse intensity (0-1)
     */
    const pulse = (element, intensity = 0.1) => {
        if (!element || prefersReducedMotion.value) return

        const scale = 1 + intensity
        element.animate([
            { transform: 'scale(1)' },
            { transform: `scale(${scale})` },
            { transform: 'scale(1)' }
        ], {
            duration: 600,
            easing: 'ease-in-out'
        })
    }

    /**
     * Shake animation for errors
     * @param {HTMLElement} element - Element to animate
     */
    const shake = (element) => {
        if (!element || prefersReducedMotion.value) return

        element.animate([
            { transform: 'translateX(0)' },
            { transform: 'translateX(-10px)' },
            { transform: 'translateX(10px)' },
            { transform: 'translateX(-10px)' },
            { transform: 'translateX(10px)' },
            { transform: 'translateX(0)' }
        ], {
            duration: 500,
            easing: 'ease-in-out'
        })
    }

    /**
     * Ripple effect for buttons
     * @param {Event} event - Click event
     * @param {HTMLElement} element - Button element
     */
    const ripple = (event, element) => {
        if (!element || prefersReducedMotion.value) return

        const rect = element.getBoundingClientRect()
        const size = Math.max(rect.width, rect.height)
        const x = event.clientX - rect.left - size / 2
        const y = event.clientY - rect.top - size / 2

        const rippleElement = document.createElement('span')
        rippleElement.style.cssText = `
      position: absolute;
      width: ${size}px;
      height: ${size}px;
      left: ${x}px;
      top: ${y}px;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 50%;
      pointer-events: none;
      transform: scale(0);
      z-index: 1;
    `

        element.style.position = 'relative'
        element.style.overflow = 'hidden'
        element.appendChild(rippleElement)

        rippleElement.animate([
            { transform: 'scale(0)', opacity: 1 },
            { transform: 'scale(1)', opacity: 0 }
        ], {
            duration: 600,
            easing: 'ease-out'
        }).addEventListener('finish', () => {
            rippleElement.remove()
        })
    }

    /**
     * Smooth height transition
     * @param {HTMLElement} element - Element to animate
     * @param {number} targetHeight - Target height in pixels
     */
    const smoothHeight = (element, targetHeight) => {
        if (!element || prefersReducedMotion.value) {
            element.style.height = `${targetHeight}px`
            return Promise.resolve()
        }

        const currentHeight = element.offsetHeight

        return element.animate([
            { height: `${currentHeight}px` },
            { height: `${targetHeight}px` }
        ], {
            duration: animationDuration.value,
            easing: 'cubic-bezier(0.4, 0, 0.2, 1)',
            fill: 'forwards'
        }).finished
    }

    /**
     * Loading spinner animation
     * @param {HTMLElement} element - Element to animate
     */
    const spin = (element) => {
        if (!element) return

        if (prefersReducedMotion.value) {
            // Show static loading indicator for reduced motion
            element.style.opacity = '0.6'
            return
        }

        const animation = element.animate([
            { transform: 'rotate(0deg)' },
            { transform: 'rotate(360deg)' }
        ], {
            duration: 1000,
            iterations: Infinity,
            easing: 'linear'
        })

        return () => animation.cancel()
    }

    /**
     * Typewriter effect for text
     * @param {HTMLElement} element - Element containing text
     * @param {string} text - Text to type
     * @param {number} speed - Typing speed in ms per character
     */
    const typewriter = async (element, text, speed = 50) => {
        if (!element || prefersReducedMotion.value) {
            element.textContent = text
            return
        }

        element.textContent = ''

        for (let i = 0; i < text.length; i++) {
            element.textContent += text[i]
            await new Promise(resolve => setTimeout(resolve, speed))
        }
    }

    /**
     * Parallax scroll effect
     * @param {HTMLElement} element - Element to animate
     * @param {number} speed - Parallax speed (0-1)
     */
    const parallax = (element, speed = 0.5) => {
        if (!element || prefersReducedMotion.value) return

        const handleScroll = () => {
            const scrolled = window.pageYOffset
            const rate = scrolled * -speed
            element.style.transform = `translateY(${rate}px)`
        }

        window.addEventListener('scroll', handleScroll)

        return () => {
            window.removeEventListener('scroll', handleScroll)
        }
    }

    return {
        prefersReducedMotion,
        animationDuration,
        animateIn,
        animateOut,
        staggerIn,
        pulse,
        shake,
        ripple,
        smoothHeight,
        spin,
        typewriter,
        parallax
    }
}

/**
 * Vue directive for entrance animations
 */
export const vAnimateIn = {
    mounted(el, binding) {
        const { animateIn } = useAnimations()
        const animation = binding.value || 'fadeIn'

        // Use Intersection Observer for performance
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateIn(entry.target, animation)
                    observer.unobserve(entry.target)
                }
            })
        }, {
            threshold: 0.1,
            rootMargin: '50px'
        })

        observer.observe(el)
    }
}

/**
 * Vue directive for ripple effect
 */
export const vRipple = {
    mounted(el) {
        const { ripple } = useAnimations()

        el.addEventListener('click', (event) => {
            ripple(event, el)
        })
    }
}