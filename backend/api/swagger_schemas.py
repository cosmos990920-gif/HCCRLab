"""
API documentation schemas for DRF Spectacular
"""

from rest_framework import serializers
from drf_spectacular.utils import extend_schema, OpenApiExample
from drf_spectacular.openapi import OpenApiTypes


# Request/Response Serializers for API Documentation

class LoginRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(help_text="User email address")
    password = serializers.CharField(help_text="User password")


class LoginResponseSerializer(serializers.Serializer):
    access = serializers.CharField(help_text="JWT access token")
    refresh = serializers.CharField(help_text="JWT refresh token")


class TokenRefreshRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField(help_text="JWT refresh token")


class TokenRefreshResponseSerializer(serializers.Serializer):
    access = serializers.CharField(help_text="New JWT access token")


class UserRegistrationRequestSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Username")
    email = serializers.EmailField(help_text="Email address")
    password = serializers.CharField(help_text="Password")
    first_name = serializers.CharField(help_text="First name", required=False)
    last_name = serializers.CharField(help_text="Last name", required=False)


class UserRegistrationResponseSerializer(serializers.Serializer):
    message = serializers.CharField(help_text="Success message")
    user = serializers.DictField(help_text="User information")


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(help_text="Email address for password reset")


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(help_text="Password reset token")
    password = serializers.CharField(help_text="New password")


class ChangePasswordRequestSerializer(serializers.Serializer):
    old_password = serializers.CharField(help_text="Current password")
    new_password = serializers.CharField(help_text="New password")


class ErrorResponseSerializer(serializers.Serializer):
    error = serializers.CharField(help_text="Error message")
    error_code = serializers.CharField(help_text="Error code", required=False)
    details = serializers.DictField(help_text="Error details", required=False)


class UserProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField(help_text="User ID")
    username = serializers.CharField(help_text="Username")
    email = serializers.EmailField(help_text="Email address")
    first_name = serializers.CharField(help_text="First name")
    last_name = serializers.CharField(help_text="Last name")
    is_staff = serializers.BooleanField(help_text="Staff status")


class UserActivitySerializer(serializers.Serializer):
    id = serializers.IntegerField(help_text="Activity ID")
    activity_type = serializers.CharField(help_text="Type of activity")
    timestamp = serializers.DateTimeField(help_text="Activity timestamp")
    ip_address = serializers.CharField(help_text="IP address")
    user_agent = serializers.CharField(help_text="User agent")


# Schema definitions for API endpoints

jwt_login_schema = extend_schema(
    tags=['Authentication'],
    summary="Standard Login",
    description="Authenticate user with email and password to receive JWT tokens",
    request=LoginRequestSerializer,
    responses={
        200: LoginResponseSerializer,
        400: ErrorResponseSerializer,
        401: ErrorResponseSerializer,
    },
    examples=[
        OpenApiExample(
            'Valid Login',
            value={
                'email': 'user@cardiff.ac.uk',
                'password': 'password123'
            },
            request_only=True,
        ),
        OpenApiExample(
            'Successful Response',
            value={
                'access': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                'refresh': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                'user': {
                    'id': 1,
                    'username': 'user@cardiff.ac.uk',
                    'email': 'user@cardiff.ac.uk',
                    'first_name': 'John',
                    'last_name': 'Doe'
                },
                'login_method': 'standard_login',
                'message': 'Successfully authenticated'
            },
            response_only=True,
            status_codes=['200'],
        ),
    ]
)

token_refresh_schema = extend_schema(
    tags=['Authentication'],
    summary="Refresh JWT Token",
    description="Refresh JWT access token using refresh token",
    request=TokenRefreshRequestSerializer,
    responses={
        200: TokenRefreshResponseSerializer,
        400: ErrorResponseSerializer,
        401: ErrorResponseSerializer,
    }
)

logout_schema = extend_schema(
    tags=['Authentication'],
    summary="Logout",
    description="Logout user and invalidate tokens",
    responses={
        200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
        401: ErrorResponseSerializer,
    }
)

user_profile_get_schema = extend_schema(
    tags=['Users'],
    summary="Get User Profile",
    description="Get current user's profile information",
    responses={
        200: UserProfileSerializer,
        401: ErrorResponseSerializer,
    }
)

user_profile_put_schema = extend_schema(
    tags=['Users'],
    summary="Update User Profile",
    description="Update current user's profile information",
    request=UserProfileSerializer,
    responses={
        200: UserProfileSerializer,
        400: ErrorResponseSerializer,
        401: ErrorResponseSerializer,
    }
)

user_activity_schema = extend_schema(
    tags=['Users'],
    summary="Get User Activity",
    description="Get current user's activity history",
    responses={
        200: UserActivitySerializer(many=True),
        401: ErrorResponseSerializer,
    }
)

security_audit_schema = extend_schema(
    tags=['Users'],
    summary="Security Audit",
    description="Get security audit information for current user",
    responses={
        200: {'type': 'object', 'properties': {'audit_data': {'type': 'object'}}},
        401: ErrorResponseSerializer,
    }
)

password_reset_request_schema = extend_schema(
    tags=['Authentication'],
    summary="Request Password Reset",
    description="Send password reset email to user",
    request=PasswordResetRequestSerializer,
    responses={
        200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
        400: ErrorResponseSerializer,
    }
)

password_reset_confirm_schema = extend_schema(
    tags=['Authentication'],
    summary="Confirm Password Reset",
    description="Reset password using token from email",
    request=PasswordResetConfirmSerializer,
    responses={
        200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
        400: ErrorResponseSerializer,
    }
)

change_password_schema = extend_schema(
    tags=['Users'],
    summary="Change Password",
    description="Change user's password",
    request=ChangePasswordRequestSerializer,
    responses={
        200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
        400: ErrorResponseSerializer,
        401: ErrorResponseSerializer,
    }
)

revoke_all_tokens_schema = extend_schema(
    tags=['Authentication'],
    summary="Revoke All Tokens",
    description="Revoke all JWT tokens for current user",
    responses={
        200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
        401: ErrorResponseSerializer,
    }
)