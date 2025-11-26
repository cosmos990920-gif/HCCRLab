"""
API documentation and monitoring views
"""

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
import json


@api_view(['GET'])
@permission_classes([AllowAny])
def api_documentation_overview(request):
    """API documentation overview endpoint"""
    try:
        documentation = {
            'title': 'Cardiff University Robot Warehouse API',
            'version': '1.0.0',
            'description': 'Comprehensive API for managing robot warehouse equipment reservations and user authentication',
            'base_url': request.build_absolute_uri('/api/'),
            'authentication': {
                'type': 'JWT Bearer Token',
                'endpoints': {
                    'login': '/api/auth/login/',
                    'refresh': '/api/auth/refresh/',
                    'register': '/api/auth/register/',
                    'logout': '/api/auth/logout/'
                }
            },
            'main_endpoints': {
                'devices': '/api/devices/',
                'reservations': '/api/reservations/',
                'categories': '/api/device-categories/',
                'locations': '/api/locations/',
                'feedback': '/api/feedback/',
                'notifications': '/api/notifications/'
            },
            'user_endpoints': {
                'profile': '/api/users/profile/',
                'activity': '/api/users/activity/',
                'change_password': '/api/users/change-password/'
            },
            'documentation': {
                'swagger_ui': '/api/docs/',
                'redoc': '/api/redoc/',
                'openapi_schema': '/api/schema/'
            }
        }
        
        return Response(documentation, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': 'Failed to generate API documentation', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def api_testing_playground(request):
    """API testing playground with sample requests"""
    try:
        playground_data = {
            'title': 'API Testing Playground',
            'description': 'Interactive API testing interface',
            'sample_requests': {
                'authentication': {
                    'login': {
                        'url': '/api/auth/login/',
                        'method': 'POST',
                        'headers': {
                            'Content-Type': 'application/json'
                        },
                        'body': {
                            'email': 'user@cardiff.ac.uk',
                            'password': 'your_password'
                        }
                    },
                    'register': {
                        'url': '/api/auth/register/',
                        'method': 'POST',
                        'headers': {
                            'Content-Type': 'application/json'
                        },
                        'body': {
                            'username': 'newuser',
                            'email': 'newuser@cardiff.ac.uk',
                            'password': 'secure_password',
                            'first_name': 'John',
                            'last_name': 'Doe'
                        }
                    }
                },
                'devices': {
                    'list_devices': {
                        'url': '/api/devices/',
                        'method': 'GET',
                        'headers': {
                            'Authorization': 'Bearer YOUR_ACCESS_TOKEN'
                        }
                    }
                }
            },
            'tools': {
                'swagger_ui': '/api/docs/',
                'redoc': '/api/redoc/',
                'schema': '/api/schema/'
            }
        }
        
        return Response(playground_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': 'Failed to generate testing playground', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@require_http_methods(["GET"])
@csrf_exempt
def api_docs_interface(request):
    """HTML interface for API documentation"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Cardiff University Robot Warehouse API</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #D82027; border-bottom: 2px solid #D82027; padding-bottom: 10px; }
            .section { margin: 20px 0; }
            .endpoint { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #D82027; }
            .method { font-weight: bold; color: #D82027; }
            a { color: #D82027; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Cardiff University Robot Warehouse API</h1>
            
            <div class="section">
                <h2>Documentation Links</h2>
                <p><a href="/api/docs/" target="_blank">Swagger UI Documentation</a></p>
                <p><a href="/api/redoc/" target="_blank">ReDoc Documentation</a></p>
                <p><a href="/api/schema/" target="_blank">OpenAPI Schema</a></p>
            </div>
            
            <div class="section">
                <h2>Authentication Endpoints</h2>
                <div class="endpoint">
                    <span class="method">POST</span> /api/auth/login/ - Standard email/password login
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/auth/register/ - User registration
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/auth/refresh/ - Refresh JWT token
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/auth/logout/ - User logout
                </div>
            </div>
            
            <div class="section">
                <h2>Main Endpoints</h2>
                <div class="endpoint">
                    <span class="method">GET</span> /api/devices/ - List all devices
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/reservations/ - List reservations
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/users/profile/ - Get user profile
                </div>
            </div>
            
            <div class="section">
                <h2>System Information</h2>
                <p>API Version: 1.0.0</p>
                <p>Authentication: JWT Bearer Token</p>
                <p>Base URL: /api/</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    from django.http import HttpResponse
    return HttpResponse(html_content, content_type='text/html')
