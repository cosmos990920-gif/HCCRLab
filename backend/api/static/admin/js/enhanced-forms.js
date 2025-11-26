// Enhanced form JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    // Auto-adjust textarea height
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(function(textarea) {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    });
    
    // Enhanced form validation (skip forms with novalidate to avoid interfering with Django Admin native submission)
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        if (form.hasAttribute('novalidate')) {
            return; // Don't intercept Admin forms
        }
        form.addEventListener('submit', function(e) {
            // If browser native validation fails, prevent submission and show message
            if (typeof form.checkValidity === 'function' && !form.checkValidity()) {
                e.preventDefault();
                if (typeof form.reportValidity === 'function') {
                    form.reportValidity();
                } else {
                    alert('Please fill in all required fields');
                }
            }
        });
    });
    
    // Add save prompts (don't interfere with Django Admin form default submission)
    const saveButtons = document.querySelectorAll('input[type="submit"]');
    saveButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            const form = button.closest('form');
            // Admin forms generally have novalidate, avoid disabling button at click stage to prevent blocking default submission
            if (form && form.hasAttribute('novalidate')) {
                // Only update visual prompt, don't set disabled
                this.value = 'Saving...';
                setTimeout(() => {
                    this.value = 'Save';
                }, 2000);
                return;
            }
            // Non-Admin forms can safely show prompt and briefly disable to prevent duplicate clicks
            this.value = 'Saving...';
            this.disabled = true;
            setTimeout(() => {
                this.disabled = false;
                this.value = 'Save';
            }, 2000);
        });
    });
});