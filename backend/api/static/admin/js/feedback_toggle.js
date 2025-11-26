// Feedback Read Status Toggle
(function() {
    'use strict';
    
    // Get CSRF token from cookie
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Toggle read status
    window.toggleReadStatus = function(event, feedbackId) {
        event.preventDefault();
        event.stopPropagation();
        
        const link = event.currentTarget;
        const badge = link.querySelector('.badge');
        const originalText = badge.textContent;
        
        // Show loading state
        badge.textContent = '⟳ Loading...';
        badge.className = 'badge badge-secondary';
        link.style.pointerEvents = 'none';
        
        // Get CSRF token
        const csrftoken = getCookie('csrftoken');
        
        // Make AJAX request
        fetch(`/admin/api/feedback/toggle-read/${feedbackId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update badge
                if (data.is_read) {
                    badge.textContent = '✓ Read';
                    badge.className = 'badge badge-success';
                } else {
                    badge.textContent = '○ Unread';
                    badge.className = 'badge badge-warning';
                }
                
                // Show success message (optional)
                if (typeof django !== 'undefined' && django.jQuery) {
                    django.jQuery(document).trigger('admin-message', {
                        level: 'success',
                        message: `Feedback marked as ${data.message}`
                    });
                }
            } else {
                // Restore original state on error
                badge.textContent = originalText;
                badge.className = originalText.includes('Read') ? 'badge badge-success' : 'badge badge-warning';
                alert('Error: ' + (data.error || 'Failed to update status'));
            }
        })
        .catch(error => {
            // Restore original state on error
            badge.textContent = originalText;
            badge.className = originalText.includes('Read') ? 'badge badge-success' : 'badge badge-warning';
            console.error('Error:', error);
            alert('Failed to update read status. Please try again.');
        })
        .finally(() => {
            link.style.pointerEvents = 'auto';
        });
    };
    
    // Add hover effect
    document.addEventListener('DOMContentLoaded', function() {
        const style = document.createElement('style');
        style.textContent = `
            .read-status-toggle:hover .badge {
                opacity: 0.8;
                transform: scale(1.05);
                transition: all 0.2s ease;
            }
        `;
        document.head.appendChild(style);
    });
})();
