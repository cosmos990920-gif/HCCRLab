"""
Temporary CORS fix middleware
Used to solve frontend cross-origin request header issues
"""

class CORSFixMiddleware:
    """Temporary CORS fix middleware, adds missing CORS headers"""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Handle OPTIONS preflight requests
        if request.method == 'OPTIONS':
            # Get requested headers
            requested_headers = request.META.get('HTTP_ACCESS_CONTROL_REQUEST_HEADERS', '')
            
            # Allowed headers list
            allowed_headers = [
                'accept',
                'accept-encoding',
                'authorization',
                'content-type',
                'x-csrftoken',
                'x-requested-with',
                'x-request-id',      # Add missing header
                'x-dev-login-as',    # Add development authentication header
                'cache-control',     # Add cache control header
                'x-api-version',
                'x-client-version'
            ]
            
            # Set CORS headers
            origin = request.META.get('HTTP_ORIGIN', 'http://localhost:8080')
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Allow-Headers'] = ', '.join(allowed_headers)
            response['Access-Control-Allow-Credentials'] = 'true'
            response['Access-Control-Max-Age'] = '86400'
            
        # Handle actual requests
        elif request.META.get('HTTP_ORIGIN') in ['http://localhost:8080', 'https://robot-warehouse-frontend.onrender.com']:
            response['Access-Control-Allow-Origin'] = request.META.get('HTTP_ORIGIN')
            response['Access-Control-Allow-Credentials'] = 'true'
        
        return response