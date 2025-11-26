"""
Comprehensive API Documentation Configuration
Cardiff University Robot Warehouse Management System
"""

from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample, OpenApiParameter
from drf_spectacular.openapi import OpenApiTypes
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from .swagger_schemas import *


class DocumentedModelViewSet(ModelViewSet):
    """
    Base ModelViewSet with comprehensive API documentation
    """
    pass


class DocumentedAPIView(APIView):
    """
    Base APIView with comprehensive API documentation
    """
    pass


# API Health Check Documentation
health_check_schema = extend_schema(
    tags=['System'],
    summary="API Health Check",
    description="Check the health status of the API and its dependencies",
    responses={
        200: OpenApiResponse(
            description="System is healthy",
            examples=[
                OpenApiExample(
                    'Healthy System',
                    value={
                        'status': 'healthy',
                        'timestamp': '2024-01-15T10:00:00Z',
                        'version': '1.0.0',
                        'database': 'connected',
                        'cache': 'connected',
                        'services': {
                            'authentication': 'operational',
                            'notifications': 'operational',
                            'file_storage': 'operational'
                        }
                    }
                )
            ]
        ),
        503: OpenApiResponse(
            description="System is unhealthy",
            examples=[
                OpenApiExample(
                    'Unhealthy System',
                    value={
                        'status': 'unhealthy',
                        'timestamp': '2024-01-15T10:00:00Z',
                        'version': '1.0.0',
                        'database': 'disconnected',
                        'cache': 'connected',
                        'services': {
                            'authentication': 'degraded',
                            'notifications': 'operational',
                            'file_storage': 'operational'
                        },
                        'errors': [
                            'Database connection timeout',
                            'Authentication service responding slowly'
                        ]
                    }
                )
            ]
        )
    }
)


# API Statistics Documentation
api_stats_schema = extend_schema(
    tags=['System'],
    summary="API Usage Statistics",
    description="Get API usage statistics and metrics (Admin only)",
    parameters=[
        OpenApiParameter(
            name='period',
            description='Time period for statistics',
            required=False,
            type=OpenApiTypes.STR,
            enum=['hour', 'day', 'week', 'month'],
            default='day'
        ),
        OpenApiParameter(
            name='start_date',
            description='Start date for custom period',
            required=False,
            type=OpenApiTypes.DATE
        ),
        OpenApiParameter(
            name='end_date',
            description='End date for custom period',
            required=False,
            type=OpenApiTypes.DATE
        ),
    ],
    responses={
        200: OpenApiResponse(
            description="API usage statistics",
            examples=[
                OpenApiExample(
                    'Daily Statistics',
                    value={
                        'period': 'day',
                        'start_date': '2024-01-15',
                        'end_date': '2024-01-15',
                        'total_requests': 1250,
                        'unique_users': 45,
                        'endpoints': {
                            '/api/devices/': 450,
                            '/api/reservations/': 320,
                            '/api/auth/login/': 85,
                            '/api/feedback/': 25,
                            '/api/notifications/': 370
                        },
                        'status_codes': {
                            '200': 1100,
                            '201': 75,
                            '400': 45,
                            '401': 20,
                            '404': 10
                        },
                        'response_times': {
                            'average': 245,
                            'median': 180,
                            'p95': 650,
                            'p99': 1200
                        }
                    }
                )
            ]
        ),
        401: ErrorResponseSerializer,
        403: ErrorResponseSerializer,
    }
)


# Export all schema decorators for easy import
__all__ = [
    'DeviceViewSetDocumentation',
    'ReservationViewSetDocumentation',
    'FeedbackViewSetDocumentation',
    'NotificationViewSetDocumentation',
    'health_check_schema',
    'api_stats_schema',
    'jwt_login_schema',
    'token_refresh_schema',
    'logout_schema',
    'user_profile_get_schema',
    'user_profile_put_schema',
    'user_activity_schema',
    'security_audit_schema',
    'password_reset_request_schema',
    'password_reset_confirm_schema',
    'change_password_schema',
    'revoke_all_tokens_schema',
]