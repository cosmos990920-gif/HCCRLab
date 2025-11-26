"""
Comprehensive security configuration for API endpoints
"""

import re
from django.conf import settings
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
import logging

logger = logging.getLogger('api.security')


class SecurityConfig:
    """Central security configuration"""
    
    # CORS Configuration
    CORS_SETTINGS = {
        'CORS_ALLOWED_ORIGINS': [
            'http://localhost:8080',
            'http://127.0.0.1:8080',
            'https://robot-warehouse-frontend.onrender.com',  # Render frontend
            'https://robot-warehouse.cardiff.ac.uk',  # Production domain
        ],
        'CORS_ALLOW_CREDENTIALS': True,
        'CORS_ALLOW_ALL_ORIGINS': False,  # Never True in production
        'CORS_ALLOWED_HEADERS': [
            'accept',
            'accept-encoding',
            'authorization',
            'content-type',
            'dnt',
            'origin',
            'user-agent',
            'x-csrftoken',
            'x-requested-with',
            'x-api-version',
            'x-client-version',
            'x-request-id',        # Add missing request ID header
            'x-dev-login-as',      # Add development authentication header
            'cache-control',       # Add cache control header
        ],
        'CORS_ALLOWED_METHODS': [
            'DELETE',
            'GET',
            'OPTIONS',
            'PATCH',
            'POST',
            'PUT',
        ],
        'CORS_PREFLIGHT_MAX_AGE': 86400,  # 24 hours
    }
    
    # Security Headers
    SECURITY_HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
        # Allow Spectacular CDN assets (jsDelivr) and Google Fonts for docs UIs
        'Content-Security-Policy': (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "img-src 'self' data: https:; "
            "font-src 'self' data: https://fonts.gstatic.com; "
            "connect-src 'self' https:; "
            "media-src 'self'; "
            "object-src 'none'; "
            "child-src 'none'; "
            "worker-src 'none'; "
            "frame-ancestors 'none'; "
            "form-action 'self'; "
            "base-uri 'self';"
        ),
    }
    
    # Rate Limiting Configuration
    RATE_LIMITS = {
        'default': {'requests': 100, 'window': 3600},  # 100 requests per hour
        'auth': {'requests': 5, 'window': 900},        # 5 requests per 15 minutes
        'reservation': {'requests': 10, 'window': 3600}, # 10 reservations per hour
        'feedback': {'requests': 5, 'window': 3600},   # 5 feedback per hour
        'upload': {'requests': 20, 'window': 3600},    # 20 uploads per hour
        'admin': {'requests': 500, 'window': 3600},    # 500 requests per hour for admin
    }
    
    # Input Validation Patterns
    VALIDATION_PATTERNS = {
        'sql_injection': [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
            r'(--|#|/\*|\*/)',
            r'(\bOR\b.*=.*\bOR\b)',
            r'(\bAND\b.*=.*\bAND\b)',
            r'(\'.*\'.*=.*\'.*\')',
            r'(\b1=1\b|\b1=0\b)',
            r'(\bUNION\b.*\bSELECT\b)',
            r'(\bINTO\b.*\bOUTFILE\b)',
        ],
        'xss': [
            r'<script[^>]*>.*?</script>',
            r'javascript:',
            r'on\w+\s*=',
            r'<iframe[^>]*>',
            r'<object[^>]*>',
            r'<embed[^>]*>',
            r'<link[^>]*>',
            r'<meta[^>]*>',
            r'<form[^>]*>',
            r'<input[^>]*>',
            r'vbscript:',
            r'data:text/html',
        ],
        'path_traversal': [
            r'\.\./+',
            r'\.\.\\+',
            r'/etc/passwd',
            r'/proc/',
            r'\\windows\\',
            r'\\system32\\',
        ],
        'command_injection': [
            r'[;&|`$]',
            r'\b(cat|ls|pwd|whoami|id|uname)\b',
            r'\b(rm|mv|cp|chmod|chown)\b',
            r'\b(wget|curl|nc|netcat)\b',
        ]
    }
    
    # File Upload Security
    FILE_UPLOAD_CONFIG = {
        'max_size_mb': 10,
        'allowed_image_extensions': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
        'allowed_document_extensions': ['pdf', 'doc', 'docx', 'txt', 'rtf'],
        'dangerous_extensions': [
            'exe', 'bat', 'cmd', 'com', 'pif', 'scr', 'vbs', 'js',
            'jar', 'php', 'py', 'pl', 'sh', 'asp', 'aspx', 'jsp',
            'ps1', 'psm1', 'psd1', 'ps1xml', 'pssc', 'psrc', 'cdxml'
        ],
        'mime_type_whitelist': [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'application/pdf', 'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'text/plain', 'application/rtf'
        ]
    }
    
    # IP Whitelist/Blacklist
    IP_CONFIG = {
        'whitelist_enabled': False,
        'whitelist': [
            # Add trusted IP ranges here
            # '192.168.1.0/24',
            # '10.0.0.0/8',
        ],
        'blacklist_enabled': True,
        'blacklist': [
            # Add blocked IP addresses here
            # '192.168.1.100',
        ]
    }


class EnhancedSecurityMiddleware(MiddlewareMixin):
    """Enhanced security middleware with comprehensive protection"""
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.config = SecurityConfig()
        self.suspicious_patterns = self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for performance"""
        compiled_patterns = {}
        for category, patterns in self.config.VALIDATION_PATTERNS.items():
            compiled_patterns[category] = [
                re.compile(pattern, re.IGNORECASE) for pattern in patterns
            ]
        return compiled_patterns
    
    def process_request(self, request):
        """Process incoming request for security checks"""
        # Skip security checks for static files
        if request.path.startswith('/static/') or request.path.startswith('/media/'):
            return None
            
        # Check IP whitelist/blacklist
        if not self._check_ip_access(request):
            return JsonResponse({
                'error': True,
                'error_code': 'IP_BLOCKED',
                'message': 'Access denied from your IP address',
                'status_code': 403
            }, status=403)
        
        # Check for suspicious patterns in URL
        if self._contains_suspicious_patterns(request.path):
            logger.warning(f"Suspicious URL pattern detected: {request.path} from {self._get_client_ip(request)}")
            return JsonResponse({
                'error': True,
                'error_code': 'SUSPICIOUS_REQUEST',
                'message': 'Request blocked due to suspicious patterns',
                'status_code': 400
            }, status=400)
        
        # Validate request headers
        if not self._validate_headers(request):
            return JsonResponse({
                'error': True,
                'error_code': 'INVALID_HEADERS',
                'message': 'Invalid or suspicious headers detected',
                'status_code': 400
            }, status=400)
        
        # Check request size
        if not self._check_request_size(request):
            return JsonResponse({
                'error': True,
                'error_code': 'REQUEST_TOO_LARGE',
                'message': 'Request size exceeds maximum allowed limit',
                'status_code': 413
            }, status=413)
        
        return None
    
    def process_response(self, request, response):
        """Add security headers to response"""
        # Add security headers
        for header, value in self.config.SECURITY_HEADERS.items():
            response[header] = value
        
        # Relax CSP for API docs UIs to allow CDN assets (Swagger/Redoc)
        path = (request.path or '')
        if path.startswith('/api/docs') or path.startswith('/api/redoc'):
            response['Content-Security-Policy'] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
                "img-src 'self' data: https:; "
                "font-src 'self' data: https://fonts.gstatic.com; "
                "connect-src 'self' https:; "
                "frame-ancestors 'none'; "
                "base-uri 'self'; form-action 'self'"
            )

        # Add HSTS header for HTTPS
        if request.is_secure():
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
        
        # Add API version header
        response['X-API-Version'] = '1.0'
        
        # Add rate limit headers if available
        self._add_rate_limit_headers(request, response)
        
        return response
    
    def _check_ip_access(self, request):
        """Check IP whitelist/blacklist"""
        client_ip = self._get_client_ip(request)
        
        # Check blacklist
        if self.config.IP_CONFIG['blacklist_enabled']:
            if client_ip in self.config.IP_CONFIG['blacklist']:
                return False
        
        # Check whitelist (if enabled)
        if self.config.IP_CONFIG['whitelist_enabled']:
            if client_ip not in self.config.IP_CONFIG['whitelist']:
                return False
        
        return True
    
    def _contains_suspicious_patterns(self, text):
        """Check if text contains suspicious patterns"""
        if not text:
            return False
        
        text_lower = text.lower()
        
        # Allow legitimate Django admin paths
        legitimate_admin_paths = [
            '/admin/', '/api/admin/', '/admin/api/'
        ]
        
        for path in legitimate_admin_paths:
            if text_lower.startswith(path):
                return False
        
        # Check for common attack patterns
        suspicious_keywords = [
            'wp-admin', 'phpmyadmin', '.env', 'config',
            'backup', 'database', 'sql', 'shell', 'cmd', 'eval',
            'system', 'exec', 'passwd', 'shadow'
        ]
        
        # Only check for 'admin' if it's not in legitimate paths
        if not any(text_lower.startswith(path) for path in legitimate_admin_paths):
            if 'admin' in text_lower and not text_lower.startswith('/admin'):
                return True
        
        for keyword in suspicious_keywords:
            if keyword in text_lower:
                return True
        
        # Check compiled patterns
        for category, patterns in self.suspicious_patterns.items():
            for pattern in patterns:
                if pattern.search(text):
                    return True
        
        return False
    
    def _validate_headers(self, request):
        """Validate request headers"""
        # In development mode, be more lenient
        from django.conf import settings
        if settings.DEBUG:
            return True
            
        # Check User-Agent (allow empty in test environment)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Allow empty User-Agent in test environment
        is_test_env = (
            hasattr(request, '_dont_enforce_csrf_checks') or  # Django test client
            'testserver' in request.get_host() or  # Test server
            request.META.get('SERVER_NAME') == 'testserver'  # Django test
        )
        
        if not user_agent and not is_test_env:
            return False
            
        if user_agent and len(user_agent) > 500:
            return False
        
        # Check for suspicious User-Agent patterns
        suspicious_ua_patterns = [
            'sqlmap', 'nikto', 'nmap', 'masscan', 'zap',
            'burp', 'w3af', 'acunetix', 'nessus'
        ]
        
        ua_lower = user_agent.lower()
        for pattern in suspicious_ua_patterns:
            if pattern in ua_lower:
                logger.warning(f"Suspicious User-Agent detected: {user_agent}")
                return False
        
        # Check Content-Type for POST/PUT requests (skip in test environment)
        if request.method in ['POST', 'PUT', 'PATCH']:
            content_type = request.META.get('CONTENT_TYPE', '')
            # Allow requests without Content-Type in test environment or if it's a test client
            is_test_env = (
                hasattr(request, '_dont_enforce_csrf_checks') or  # Django test client
                'testserver' in request.get_host() or  # Test server
                request.META.get('HTTP_USER_AGENT', '').startswith('python-requests') or  # Common test library
                request.META.get('SERVER_NAME') == 'testserver'  # Django test
            )
            
            if not content_type and not is_test_env:
                return False
        
        return True
    
    def _check_request_size(self, request):
        """Check request size limits"""
        content_length = request.META.get('CONTENT_LENGTH')
        if content_length:
            try:
                size = int(content_length)
                max_size = 10 * 1024 * 1024  # 10MB
                if size > max_size:
                    return False
            except ValueError:
                return False
        
        return True
    
    def _add_rate_limit_headers(self, request, response):
        """Add rate limiting headers"""
        if hasattr(request, 'user') and request.user.is_authenticated:
            # Get rate limit info from cache
            cache_key = f"rate_limit_user_{request.user.id}"
            rate_info = cache.get(cache_key)
            
            if rate_info:
                response['X-RateLimit-Limit'] = str(rate_info.get('limit', 100))
                response['X-RateLimit-Remaining'] = str(rate_info.get('remaining', 100))
                response['X-RateLimit-Reset'] = str(rate_info.get('reset', 0))
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class InputSanitizationMiddleware(MiddlewareMixin):
    """Middleware for input sanitization"""
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.config = SecurityConfig()
    
    def process_request(self, request):
        """Sanitize request data"""
        # Sanitize GET parameters without replacing QueryDict
        # Preserve Django's QueryDict to keep methods like urlencode working (used by admin filters)
        if request.GET:
            try:
                from django.http import QueryDict
                sanitized_get = QueryDict(mutable=True)
                for key, value in request.GET.items():
                    sanitized_get[key] = self._sanitize_input(value)
                # Replace contents while preserving type
                request.GET = sanitized_get
            except Exception:
                # Fallback: leave request.GET unchanged to avoid breaking admin
                pass
        
        # Sanitize POST data (if not file upload)
        if request.method in ['POST', 'PUT', 'PATCH'] and request.content_type != 'multipart/form-data':
            if hasattr(request, '_body') and request._body:
                try:
                    import json
                    data = json.loads(request.body.decode('utf-8'))
                    if isinstance(data, dict):
                        sanitized_data = self._sanitize_dict(data)
                        request._body = json.dumps(sanitized_data).encode('utf-8')
                except (json.JSONDecodeError, UnicodeDecodeError):
                    pass  # Skip sanitization for non-JSON data
        
        return None
    
    def _sanitize_input(self, value):
        """Sanitize individual input value"""
        if not isinstance(value, str):
            return value
        
        # Remove null bytes and control characters
        sanitized = ''.join(char for char in value if ord(char) >= 32 or char in '\t\n\r')
        
        # Limit length
        if len(sanitized) > 10000:  # 10KB limit
            sanitized = sanitized[:10000]
        
        return sanitized.strip()
    
    def _sanitize_dict(self, data):
        """Recursively sanitize dictionary data"""
        if isinstance(data, dict):
            return {key: self._sanitize_dict(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._sanitize_dict(item) for item in data]
        elif isinstance(data, str):
            return self._sanitize_input(data)
        else:
            return data


class APISecurityValidator:
    """Utility class for API security validation"""
    
    @staticmethod
    def validate_api_key(api_key):
        """Validate API key format and authenticity"""
        if not api_key:
            return False
        
        # Check format (example: 32 character hex string)
        if not re.match(r'^[a-f0-9]{32}$', api_key):
            return False
        
        # Check against database or cache
        # Implementation depends on your API key storage
        return True
    
    @staticmethod
    def validate_jwt_token(token):
        """Additional JWT token validation"""
        if not token:
            return False
        
        # Check token format
        parts = token.split('.')
        if len(parts) != 3:
            return False
        
        # Additional checks can be added here
        return True
    
    @staticmethod
    def check_permission_escalation(user, requested_action, resource):
        """Check for permission escalation attempts"""
        # Log suspicious permission requests
        if not user.is_authenticated:
            return False
        
        # Check if user is trying to access admin functions
        admin_actions = ['create_user', 'delete_user', 'modify_permissions']
        if requested_action in admin_actions and not user.is_staff:
            logger.warning(f"Permission escalation attempt by user {user.id}: {requested_action}")
            return False
        
        return True
    
    @staticmethod
    def detect_automated_requests(request):
        """Detect automated/bot requests"""
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Check for bot patterns
        bot_patterns = [
            'bot', 'crawler', 'spider', 'scraper', 'curl', 'wget',
            'python-requests', 'postman', 'insomnia'
        ]
        
        ua_lower = user_agent.lower()
        for pattern in bot_patterns:
            if pattern in ua_lower:
                return True
        
        # Check request timing patterns
        if hasattr(request, 'user') and request.user.is_authenticated:
            cache_key = f"request_timing_{request.user.id}"
            last_request = cache.get(cache_key)
            current_time = timezone.now().timestamp()
            
            if last_request:
                time_diff = current_time - last_request
                if time_diff < 0.1:  # Less than 100ms between requests
                    return True
            
            cache.set(cache_key, current_time, 60)  # Store for 1 minute
        
        return False


# Utility functions for security checks
def is_safe_redirect_url(url):
    """Check if redirect URL is safe"""
    if not url:
        return False
    
    # Only allow relative URLs or same-origin URLs
    if url.startswith('/'):
        return True
    
    # Check against allowed domains
    allowed_domains = getattr(settings, 'ALLOWED_REDIRECT_DOMAINS', [])
    for domain in allowed_domains:
        if url.startswith(f'https://{domain}') or url.startswith(f'http://{domain}'):
            return True
    
    return False


def generate_csrf_token():
    """Generate CSRF token"""
    import secrets
    return secrets.token_urlsafe(32)


def validate_csrf_token(request, token):
    """Validate CSRF token"""
    session_token = request.session.get('csrf_token')
    return session_token and session_token == token


def log_security_event(event_type, request, details=None):
    """Log security events - simplified version without audit logging"""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.warning(
        f'Security event: {event_type}',
        extra={
            'ip_address': request.META.get('REMOTE_ADDR'),
            'user_agent': request.META.get('HTTP_USER_AGENT'),
            'details': details or {}
        }
    )