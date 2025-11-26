"""
Enhanced Reservation System Logging Configuration
This module provides comprehensive logging setup for the application.
"""

import os
import logging
import logging.handlers
from datetime import datetime
from typing import Dict, Any
import json


class AuditLogFormatter(logging.Formatter):
    """Custom formatter for audit logs"""
    
    def format(self, record):
        # Add timestamp and format as JSON for structured logging
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        
        # Add extra fields if present
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'action'):
            log_entry['action'] = record.action
        if hasattr(record, 'resource_type'):
            log_entry['resource_type'] = record.resource_type
        if hasattr(record, 'resource_id'):
            log_entry['resource_id'] = record.resource_id
        if hasattr(record, 'ip_address'):
            log_entry['ip_address'] = record.ip_address
        if hasattr(record, 'session_id'):
            log_entry['session_id'] = record.session_id
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        
        return json.dumps(log_entry)


class SecurityLogFormatter(logging.Formatter):
    """Custom formatter for security-related logs"""
    
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'security_event': True,
            'message': record.getMessage(),
        }
        
        # Security-specific fields
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'ip_address'):
            log_entry['ip_address'] = record.ip_address
        if hasattr(record, 'user_agent'):
            log_entry['user_agent'] = record.user_agent
        if hasattr(record, 'event_type'):
            log_entry['event_type'] = record.event_type
        if hasattr(record, 'success'):
            log_entry['success'] = record.success
        if hasattr(record, 'failure_reason'):
            log_entry['failure_reason'] = record.failure_reason
        
        return json.dumps(log_entry)


class PerformanceLogFormatter(logging.Formatter):
    """Custom formatter for performance metrics"""
    
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'performance_metric': True,
            'message': record.getMessage(),
        }
        
        # Performance-specific fields
        if hasattr(record, 'duration_ms'):
            log_entry['duration_ms'] = record.duration_ms
        if hasattr(record, 'endpoint'):
            log_entry['endpoint'] = record.endpoint
        if hasattr(record, 'method'):
            log_entry['method'] = record.method
        if hasattr(record, 'status_code'):
            log_entry['status_code'] = record.status_code
        if hasattr(record, 'query_count'):
            log_entry['query_count'] = record.query_count
        if hasattr(record, 'cache_hits'):
            log_entry['cache_hits'] = record.cache_hits
        if hasattr(record, 'cache_misses'):
            log_entry['cache_misses'] = record.cache_misses
        
        return json.dumps(log_entry)


def setup_logging(log_level='INFO', log_dir=None):
    """
    Setup comprehensive logging configuration for the Enhanced Reservation System
    """
    
    # Resolve log directory; prefer env, then /tmp/logs; disable file logs if read-only
    if log_dir is None:
        log_dir = os.environ.get('LOG_DIR') or '/tmp/logs'
    
    # Try to create log directory; if fails, fall back to /tmp/logs; if still fails, disable file handlers
    file_logging_enabled = True
    try:
        os.makedirs(log_dir, exist_ok=True)
    except OSError:
        # Fall back to /tmp/logs
        try:
            log_dir = '/tmp/logs'
            os.makedirs(log_dir, exist_ok=True)
        except OSError:
            file_logging_enabled = False
            log_dir = None
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler for development
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    
    # Application log handler (optional)
    if file_logging_enabled and log_dir:
        app_log_file = os.path.join(log_dir, 'application.log')
        try:
            app_handler = logging.handlers.RotatingFileHandler(
                app_log_file,
                maxBytes=50 * 1024 * 1024,  # 50MB
                backupCount=10
            )
            app_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            app_handler.setFormatter(app_formatter)
            app_handler.setLevel(logging.DEBUG)
            root_logger.addHandler(app_handler)
        except OSError:
            pass
    
    # Error log handler (optional)
    if file_logging_enabled and log_dir:
        try:
            error_log_file = os.path.join(log_dir, 'errors.log')
            error_handler = logging.handlers.RotatingFileHandler(
                error_log_file,
                maxBytes=50 * 1024 * 1024,  # 50MB
                backupCount=10
            )
            error_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s\n'
                'Exception: %(exc_info)s'
            )
            error_handler.setFormatter(error_formatter)
            error_handler.setLevel(logging.ERROR)
            root_logger.addHandler(error_handler)
        except OSError:
            pass
    
    # Setup specialized loggers
    if file_logging_enabled and log_dir:
        setup_audit_logger(log_dir)
        setup_security_logger(log_dir)
        setup_performance_logger(log_dir)
        setup_api_logger(log_dir)
    
    # Django-specific logging
    if file_logging_enabled and log_dir:
        setup_django_logging(log_dir)
    
    logging.info("Logging system initialized")


def setup_audit_logger(log_dir):
    """Setup audit logging for user actions and system changes"""
    audit_logger = logging.getLogger('audit')
    audit_logger.setLevel(logging.INFO)
    audit_logger.propagate = False
    
    # Audit log file
    audit_log_file = os.path.join(log_dir, 'audit.log')
    audit_handler = logging.handlers.RotatingFileHandler(
        audit_log_file,
        maxBytes=100 * 1024 * 1024,  # 100MB
        backupCount=20
    )
    audit_handler.setFormatter(AuditLogFormatter())
    audit_logger.addHandler(audit_handler)


def setup_security_logger(log_dir):
    """Setup security logging for authentication and authorization events"""
    security_logger = logging.getLogger('security')
    security_logger.setLevel(logging.INFO)
    security_logger.propagate = False
    
    # Security log file
    security_log_file = os.path.join(log_dir, 'security.log')
    security_handler = logging.handlers.RotatingFileHandler(
        security_log_file,
        maxBytes=100 * 1024 * 1024,  # 100MB
        backupCount=20
    )
    security_handler.setFormatter(SecurityLogFormatter())
    security_logger.addHandler(security_handler)


def setup_performance_logger(log_dir):
    """Setup performance logging for monitoring system performance"""
    performance_logger = logging.getLogger('performance')
    performance_logger.setLevel(logging.INFO)
    performance_logger.propagate = False
    
    # Performance log file
    performance_log_file = os.path.join(log_dir, 'performance.log')
    performance_handler = logging.handlers.RotatingFileHandler(
        performance_log_file,
        maxBytes=100 * 1024 * 1024,  # 100MB
        backupCount=10
    )
    performance_handler.setFormatter(PerformanceLogFormatter())
    performance_logger.addHandler(performance_handler)


def setup_api_logger(log_dir):
    """Setup API request/response logging"""
    api_logger = logging.getLogger('api')
    api_logger.setLevel(logging.INFO)
    api_logger.propagate = False
    
    # API log file
    api_log_file = os.path.join(log_dir, 'api.log')
    api_handler = logging.handlers.RotatingFileHandler(
        api_log_file,
        maxBytes=100 * 1024 * 1024,  # 100MB
        backupCount=10
    )
    api_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    api_handler.setFormatter(api_formatter)
    api_logger.addHandler(api_handler)


def setup_django_logging(log_dir):
    """Setup Django-specific logging configuration"""
    
    # Django database queries
    db_logger = logging.getLogger('django.db.backends')
    db_logger.setLevel(logging.DEBUG)
    db_logger.propagate = False
    
    db_log_file = os.path.join(log_dir, 'database.log')
    db_handler = logging.handlers.RotatingFileHandler(
        db_log_file,
        maxBytes=50 * 1024 * 1024,  # 50MB
        backupCount=5
    )
    db_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    db_handler.setFormatter(db_formatter)
    db_logger.addHandler(db_handler)
    
    # Django requests
    request_logger = logging.getLogger('django.request')
    request_logger.setLevel(logging.WARNING)
    request_logger.propagate = False
    
    request_log_file = os.path.join(log_dir, 'django_requests.log')
    request_handler = logging.handlers.RotatingFileHandler(
        request_log_file,
        maxBytes=50 * 1024 * 1024,  # 50MB
        backupCount=5
    )
    request_handler.setFormatter(db_formatter)
    request_logger.addHandler(request_handler)


class AuditLogger:
    """Helper class for audit logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('audit')
    
    def log_user_action(self, user_id, action, resource_type=None, resource_id=None, 
                       ip_address=None, session_id=None, details=None):
        """Log user actions for audit trail"""
        extra = {
            'user_id': str(user_id) if user_id else None,
            'action': action,
            'resource_type': resource_type,
            'resource_id': str(resource_id) if resource_id else None,
            'ip_address': ip_address,
            'session_id': session_id,
        }
        
        message = f"User {user_id} performed {action}"
        if resource_type and resource_id:
            message += f" on {resource_type} {resource_id}"
        if details:
            message += f" - {details}"
        
        self.logger.info(message, extra=extra)
    
    def log_system_change(self, action, resource_type, resource_id, user_id=None, details=None):
        """Log system changes"""
        extra = {
            'user_id': str(user_id) if user_id else 'system',
            'action': action,
            'resource_type': resource_type,
            'resource_id': str(resource_id) if resource_id else None,
        }
        
        message = f"System change: {action} {resource_type}"
        if resource_id:
            message += f" {resource_id}"
        if details:
            message += f" - {details}"
        
        self.logger.info(message, extra=extra)


class SecurityLogger:
    """Helper class for security logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('security')
    
    def log_authentication_attempt(self, username, success, ip_address=None, 
                                 user_agent=None, failure_reason=None):
        """Log authentication attempts"""
        extra = {
            'user_id': username,
            'ip_address': ip_address,
            'user_agent': user_agent,
            'event_type': 'authentication',
            'success': success,
            'failure_reason': failure_reason,
        }
        
        if success:
            message = f"Successful authentication for user {username}"
        else:
            message = f"Failed authentication for user {username}"
            if failure_reason:
                message += f" - {failure_reason}"
        
        self.logger.info(message, extra=extra)
    
    def log_authorization_failure(self, user_id, resource, action, ip_address=None):
        """Log authorization failures"""
        extra = {
            'user_id': str(user_id) if user_id else None,
            'ip_address': ip_address,
            'event_type': 'authorization_failure',
            'success': False,
        }
        
        message = f"Authorization denied: user {user_id} attempted {action} on {resource}"
        self.logger.warning(message, extra=extra)
    
    def log_suspicious_activity(self, user_id, activity_type, details, ip_address=None):
        """Log suspicious activities"""
        extra = {
            'user_id': str(user_id) if user_id else None,
            'ip_address': ip_address,
            'event_type': 'suspicious_activity',
        }
        
        message = f"Suspicious activity detected: {activity_type} - {details}"
        self.logger.warning(message, extra=extra)


class PerformanceLogger:
    """Helper class for performance logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('performance')
    
    def log_request_performance(self, endpoint, method, duration_ms, status_code, 
                              query_count=None, cache_hits=None, cache_misses=None):
        """Log API request performance"""
        extra = {
            'endpoint': endpoint,
            'method': method,
            'duration_ms': duration_ms,
            'status_code': status_code,
            'query_count': query_count,
            'cache_hits': cache_hits,
            'cache_misses': cache_misses,
        }
        
        message = f"{method} {endpoint} - {duration_ms}ms - {status_code}"
        if query_count:
            message += f" - {query_count} queries"
        
        # Log as warning if slow
        if duration_ms > 1000:
            self.logger.warning(f"Slow request: {message}", extra=extra)
        else:
            self.logger.info(message, extra=extra)
    
    def log_database_performance(self, query_type, duration_ms, query_count=1):
        """Log database performance"""
        extra = {
            'query_type': query_type,
            'duration_ms': duration_ms,
            'query_count': query_count,
        }
        
        message = f"Database {query_type}: {duration_ms}ms ({query_count} queries)"
        
        if duration_ms > 500:
            self.logger.warning(f"Slow database operation: {message}", extra=extra)
        else:
            self.logger.info(message, extra=extra)


# Global logger instances
audit_logger = AuditLogger()
security_logger = SecurityLogger()
performance_logger = PerformanceLogger()


# Middleware for automatic logging
class LoggingMiddleware:
    """Django middleware for automatic request/response logging"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.api_logger = logging.getLogger('api')
    
    def __call__(self, request):
        import time
        from django.db import connection
        
        # Record start time and query count
        start_time = time.time()
        start_queries = len(connection.queries)
        
        # Get client IP
        ip_address = self.get_client_ip(request)
        
        # Process request
        response = self.get_response(request)
        
        # Calculate metrics
        duration_ms = (time.time() - start_time) * 1000
        query_count = len(connection.queries) - start_queries
        
        # Log API request
        if request.path.startswith('/api/'):
            performance_logger.log_request_performance(
                endpoint=request.path,
                method=request.method,
                duration_ms=duration_ms,
                status_code=response.status_code,
                query_count=query_count
            )
            
            # Log API access
            self.api_logger.info(
                f"{request.method} {request.path} - {response.status_code} - "
                f"{duration_ms:.0f}ms - {query_count} queries - IP: {ip_address}"
            )
        
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


def get_request_id():
    """Generate unique request ID for tracing"""
    import uuid
    return str(uuid.uuid4())[:8]