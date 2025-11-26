// Reservation Quick Actions
(function() {
    'use strict';
    
    // Get CSRF token from multiple sources
    function getCSRFToken() {
        // Try to get from cookie first
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, 10) === 'csrftoken=') {
                    cookieValue = decodeURIComponent(cookie.substring(10));
                    break;
                }
            }
        }
        
        // If not in cookie, try to get from input field
        if (!cookieValue) {
            const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
            if (csrfInput) {
                cookieValue = csrfInput.value;
            }
        }
        
        return cookieValue;
    }
    
    // Quick action handler
    window.quickAction = function(event, url, action, reservationId) {
        event.preventDefault();
        event.stopPropagation();
        
        const button = event.currentTarget;
        const originalText = button.textContent;
        const row = button.closest('tr');
        
        // Confirm action
        const actionText = action === 'approve' ? 'approve' : 'reject';
        if (!confirm(`Are you sure you want to ${actionText} this reservation?`)) {
            return;
        }
        
        // Show loading state
        button.textContent = '⟳ Loading...';
        button.disabled = true;
        button.style.opacity = '0.6';
        
        // Get CSRF token
        const csrftoken = getCSRFToken();
        
        if (!csrftoken) {
            console.error('CSRF token not found');
            alert('Security token not found. Please refresh the page.');
            button.textContent = originalText;
            button.disabled = false;
            button.style.opacity = '1';
            return;
        }
        
        // Make AJAX request
        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest',
            },
            credentials: 'same-origin'
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                console.log('Success response:', data);
                
                // Find status badge - try multiple selectors
                // Django Admin adds a checkbox column, so status is usually 7th column
                let statusCell = row.querySelector('td:nth-child(7)'); // Try with checkbox column
                if (!statusCell || !statusCell.querySelector('.badge')) {
                    statusCell = row.querySelector('td:nth-child(6)'); // Try without checkbox
                }
                
                // Update status badge
                if (statusCell) {
                    const badge = statusCell.querySelector('.badge');
                    if (badge) {
                        console.log('Updating badge:', badge);
                        if (action === 'approve') {
                            badge.className = 'badge badge-success';
                            badge.textContent = 'Approved';
                        } else {
                            badge.className = 'badge badge-danger';
                            badge.textContent = 'Rejected';
                        }
                    } else {
                        console.warn('Badge not found in status cell');
                    }
                } else {
                    console.warn('Status cell not found');
                }
                
                // Update actions column
                const actionsCell = row.querySelector('td:last-child');
                if (actionsCell) {
                    console.log('Updating actions cell:', actionsCell);
                    if (action === 'approve') {
                        actionsCell.innerHTML = '<span style="color: #28a745;">✓ Approved</span>';
                    } else {
                        actionsCell.innerHTML = '<span style="color: #dc3545;">✗ Rejected</span>';
                    }
                } else {
                    console.warn('Actions cell not found');
                }
                
                // Show success message
                const messageDiv = document.createElement('div');
                messageDiv.className = 'messagelist';
                messageDiv.innerHTML = `
                    <div class="success">
                        <span class="icon">✓</span>
                        ${data.message}
                    </div>
                `;
                const content = document.querySelector('.content');
                if (content) {
                    content.insertBefore(messageDiv, content.firstChild);
                    setTimeout(() => messageDiv.remove(), 5000);
                } else {
                    // Fallback: show alert if content div not found
                    alert(data.message);
                }
            } else {
                // Restore button on error
                button.textContent = originalText;
                button.disabled = false;
                button.style.opacity = '1';
                alert('Error: ' + (data.error || 'Failed to process action'));
            }
        })
        .catch(error => {
            // Restore button on error
            button.textContent = originalText;
            button.disabled = false;
            button.style.opacity = '1';
            console.error('Error:', error);
            alert('Failed to process action. Please try again.');
        });
    };
})();
