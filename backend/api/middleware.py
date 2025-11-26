"""
Custom middleware for enhanced authentication and activity tracking
"""

import logging
import time
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.core.cache import cache
from .models import UserActivity

User = get_user_model()
logger = logging.getLogger(__name__)


class ActivityTrackingMiddleware:
    """
    Middleware to track user activities and API access
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
        # Paths to track
        self.tracked_paths = [
            '/api/devices/',
            '/api/reservations/',
            '/api/feedback/',
            '/api/users/profile/',
        ]
        
        # Paths to exclude from tracking
        self.excluded_paths = [
            '/api/users/activity/',  # Avoid recursive tracking
            '/api/auth/refresh/',    # Too frequent
            '/admin/',
            '/static/',
            '/media/',
        ]
    
    def __call__(self, request):
        # Record start time
        start_time = time.time()
        
        # Process the request
        response = self.get_response(request)
        
        # Track activity if conditions are met
        if self.should_track_activity(request, response):
            self.track_activity(request, response, start_time)
        
        return response
    
    def should_track_activity(self, request, response):
        """Determine if this request should be tracked"""
        # Only track authenticated users
        if not request.user.is_authenticated:
            return False
        
        # Check if path should be excluded
        for excluded_path in self.excluded_paths:
            if request.path.startswith(excluded_path):
                return False
        
        # Track API endpoints
        if request.path.startswith('/api/'):
            return True
        
        # Track specific paths
        for tracked_path in self.tracked_paths:
            if request.path.startswith(tracked_path):
                return True
        
        return False
    
    def track_activity(self, request, response, start_time):
        """Track the user activity"""
        try:
            # Calculate response time
            response_time = time.time() - start_time
            
            # Get client information
            ip_address = self.get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            # Determine activity type based on request
            activity_type = self.determine_activity_type(request)
            
            # Create activity record
            UserActivity.objects.create(
                user=request.user,
                activity_type=activity_type,
                description=f"{request.method} {request.path}",
                ip_address=ip_address,
                user_agent=user_agent,
                details={
                    'method': request.method,
                    'path': request.path,
                    'status_code': response.status_code,
                    'response_time_ms': round(response_time * 1000, 2),
                    'query_params': dict(request.GET),
                    'content_length': len(getattr(response, 'content', b'')),
                }
            )
            
        except Exception as e:
            logger.error(f"Error tracking activity: {str(e)}")
    
    def determine_activity_type(self, request):
        """Determine the type of activity based on the request"""
        path = request.path.lower()
        method = request.method.upper()
        
        if '/devices/' in path:
            return 'device_view' if method == 'GET' else 'device_action'
        elif '/reservations/' in path:
            if method == 'POST':
                return 'reservation_create'
            elif method in ['PUT', 'PATCH']:
                return 'reservation_update'
            elif method == 'DELETE':
                return 'reservation_cancel'
            else:
                return 'reservation_view'
        elif '/feedback/' in path:
            return 'feedback_submit' if method == 'POST' else 'feedback_view'
        elif '/profile/' in path:
            return 'profile_update' if method in ['PUT', 'PATCH'] else 'profile_view'
        else:
            return 'api_access'
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SecurityMiddleware:
    """
    Enhanced security middleware for additional protection
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
        # Rate limiting settings
        self.rate_limit_window = 300  # 5 minutes
        self.max_requests_per_window = 100
        self.max_failed_logins = 5
        self.failed_login_window = 900  # 15 minutes
    
    def __call__(self, request):
        # Rate limiting disabled for this project per requirements
        
        # Check for suspicious activity
        if self.is_suspicious_request(request):
            logger.warning(f"Suspicious request detected from {self.get_client_ip(request)}: {request.path}")
        
        response = self.get_response(request)
        
        # Track failed login attempts
        if self.is_failed_login(request, response):
            self.track_failed_login(request)
        
        # Add security headers
        self.add_security_headers(response)
        
        return response
    
    def check_rate_limit(self, request):
        """Check if request exceeds rate limit"""
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            # Rate limit by IP for unauthenticated requests
            key = f"rate_limit_ip_{self.get_client_ip(request)}"
        else:
            # Rate limit by user for authenticated requests
            key = f"rate_limit_user_{request.user.id}"
        
        try:
            current_requests = cache.get(key, 0)
            
            if current_requests >= self.max_requests_per_window:
                return False
            
            # Increment counter
            cache.set(key, current_requests + 1, self.rate_limit_window)
            return True
            
        except Exception as e:
            logger.error(f"Rate limiting error: {str(e)}")
            return True  # Allow request if rate limiting fails
    
    def is_suspicious_request(self, request):
        """Detect potentially suspicious requests"""
        path = request.path.lower()
        
        # Allow legitimate Django admin paths
        if path.startswith('/admin/') or path.startswith('/api/admin/'):
            return False
        
        suspicious_patterns = [
            'admin', 'wp-admin', 'phpmyadmin', '.env', 'config',
            'backup', 'database', 'sql', 'shell', 'cmd'
        ]
        
        return any(pattern in path for pattern in suspicious_patterns)
    
    def is_failed_login(self, request, response):
        """Check if this was a failed login attempt"""
        return (
            request.path in ['/api/auth/login/'] and
            response.status_code in [400, 401, 403]
        )
    
    def track_failed_login(self, request):
        """Track failed login attempts"""
        ip_address = self.get_client_ip(request)
        key = f"failed_logins_{ip_address}"
        
        try:
            failed_attempts = cache.get(key, 0)
            cache.set(key, failed_attempts + 1, self.failed_login_window)
            
            # Log suspicious activity
            if failed_attempts >= self.max_failed_logins:
                logger.warning(f"Multiple failed login attempts from IP: {ip_address}")
                
        except Exception as e:
            logger.error(f"Error tracking failed login: {str(e)}")
    
    def add_security_headers(self, response):
        """Add security headers to response"""
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Referrer policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Content Security Policy (basic)
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';"
        
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SessionSecurityMiddleware:
    """
    Middleware for enhanced session security
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.session_timeout = 3600  # 1 hour
        self.max_concurrent_sessions = 5
    
    def __call__(self, request):
        # Check session security for authenticated users
        if hasattr(request, 'user') and request.user.is_authenticated:
            self.check_session_security(request)
        
        response = self.get_response(request)
        
        # Update session activity
        if hasattr(request, 'user') and request.user.is_authenticated:
            self.update_session_activity(request)
        
        return response
    
    def check_session_security(self, request):
        """Check session security"""
        session = request.session
        
        # Check for session hijacking (IP change)
        current_ip = self.get_client_ip(request)
        session_ip = session.get('ip_address')
        
        if session_ip and session_ip != current_ip:
            logger.warning(f"Session IP change detected for user {request.user.id}: {session_ip} -> {current_ip}")
            # Could implement stricter security here
        
        # Check session timeout
        last_activity = session.get('last_activity')
        if last_activity:
            from datetime import datetime
            last_activity_time = datetime.fromisoformat(last_activity)
            if (timezone.now() - last_activity_time).total_seconds() > self.session_timeout:
                # Session expired
                session.flush()
                logger.info(f"Session expired for user {request.user.id}")
    
    def update_session_activity(self, request):
        """Update session activity timestamp"""
        request.session['last_activity'] = timezone.now().isoformat()
        request.session['ip_address'] = self.get_client_ip(request)
        request.session['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class APIVersioningMiddleware:
    """
    Middleware for API versioning and deprecation warnings
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.current_version = 'v1'
        self.deprecated_versions = []
        self.sunset_versions = []
    
    def __call__(self, request):
        # Extract API version from request
        api_version = self.get_api_version(request)
        
        response = self.get_response(request)
        
        # Add versioning headers
        if request.path.startswith('/api/'):
            response['API-Version'] = self.current_version
            
            if api_version in self.deprecated_versions:
                response['Deprecation'] = 'true'
                response['Sunset'] = 'Sat, 31 Dec 2024 23:59:59 GMT'  # Example sunset date
            
            if api_version in self.sunset_versions:
                response['Sunset'] = 'true'
        
        return response
    
    def get_api_version(self, request):
        """Extract API version from request"""
        # Check header first
        version = request.META.get('HTTP_API_VERSION')
        if version:
            return version
        
        # Check URL path
        if '/api/v' in request.path:
            try:
                version = request.path.split('/api/v')[1].split('/')[0]
                return f'v{version}'
            except IndexError:
                pass
        
        # Default to current version
        return self.current_version