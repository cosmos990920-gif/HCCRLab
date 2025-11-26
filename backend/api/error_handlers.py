"""
Comprehensive error handling and logging for the API
"""

import logging
import traceback
from datetime import datetime
from django.http import JsonResponse
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import IntegrityError, DatabaseError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework.exceptions import (
    ValidationError as DRFValidationError,
    AuthenticationFailed,
    PermissionDenied as DRFPermissionDenied,
    NotFound,
    MethodNotAllowed,
    Throttled,
    ParseError,
    UnsupportedMediaType
)

# Configure logger
logger = logging.getLogger(__name__)


class APIError(Exception):
    """Base API error class"""
    
    def __init__(self, message, error_code=None, status_code=400, details=None):
        self.message = message
        self.error_code = error_code or 'API_ERROR'
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationAPIError(APIError):
    """Validation-specific API error"""
    
    def __init__(self, message, field_errors=None, **kwargs):
        super().__init__(message, error_code='VALIDATION_ERROR', status_code=400, **kwargs)
        self.field_errors = field_errors or {}


class AuthenticationAPIError(APIError):
    """Authentication-specific API error"""
    
    def __init__(self, message, **kwargs):
        super().__init__(message, error_code='AUTHENTICATION_ERROR', status_code=401, **kwargs)


class PermissionAPIError(APIError):
    """Permission-specific API error"""
    
    def __init__(self, message, **kwargs):
        super().__init__(message, error_code='PERMISSION_ERROR', status_code=403, **kwargs)


class NotFoundAPIError(APIError):
    """Not found-specific API error"""
    
    def __init__(self, message, **kwargs):
        super().__init__(message, error_code='NOT_FOUND_ERROR', status_code=404, **kwargs)


class ConflictAPIError(APIError):
    """Conflict-specific API error"""
    
    def __init__(self, message, **kwargs):
        super().__init__(message, error_code='CONFLICT_ERROR', status_code=409, **kwargs)





class ServerAPIError(APIError):
    """Server error-specific API error"""
    
    def __init__(self, message, **kwargs):
        super().__init__(message, error_code='SERVER_ERROR', status_code=500, **kwargs)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error responses
    """
    # Get the standard error response first
    response = exception_handler(exc, context)
    
    # Get request information
    request = context.get('request')
    view = context.get('view')
    
    # Log the error
    log_error(exc, request, view)
    
    # Handle different types of exceptions
    if isinstance(exc, APIError):
        return handle_api_error(exc, request)
    elif isinstance(exc, DRFValidationError):
        return handle_validation_error(exc, request)
    elif isinstance(exc, AuthenticationFailed):
        return handle_authentication_error(exc, request)
    elif isinstance(exc, (PermissionDenied, DRFPermissionDenied)):
        return handle_permission_error(exc, request)
    elif isinstance(exc, NotFound):
        return handle_not_found_error(exc, request)
    elif isinstance(exc, MethodNotAllowed):
        return handle_method_not_allowed_error(exc, request)
    elif isinstance(exc, Throttled):
        return handle_throttled_error(exc, request)
    elif isinstance(exc, ParseError):
        return handle_parse_error(exc, request)
    elif isinstance(exc, UnsupportedMediaType):
        return handle_unsupported_media_type_error(exc, request)
    elif isinstance(exc, IntegrityError):
        return handle_integrity_error(exc, request)
    elif isinstance(exc, DatabaseError):
        return handle_database_error(exc, request)
    elif isinstance(exc, ValidationError):
        return handle_django_validation_error(exc, request)
    elif response is not None:
        # DRF handled the exception, customize the response format
        return customize_drf_response(response, exc, request)
    else:
        # Unhandled exception
        return handle_server_error(exc, request)


def handle_api_error(exc, request):
    """Handle custom API errors"""
    error_data = {
        'error': True,
        'error_code': exc.error_code,
        'message': exc.message,
        'status_code': exc.status_code,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None
    }
    
    if exc.details:
        error_data['details'] = exc.details
    
    if isinstance(exc, ValidationAPIError) and exc.field_errors:
        error_data['field_errors'] = exc.field_errors
    
    return Response(error_data, status=exc.status_code)


def handle_validation_error(exc, request):
    """Handle DRF validation errors"""
    error_data = {
        'error': True,
        'error_code': 'VALIDATION_ERROR',
        'message': 'Validation failed',
        'status_code': 400,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None
    }
    
    # Format field errors
    if hasattr(exc, 'detail') and isinstance(exc.detail, dict):
        field_errors = {}
        for field, errors in exc.detail.items():
            if isinstance(errors, list):
                field_errors[field] = [str(error) for error in errors]
            else:
                field_errors[field] = [str(errors)]
        error_data['field_errors'] = field_errors
    elif hasattr(exc, 'detail'):
        error_data['details'] = {'non_field_errors': [str(exc.detail)]}
    
    return Response(error_data, status=status.HTTP_400_BAD_REQUEST)


def handle_authentication_error(exc, request):
    """Handle authentication errors"""
    error_data = {
        'error': True,
        'error_code': 'AUTHENTICATION_ERROR',
        'message': 'Authentication failed',
        'status_code': 401,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'required_action': 'Please log in or provide valid authentication credentials'
        }
    }
    
    return Response(error_data, status=status.HTTP_401_UNAUTHORIZED)


def handle_permission_error(exc, request):
    """Handle permission errors"""
    error_data = {
        'error': True,
        'error_code': 'PERMISSION_ERROR',
        'message': 'Permission denied',
        'status_code': 403,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'required_action': 'You do not have permission to perform this action'
        }
    }
    
    return Response(error_data, status=status.HTTP_403_FORBIDDEN)


def handle_not_found_error(exc, request):
    """Handle not found errors"""
    error_data = {
        'error': True,
        'error_code': 'NOT_FOUND_ERROR',
        'message': 'Resource not found',
        'status_code': 404,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'resource': request.path if request else None
        }
    }
    
    return Response(error_data, status=status.HTTP_404_NOT_FOUND)


def handle_method_not_allowed_error(exc, request):
    """Handle method not allowed errors"""
    allowed_methods = getattr(exc, 'allowed_methods', [])
    
    error_data = {
        'error': True,
        'error_code': 'METHOD_NOT_ALLOWED_ERROR',
        'message': f'Method {request.method} not allowed',
        'status_code': 405,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'allowed_methods': allowed_methods,
            'requested_method': request.method if request else None
        }
    }
    
    return Response(error_data, status=status.HTTP_405_METHOD_NOT_ALLOWED)


def handle_throttled_error(exc, request):
    """Handle throttled/rate limit errors"""
    retry_after = getattr(exc, 'wait', None)
    
    error_data = {
        'error': True,
        'error_code': 'RATE_LIMIT_ERROR',
        'message': 'Rate limit exceeded',
        'status_code': 429,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'retry_after_seconds': retry_after
        }
    }
    
    if retry_after:
        error_data['retry_after'] = retry_after
    
    return Response(error_data, status=status.HTTP_429_TOO_MANY_REQUESTS)


def handle_parse_error(exc, request):
    """Handle parse errors"""
    error_data = {
        'error': True,
        'error_code': 'PARSE_ERROR',
        'message': 'Malformed request data',
        'status_code': 400,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'required_action': 'Please check your request format and try again'
        }
    }
    
    return Response(error_data, status=status.HTTP_400_BAD_REQUEST)


def handle_unsupported_media_type_error(exc, request):
    """Handle unsupported media type errors"""
    error_data = {
        'error': True,
        'error_code': 'UNSUPPORTED_MEDIA_TYPE_ERROR',
        'message': 'Unsupported media type',
        'status_code': 415,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': str(exc),
            'content_type': request.content_type if request else None
        }
    }
    
    return Response(error_data, status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)


def handle_integrity_error(exc, request):
    """Handle database integrity errors"""
    error_message = "Data integrity constraint violation"
    
    # Try to provide more specific error messages
    exc_str = str(exc).lower()
    if 'unique' in exc_str:
        error_message = "This record already exists"
    elif 'foreign key' in exc_str:
        error_message = "Referenced record does not exist"
    elif 'not null' in exc_str:
        error_message = "Required field is missing"
    
    error_data = {
        'error': True,
        'error_code': 'INTEGRITY_ERROR',
        'message': error_message,
        'status_code': 400,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'database_error': True,
            'required_action': 'Please check your data and try again'
        }
    }
    
    return Response(error_data, status=status.HTTP_400_BAD_REQUEST)


def handle_database_error(exc, request):
    """Handle general database errors"""
    error_data = {
        'error': True,
        'error_code': 'DATABASE_ERROR',
        'message': 'Database operation failed',
        'status_code': 500,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'database_error': True,
            'required_action': 'Please try again later'
        }
    }
    
    return Response(error_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def handle_django_validation_error(exc, request):
    """Handle Django validation errors"""
    error_data = {
        'error': True,
        'error_code': 'VALIDATION_ERROR',
        'message': 'Validation failed',
        'status_code': 400,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None
    }
    
    # Handle different types of Django validation errors
    if hasattr(exc, 'error_dict'):
        # Field-specific errors
        field_errors = {}
        for field, errors in exc.error_dict.items():
            field_errors[field] = [str(error) for error in errors]
        error_data['field_errors'] = field_errors
    elif hasattr(exc, 'error_list'):
        # Non-field errors
        error_data['details'] = {
            'non_field_errors': [str(error) for error in exc.error_list]
        }
    else:
        error_data['details'] = {'validation_error': str(exc)}
    
    return Response(error_data, status=status.HTTP_400_BAD_REQUEST)


def handle_server_error(exc, request):
    """Handle unhandled server errors"""
    error_data = {
        'error': True,
        'error_code': 'SERVER_ERROR',
        'message': 'Internal server error',
        'status_code': 500,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None,
        'details': {
            'description': 'An unexpected error occurred',
            'required_action': 'Please try again later or contact support'
        }
    }
    
    # In development, include more details
    from django.conf import settings
    if settings.DEBUG:
        error_data['details']['exception_type'] = type(exc).__name__
        error_data['details']['exception_message'] = str(exc)
        error_data['details']['traceback'] = traceback.format_exc()
    
    return Response(error_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def customize_drf_response(response, exc, request):
    """Customize DRF error responses to match our format"""
    error_data = {
        'error': True,
        'error_code': type(exc).__name__.upper(),
        'message': 'Request failed',
        'status_code': response.status_code,
        'timestamp': datetime.now().isoformat(),
        'path': request.path if request else None
    }
    
    if hasattr(response, 'data') and response.data:
        if isinstance(response.data, dict):
            # Check for field errors
            field_errors = {}
            non_field_errors = []
            
            for key, value in response.data.items():
                if key == 'non_field_errors':
                    non_field_errors.extend(value if isinstance(value, list) else [value])
                else:
                    field_errors[key] = value if isinstance(value, list) else [value]
            
            if field_errors:
                error_data['field_errors'] = field_errors
            if non_field_errors:
                error_data['details'] = {'non_field_errors': non_field_errors}
        else:
            error_data['details'] = {'error_details': response.data}
    
    response.data = error_data
    return response


def log_error(exc, request=None, view=None):
    """Log error details for monitoring and debugging"""
    try:
        # Prepare log data
        log_data = {
            'exception_type': type(exc).__name__,
            'exception_message': str(exc),
            'timestamp': datetime.now().isoformat()
        }
        
        if request:
            log_data.update({
                'method': request.method,
                'path': request.path,
                'user': str(request.user) if hasattr(request, 'user') and request.user.is_authenticated else 'Anonymous',
                'ip_address': get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'query_params': dict(request.GET),
            })
            
            # Log request body for POST/PUT/PATCH (but not for file uploads)
            if request.method in ['POST', 'PUT', 'PATCH'] and request.content_type != 'multipart/form-data':
                try:
                    if hasattr(request, 'data'):
                        log_data['request_data'] = request.data
                except Exception:
                    log_data['request_data'] = 'Could not serialize request data'
        
        if view:
            log_data['view'] = f"{view.__class__.__module__}.{view.__class__.__name__}"
        
        # Log based on error severity
        if isinstance(exc, (APIError, DRFValidationError, ValidationError)):
            logger.warning(f"API Error: {log_data}")
        elif isinstance(exc, (AuthenticationFailed, PermissionDenied, DRFPermissionDenied)):
            logger.warning(f"Security Error: {log_data}")
        elif isinstance(exc, (IntegrityError, DatabaseError)):
            logger.error(f"Database Error: {log_data}")
        else:
            logger.error(f"Unhandled Error: {log_data}", exc_info=True)
    
    except Exception as log_exc:
        # Don't let logging errors break the application
        logger.error(f"Error in error logging: {str(log_exc)}")


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# Middleware for global error handling
class ErrorHandlingMiddleware:
    """Middleware to catch and handle errors globally"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        try:
            response = self.get_response(request)
            return response
        except Exception as exc:
            # Log the error
            log_error(exc, request)
            
            # Return a generic error response
            return JsonResponse({
                'error': True,
                'error_code': 'SERVER_ERROR',
                'message': 'Internal server error',
                'status_code': 500,
                'timestamp': datetime.now().isoformat(),
                'path': request.path,
                'details': {
                    'description': 'An unexpected error occurred',
                    'required_action': 'Please try again later or contact support'
                }
            }, status=500)
    
    def process_exception(self, request, exception):
        """Process unhandled exceptions"""
        log_error(exception, request)
        
        return JsonResponse({
            'error': True,
            'error_code': 'SERVER_ERROR',
            'message': 'Internal server error',
            'status_code': 500,
            'timestamp': datetime.now().isoformat(),
            'path': request.path,
            'details': {
                'description': 'An unexpected error occurred',
                'required_action': 'Please try again later or contact support'
            }
        }, status=500)


# Utility functions for raising specific errors
def raise_validation_error(message, field_errors=None, details=None):
    """Raise a validation API error"""
    raise ValidationAPIError(message, field_errors=field_errors, details=details)


def raise_authentication_error(message, details=None):
    """Raise an authentication API error"""
    raise AuthenticationAPIError(message, details=details)


def raise_permission_error(message, details=None):
    """Raise a permission API error"""
    raise PermissionAPIError(message, details=details)


def raise_not_found_error(message, details=None):
    """Raise a not found API error"""
    raise NotFoundAPIError(message, details=details)


def raise_conflict_error(message, details=None):
    """Raise a conflict API error"""
    raise ConflictAPIError(message, details=details)


def raise_rate_limit_error(message, retry_after=None, details=None):
    """Raise a rate limit API error - simplified without throttling module"""
    from rest_framework.exceptions import Throttled
    raise Throttled(wait=retry_after, detail=message)


def raise_server_error(message, details=None):
    """Raise a server API error"""
    raise ServerAPIError(message, details=details)