"""
Enhanced authentication system with JWT token management
"""

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from django.conf import settings
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.openapi import OpenApiTypes
import logging
import requests
from .models import User, UserActivity
from .serializers import UserProfileSerializer, UserActivitySerializer, UserRegistrationSerializer, LoginSerializer, PasswordResetRequestSerializer, PasswordResetConfirmSerializer
from .swagger_schemas import (
    jwt_login_schema, token_refresh_schema, logout_schema,
    user_profile_get_schema, user_profile_put_schema, user_activity_schema,
    security_audit_schema, password_reset_request_schema, password_reset_confirm_schema,
    change_password_schema, revoke_all_tokens_schema
)
from .email_service import PasswordResetService

logger = logging.getLogger(__name__)


class CustomTokenObtainPairView(TokenObtainPairView):
    """Enhanced JWT token generation with user activity tracking"""
    # Disable throttling globally per project decision
    throttle_classes = []
    
    def post(self, request, *args, **kwargs):
        try:
            response = super().post(request, *args, **kwargs)
            
            if response.status_code == 200:
                # Track login activity
                user = authenticate(
                    username=request.data.get('username'),
                    password=request.data.get('password')
                )
                if user:
                    UserActivity.objects.create(
                        user=user,
                        activity_type='login',
                        ip_address=self.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        details={'method': 'username_password'}
                    )
                    
                    # Update last login IP
                    user.last_login_ip = self.get_client_ip(request)
                    user.save(update_fields=['last_login_ip'])
            
            return response
            
        except Exception as e:
            logger.error(f"Token generation error: {str(e)}")
            return Response(
                {'error': 'Authentication failed', 'details': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class CustomTokenRefreshView(TokenRefreshView):
    """Enhanced token refresh with activity tracking and automatic rotation"""
    # Disable throttling globally per project decision
    throttle_classes = []
    
    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get('refresh')
            
            if not refresh_token:
                return Response(
                    {
                        'error': 'Refresh token is required',
                        'error_code': 'MISSING_REFRESH_TOKEN'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate refresh token before processing
            try:
                token = UntypedToken(refresh_token)
                user_id = token.get('user_id')
                user = User.objects.get(id=user_id)
            except (InvalidToken, TokenError):
                return Response(
                    {
                        'error': 'Invalid or expired refresh token',
                        'error_code': 'INVALID_REFRESH_TOKEN',
                        'help': 'Please log in again to get a new token'
                    },
                    status=status.HTTP_401_UNAUTHORIZED
                )
            except User.DoesNotExist:
                return Response(
                    {
                        'error': 'User not found',
                        'error_code': 'USER_NOT_FOUND'
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Check if user is still active
            if not user.is_active:
                return Response(
                    {
                        'error': 'User account is disabled',
                        'error_code': 'USER_DISABLED'
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            
            response = super().post(request, *args, **kwargs)
            
            if response.status_code == 200:
                # Track token refresh activity
                UserActivity.objects.create(
                    user=user,
                    activity_type='token_refresh',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={
                        'method': 'jwt_refresh',
                        'previous_token_jti': token.get('jti'),
                        'user_agent_hash': hash(request.META.get('HTTP_USER_AGENT', ''))
                    }
                )
                
                # Add additional information to response
                response.data.update({
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'is_staff': user.is_staff
                    },
                    'token_type': 'Bearer',
                    'expires_in': settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()
                })
            
            return response
            
        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}")
            return Response(
                {
                    'error': 'Token refresh failed',
                    'error_code': 'REFRESH_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class StandardLoginView(APIView):
    """Standard email/password login view that replaces Microsoft authentication"""
    permission_classes = [permissions.AllowAny]
    # Disable throttling globally per project decision
    throttle_classes = []
    
    @extend_schema(
        summary="Standard Login",
        description="Authenticate user with email and password, returning JWT tokens",
        request=LoginSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'access': {'type': 'string', 'description': 'JWT access token'},
                    'refresh': {'type': 'string', 'description': 'JWT refresh token'},
                    'user': {'type': 'object', 'description': 'User profile data'},
                    'login_method': {'type': 'string', 'description': 'Authentication method used'},
                    'message': {'type': 'string', 'description': 'Success message'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'details': {'type': 'object'}
                }
            },
            401: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'message': {'type': 'string'}
                }
            }
        }
    )
    def post(self, request, *args, **kwargs):
        """Authenticate user with email and password"""
        try:
            # Get data from request - handle both DRF and regular Django requests
            if hasattr(request, 'data'):
                data = request.data
            else:
                import json
                data = json.loads(request.body.decode('utf-8')) if request.body else {}
            
            serializer = LoginSerializer(data=data)
            
            if not serializer.is_valid():
                return Response(
                    {
                        'error': 'Invalid login data',
                        'error_code': 'VALIDATION_ERROR',
                        'details': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user = serializer.validated_data['user']
            
            # Relax login restrictions: no longer require email verification (per requirements, accounts created in admin can login directly)
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            # Add custom claims to the token
            refresh['email'] = user.email
            refresh['is_staff'] = user.is_staff
            refresh['login_method'] = 'standard_login'
            
            access_token = str(refresh.access_token)
            
            # Track login activity
            UserActivity.objects.create(
                user=user,
                activity_type='login',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'method': 'standard_login',
                    'email': user.email,
                    'login_timestamp': timezone.now().isoformat()
                }
            )
            
            # Update last login IP and timestamp
            user.last_login_ip = self.get_client_ip(request)
            user.save(update_fields=['last_login_ip'])
            
            return Response({
                'access': access_token,
                'refresh': str(refresh),
                'user': UserProfileSerializer(user).data,
                'login_method': 'standard_login',
                'message': 'Successfully authenticated',
                'token_type': 'Bearer',
                'expires_in': settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Standard login error: {str(e)}")
            return Response(
                {
                    'error': 'Authentication failed',
                    'error_code': 'AUTHENTICATION_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error',
                    'help': 'Please check your credentials and try again'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip








class RegisterView(APIView):
    """User registration endpoint with email verification"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        """Register a new user with email verification"""
        try:
            # Parse request data
            import json
            if hasattr(request, 'data'):
                data = request.data
            else:
                # Handle raw request body for testing
                if hasattr(request, 'body') and request.body:
                    data = json.loads(request.body.decode('utf-8'))
                else:
                    data = request.POST.dict()
            
            serializer = UserRegistrationSerializer(data=data)
            
            if serializer.is_valid():
                # Create user (password is hashed in serializer)
                user = serializer.save()
                
                # Send verification email
                self.send_verification_email(user, request)
                
                # Track registration activity
                UserActivity.objects.create(
                    user=user,
                    activity_type='registration',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={
                        'method': 'standard_registration',
                        'email': user.email,
                        'verification_sent': True
                    }
                )
                
                return Response({
                    'message': 'Registration successful. Please check your email to verify your account.',
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name
                    },
                    'email_verification_required': True
                }, status=status.HTTP_201_CREATED)
            
            else:
                return Response({
                    'error': 'Registration failed',
                    'error_code': 'VALIDATION_ERROR',
                    'field_errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            return Response({
                'error': 'Registration failed',
                'error_code': 'REGISTRATION_ERROR',
                'details': str(e) if settings.DEBUG else 'Internal server error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def send_verification_email(self, user, request):
        """Send email verification email to user"""
        try:
            from .email_service import EmailVerificationService
            
            # Send email using the email service
            success = EmailVerificationService.send_verification_email(user)
            
            if not success:
                logger.warning(f"Failed to send verification email to {user.email}")
            
        except Exception as e:
            logger.error(f"Failed to send verification email to {user.email}: {str(e)}")
            # Don't fail registration if email sending fails
    

    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class EmailVerificationView(APIView):
    """Email verification endpoint"""
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Verify Email Address",
        description="Verify user's email address using verification token",
        parameters=[
            OpenApiParameter(
                name='token',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=True,
                description='Email verification token'
            ),
            OpenApiParameter(
                name='user_id',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=True,
                description='User ID'
            )
        ],
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'integer'},
                            'email': {'type': 'string'},
                            'email_verified': {'type': 'boolean'}
                        }
                    }
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'}
                }
            },
            404: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'}
                }
            }
        }
    )
    def get(self, request):
        """Verify email using token from URL parameters"""
        try:
            token = request.GET.get('token')
            user_id = request.GET.get('user_id')
            
            if not token or not user_id:
                return Response({
                    'error': 'Verification token and user ID are required',
                    'error_code': 'MISSING_PARAMETERS'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Use the email service to verify the token
            from .email_service import EmailVerificationService
            
            success, message = EmailVerificationService.verify_user_email(token, user_id)
            
            if success:
                # Get the user to return user info
                try:
                    user = User.objects.get(id=user_id)
                    return Response({
                        'message': message,
                        'user': {
                            'id': user.id,
                            'email': user.email,
                            'email_verified': user.email_verified
                        }
                    }, status=status.HTTP_200_OK)
                except User.DoesNotExist:
                    return Response({
                        'error': 'User not found',
                        'error_code': 'USER_NOT_FOUND'
                    }, status=status.HTTP_404_NOT_FOUND)
            else:
                return Response({
                    'error': message,
                    'error_code': 'VERIFICATION_FAILED'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            return Response({
                'error': 'Email verification failed',
                'error_code': 'VERIFICATION_ERROR',
                'details': str(e) if settings.DEBUG else 'Internal server error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @extend_schema(
        summary="Resend Email Verification",
        description="Resend email verification link to user's email address",
        request={
            'type': 'object',
            'properties': {
                'email': {
                    'type': 'string',
                    'format': 'email',
                    'description': 'Email address to send verification to'
                }
            },
            'required': ['email']
        },
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'}
                }
            },
            429: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'}
                }
            }
        }
    )
    def post(self, request):
        """Resend verification email"""
        try:
            # Parse request data
            import json
            if hasattr(request, 'data'):
                data = request.data
            else:
                # Handle raw request body for testing
                if hasattr(request, 'body') and request.body:
                    data = json.loads(request.body.decode('utf-8'))
                else:
                    data = request.POST.dict()
            
            email = data.get('email')
            
            if not email:
                return Response({
                    'error': 'Email address is required',
                    'error_code': 'MISSING_EMAIL'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                user = User.objects.get(email=email, email_verified=False)
            except User.DoesNotExist:
                # Don't reveal if email exists for security
                return Response({
                    'message': 'If the email exists and is unverified, a verification email has been sent.'
                }, status=status.HTTP_200_OK)
            
            # Check rate limiting (max 3 emails per hour)
            if user.email_verification_sent_at:
                from datetime import timedelta
                one_hour_ago = timezone.now() - timedelta(hours=1)
                if user.email_verification_sent_at > one_hour_ago:
                    return Response({
                        'error': 'Verification email was sent recently. Please wait before requesting another.',
                        'error_code': 'RATE_LIMITED'
                    }, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
            # Send new verification email
            self.send_verification_email(user, request)
            
            return Response({
                'message': 'Verification email sent successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Resend verification email error: {str(e)}")
            return Response({
                'error': 'Failed to send verification email',
                'error_code': 'EMAIL_SEND_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def send_verification_email(self, user, request):
        """Send verification email"""
        try:
            from .email_service import EmailVerificationService
            
            # Send email using the email service
            success = EmailVerificationService.send_verification_email(user)
            
            if not success:
                logger.warning(f"Failed to send verification email to {user.email}")
            
        except Exception as e:
            logger.error(f"Failed to send verification email: {str(e)}")
            raise
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class PasswordResetRequestView(APIView):
    """Password reset request endpoint"""
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Request Password Reset",
        description="Send password reset email to user's registered email address",
        request=PasswordResetRequestSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'email': {'type': 'string', 'description': 'Email address where reset link was sent'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'details': {'type': 'object'}
                }
            },
            429: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'message': {'type': 'string'}
                }
            }
        }
    )
    def post(self, request, *args, **kwargs):
        """Request password reset email"""
        try:
            serializer = PasswordResetRequestSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(
                    {
                        'error': 'Invalid request data',
                        'error_code': 'VALIDATION_ERROR',
                        'details': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            email = serializer.validated_data['email']
            
            try:
                user = User.objects.get(email=email)
                
                # Check if user is active
                if not user.is_active:
                    return Response(
                        {
                            'error': 'Account is disabled',
                            'error_code': 'ACCOUNT_DISABLED',
                            'message': 'This account has been disabled. Please contact support.'
                        },
                        status=status.HTTP_403_FORBIDDEN
                    )
                
                # Send password reset email
                success = PasswordResetService.send_password_reset_email(user)
                
                if success:
                    # Track password reset request activity
                    UserActivity.objects.create(
                        user=user,
                        activity_type='password_reset_request',
                        ip_address=self.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        details={
                            'email': email,
                            'method': 'email_reset'
                        }
                    )
                    
                    return Response({
                        'message': 'Password reset email sent successfully',
                        'email': email,
                        'help': 'Please check your email for password reset instructions'
                    }, status=status.HTTP_200_OK)
                else:
                    return Response(
                        {
                            'error': 'Failed to send password reset email',
                            'error_code': 'EMAIL_SEND_FAILED',
                            'message': 'Please try again later or contact support'
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
                
            except User.DoesNotExist:
                # For security reasons, don't reveal if email exists or not
                # Always return success message
                return Response({
                    'message': 'If an account with this email exists, a password reset email has been sent',
                    'email': email,
                    'help': 'Please check your email for password reset instructions'
                }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Password reset request error: {str(e)}")
            return Response(
                {
                    'error': 'Password reset request failed',
                    'error_code': 'REQUEST_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class PasswordResetConfirmView(APIView):
    """Password reset confirmation endpoint"""
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Confirm Password Reset",
        description="Reset user password using reset token",
        request=PasswordResetConfirmSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'user_id': {'type': 'integer', 'description': 'User ID'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'details': {'type': 'object'}
                }
            },
            401: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'message': {'type': 'string'}
                }
            }
        }
    )
    def post(self, request, *args, **kwargs):
        """Confirm password reset with token"""
        try:
            serializer = PasswordResetConfirmSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(
                    {
                        'error': 'Invalid reset data',
                        'error_code': 'VALIDATION_ERROR',
                        'details': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = serializer.validated_data['token']
            new_password = serializer.validated_data['new_password']
            user_id = request.data.get('user_id')
            
            if not user_id:
                return Response(
                    {
                        'error': 'User ID is required',
                        'error_code': 'MISSING_USER_ID',
                        'message': 'User ID must be provided for password reset'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Reset password using the service
            success, message = PasswordResetService.reset_user_password(token, user_id, new_password)
            
            if success:
                try:
                    user = User.objects.get(id=user_id)
                    
                    # Track password reset completion activity
                    UserActivity.objects.create(
                        user=user,
                        activity_type='password_change',
                        ip_address=self.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        details={
                            'method': 'email_reset_confirm',
                            'reset_timestamp': timezone.now().isoformat()
                        }
                    )
                    
                    return Response({
                        'message': 'Password reset successful',
                        'user_id': user.id,
                        'help': 'You can now log in with your new password'
                    }, status=status.HTTP_200_OK)
                    
                except User.DoesNotExist:
                    return Response(
                        {
                            'error': 'User not found',
                            'error_code': 'USER_NOT_FOUND',
                            'message': 'The specified user does not exist'
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                return Response(
                    {
                        'error': 'Password reset failed',
                        'error_code': 'RESET_FAILED',
                        'message': message
                    },
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
        except Exception as e:
            logger.error(f"Password reset confirmation error: {str(e)}")
            return Response(
                {
                    'error': 'Password reset confirmation failed',
                    'error_code': 'CONFIRMATION_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class LogoutView(APIView):
    """Enhanced logout with token blacklisting and activity tracking"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            # Get refresh token from request
            refresh_token = request.data.get('refresh_token')
            
            if refresh_token:
                try:
                    # Blacklist the refresh token
                    token = RefreshToken(refresh_token)
                    token.blacklist()
                except Exception as e:
                    logger.warning(f"Token blacklisting failed: {str(e)}")
            
            # Track logout activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='logout',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={'method': 'api_logout'}
            )
            
            # Django logout (for session-based auth)
            logout(request)
            
            return Response(
                {'message': 'Successfully logged out'},
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Logout error: {str(e)}")
            return Response(
                {'error': 'Logout failed', 'details': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class ProfileUpdateView(APIView):
    """Enhanced user profile management endpoint with email verification support"""
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get User Profile",
        description="Retrieve current user's profile information",
        responses={
            200: UserProfileSerializer,
            401: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'}
                }
            }
        }
    )
    def get(self, request):
        """Get current user profile"""
        try:
            serializer = UserProfileSerializer(request.user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Profile retrieval error: {str(e)}")
            return Response(
                {
                    'error': 'Failed to retrieve profile',
                    'error_code': 'PROFILE_RETRIEVAL_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @extend_schema(
        summary="Update User Profile",
        description="Update user profile information with email verification support",
        request=UserProfileSerializer,
        responses={
            200: UserProfileSerializer,
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'details': {'type': 'object'}
                }
            }
        }
    )
    def put(self, request):
        """Update user profile with email verification support"""
        try:
            # Check if email is being changed
            new_email = request.data.get('email')
            email_changed = new_email and new_email != request.user.email
            
            # Store original email for verification logic
            original_email = request.user.email
            
            serializer = UserProfileSerializer(
                request.user, 
                data=request.data, 
                partial=True
            )
            
            if serializer.is_valid():
                # If email is being changed, handle verification
                if email_changed:
                    # Temporarily save the new email but mark as unverified
                    user = serializer.save()
                    user.email_verified = False
                    user.save(update_fields=['email_verified'])
                    
                    # Send verification email to new address
                    try:
                        from .email_service import EmailVerificationService
                        # Create a temporary user object with the new email for verification
                        temp_user = User(
                            id=user.id,
                            username=user.username,
                            email=new_email,
                            first_name=user.first_name,
                            last_name=user.last_name
                        )
                        EmailVerificationService.send_verification_email(temp_user)
                        
                        # Track email change activity
                        UserActivity.objects.create(
                            user=request.user,
                            activity_type='email_change',
                            ip_address=self.get_client_ip(request),
                            user_agent=request.META.get('HTTP_USER_AGENT', ''),
                            details={
                                'old_email': original_email,
                                'new_email': new_email,
                                'verification_sent': True
                            }
                        )
                        
                        response_data = serializer.data
                        response_data['message'] = 'Profile updated. Please verify your new email address.'
                        response_data['email_verification_required'] = True
                        
                        return Response(response_data, status=status.HTTP_200_OK)
                        
                    except Exception as email_error:
                        logger.error(f"Email verification sending failed: {str(email_error)}")
                        # Revert email change if verification email fails
                        user.email = original_email
                        user.save(update_fields=['email'])
                        
                        return Response(
                            {
                                'error': 'Profile updated but failed to send verification email',
                                'error_code': 'EMAIL_VERIFICATION_FAILED',
                                'details': 'Please try updating your email again later'
                            },
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR
                        )
                else:
                    # Normal profile update without email change
                    serializer.save()
                
                # Track profile update activity
                UserActivity.objects.create(
                    user=request.user,
                    activity_type='profile_update',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={
                        'updated_fields': list(request.data.keys()),
                        'email_changed': email_changed
                    }
                )
                
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return Response(
                    {
                        'error': 'Validation failed',
                        'error_code': 'VALIDATION_ERROR',
                        'details': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as e:
            logger.error(f"Profile update error: {str(e)}")
            return Response(
                {
                    'error': 'Failed to update profile',
                    'error_code': 'PROFILE_UPDATE_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# Keep the old UserProfileView for backward compatibility
class UserProfileView(ProfileUpdateView):
    """Backward compatibility alias for ProfileUpdateView"""
    pass


class ChangePasswordView(APIView):
    """Enhanced password change endpoint with proper validation and security"""
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Change Password",
        description="Change user password with current password verification",
        request={
            'type': 'object',
            'properties': {
                'current_password': {'type': 'string', 'description': 'Current password'},
                'new_password': {'type': 'string', 'description': 'New password'},
                'confirm_password': {'type': 'string', 'description': 'Confirm new password'}
            },
            'required': ['current_password', 'new_password', 'confirm_password']
        },
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'},
                    'success': {'type': 'boolean'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string'},
                    'error_code': {'type': 'string'},
                    'details': {'type': 'object'}
                }
            }
        }
    )
    def post(self, request):
        """Change user password with proper validation"""
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError as DjangoValidationError
        from .serializers import PasswordChangeSerializer
        
        try:
            # Use the existing serializer for validation
            serializer = PasswordChangeSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(
                    {
                        'error': 'Password validation failed',
                        'error_code': 'VALIDATION_ERROR',
                        'details': serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verify current password
            current_password = serializer.validated_data['current_password']
            if not request.user.check_password(current_password):
                return Response(
                    {
                        'error': 'Current password is incorrect',
                        'error_code': 'INVALID_CURRENT_PASSWORD',
                        'message': 'Please enter your current password correctly'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Set new password
            new_password = serializer.validated_data['new_password']
            request.user.set_password(new_password)
            request.user.save()
            
            # Track password change activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='password_change',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'method': 'user_initiated',
                    'timestamp': timezone.now().isoformat(),
                    'ip_address': self.get_client_ip(request)
                }
            )
            
            logger.info(f"Password changed successfully for user: {request.user.username}")
            
            return Response(
                {
                    'message': 'Password changed successfully',
                    'success': True,
                    'timestamp': timezone.now().isoformat()
                },
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Password change error for user {request.user.username}: {str(e)}")
            return Response(
                {
                    'error': 'Failed to change password',
                    'error_code': 'PASSWORD_CHANGE_ERROR',
                    'details': str(e) if settings.DEBUG else 'Internal server error',
                    'help': 'Please try again or contact support if the problem persists'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class UserActivityView(APIView):
    """Enhanced user activity tracking endpoint with filtering and pagination"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get user's activity history with filtering options"""
        try:
            # Get query parameters
            activity_type = request.query_params.get('activity_type')
            days = request.query_params.get('days', 30)
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 20))
            
            # Validate parameters
            try:
                days = int(days)
                if days < 1 or days > 365:
                    days = 30
            except ValueError:
                days = 30
            
            if page_size > 100:
                page_size = 100
            
            # Build query
            from datetime import timedelta
            cutoff_date = timezone.now() - timedelta(days=days)
            
            activities = UserActivity.objects.filter(
                user=request.user,
                created_at__gte=cutoff_date
            )
            
            # Filter by activity type if specified
            if activity_type:
                activities = activities.filter(activity_type=activity_type)
            
            # Order by most recent first
            activities = activities.order_by('-created_at')
            
            # Pagination
            total_count = activities.count()
            start_index = (page - 1) * page_size
            end_index = start_index + page_size
            activities_page = activities[start_index:end_index]
            
            # Serialize data
            serializer = UserActivitySerializer(activities_page, many=True)
            
            # Get activity statistics
            activity_stats = self.get_activity_statistics(request.user, cutoff_date)
            
            return Response({
                'activities': serializer.data,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total_count': total_count,
                    'total_pages': (total_count + page_size - 1) // page_size,
                    'has_next': end_index < total_count,
                    'has_previous': page > 1
                },
                'statistics': activity_stats,
                'filters': {
                    'activity_type': activity_type,
                    'days': days
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Activity retrieval error: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve activity', 'details': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_activity_statistics(self, user, cutoff_date):
        """Get activity statistics for the user"""
        try:
            from django.db.models import Count
            
            # Get activity counts by type
            activity_counts = UserActivity.objects.filter(
                user=user,
                created_at__gte=cutoff_date
            ).values('activity_type').annotate(
                count=Count('id')
            ).order_by('-count')
            
            # Get login statistics
            login_activities = UserActivity.objects.filter(
                user=user,
                activity_type='login',
                created_at__gte=cutoff_date
            )
            
            # Get unique IP addresses
            unique_ips = login_activities.values_list('ip_address', flat=True).distinct().count()
            
            # Get most recent login
            last_login = login_activities.order_by('-created_at').first()
            
            return {
                'total_activities': sum(item['count'] for item in activity_counts),
                'activity_breakdown': list(activity_counts),
                'unique_login_ips': unique_ips,
                'last_login': {
                    'timestamp': last_login.created_at if last_login else None,
                    'ip_address': last_login.ip_address if last_login else None,
                    'method': last_login.details.get('method') if last_login else None
                }
            }
            
        except Exception as e:
            logger.error(f"Error calculating activity statistics: {str(e)}")
            return {}


class SessionManagementView(APIView):
    """Session management endpoint for viewing and managing user sessions"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get user's active sessions"""
        try:
            from django.contrib.sessions.models import Session
            from django.utils import timezone
            
            # Get all active sessions
            active_sessions = Session.objects.filter(expire_date__gte=timezone.now())
            user_sessions = []
            current_session_key = request.session.session_key
            
            for session in active_sessions:
                session_data = session.get_decoded()
                if session_data.get('_auth_user_id') == str(request.user.id):
                    # Get additional session info from UserActivity
                    recent_activity = UserActivity.objects.filter(
                        user=request.user,
                        session_key=session.session_key
                    ).order_by('-created_at').first()
                    
                    session_info = {
                        'session_key': session.session_key,
                        'expire_date': session.expire_date,
                        'is_current': session.session_key == current_session_key,
                        'ip_address': recent_activity.ip_address if recent_activity else None,
                        'user_agent': recent_activity.user_agent if recent_activity else None,
                        'last_activity': recent_activity.created_at if recent_activity else None,
                        'location': self.get_location_from_ip(recent_activity.ip_address) if recent_activity else None,
                        'device_type': self.get_device_type(recent_activity.user_agent) if recent_activity else None
                    }
                    user_sessions.append(session_info)
            
            return Response({
                'sessions': user_sessions,
                'total_sessions': len(user_sessions)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Session retrieval error: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve sessions', 'details': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request):
        """Terminate specific sessions or all sessions except current"""
        try:
            from django.contrib.sessions.models import Session
            
            session_key = request.data.get('session_key')
            terminate_all = request.data.get('terminate_all', False)
            
            if terminate_all:
                # Terminate all sessions except current
                current_session_key = request.session.session_key
                Session.objects.filter(
                    session_data__contains=f'"_auth_user_id":"{request.user.id}"'
                ).exclude(session_key=current_session_key).delete()
                
                # Track activity
                UserActivity.objects.create(
                    user=request.user,
                    activity_type='logout',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={'method': 'terminate_all_sessions'}
                )
                
                return Response(
                    {'message': 'All other sessions terminated successfully'},
                    status=status.HTTP_200_OK
                )
            
            elif session_key:
                # Terminate specific session
                if session_key == request.session.session_key:
                    return Response(
                        {'error': 'Cannot terminate current session'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                Session.objects.filter(session_key=session_key).delete()
                
                # Track activity
                UserActivity.objects.create(
                    user=request.user,
                    activity_type='logout',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={'method': 'terminate_session', 'session_key': session_key}
                )
                
                return Response(
                    {'message': 'Session terminated successfully'},
                    status=status.HTTP_200_OK
                )
            
            else:
                return Response(
                    {'error': 'session_key or terminate_all parameter required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as e:
            logger.error(f"Session termination error: {str(e)}")
            return Response(
                {'error': 'Failed to terminate session', 'details': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_location_from_ip(self, ip_address):
        """Get approximate location from IP address (placeholder)"""
        # In a real implementation, you would use a GeoIP service
        if not ip_address or ip_address in ['127.0.0.1', 'localhost']:
            return 'Local'
        return 'Unknown Location'
    
    def get_device_type(self, user_agent):
        """Extract device type from user agent"""
        if not user_agent:
            return 'Unknown'
        
        user_agent = user_agent.lower()
        if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
            return 'Mobile'
        elif 'tablet' in user_agent or 'ipad' in user_agent:
            return 'Tablet'
        else:
            return 'Desktop'


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Change user password with proper validation"""
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError
    
    try:
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        if not all([current_password, new_password, confirm_password]):
            return Response(
                {'error': 'All password fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_password != confirm_password:
            return Response(
                {'error': 'New passwords do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify current password
        if not request.user.check_password(current_password):
            return Response(
                {'error': 'Current password is incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate new password strength
        try:
            validate_password(new_password, request.user)
        except ValidationError as e:
            return Response(
                {
                    'error': 'Password validation failed',
                    'details': list(e.messages)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password
        request.user.set_password(new_password)
        request.user.save()
        
        # Track password change activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='password_change',
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={'method': 'user_initiated'}
        )
        
        return Response(
            {'message': 'Password changed successfully'},
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        logger.error(f"Password change error: {str(e)}")
        return Response(
            {'error': 'Failed to change password', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_info(request):
    """Get current user information"""
    try:
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"User info error: {str(e)}")
        return Response(
            {'error': 'Failed to retrieve user info', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def password_reset_request(request):
    """Request password reset via email"""
    from .serializers import PasswordResetRequestSerializer
    from .email_service import send_password_reset_email
    
    try:
        serializer = PasswordResetRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            email = serializer.validated_data['email']
            user = User.objects.get(email=email)
            
            # Send password reset email
            if send_password_reset_email(user):
                # Track password reset request activity
                UserActivity.objects.create(
                    user=user,
                    activity_type='password_change',
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details={'method': 'reset_request', 'email': email}
                )
                
                return Response(
                    {
                        'message': 'Password reset email sent successfully',
                        'email': email
                    },
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'error': 'Failed to send password reset email'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        else:
            return Response(
                {'error': 'Validation failed', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        logger.error(f"Password reset request error: {str(e)}")
        return Response(
            {'error': 'Failed to process password reset request', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def password_reset_confirm(request):
    """Confirm password reset with token"""
    from .serializers import PasswordResetConfirmSerializer
    from .email_service import reset_user_password
    
    try:
        serializer = PasswordResetConfirmSerializer(data=request.data)
        
        if serializer.is_valid():
            token = serializer.validated_data['token']
            new_password = serializer.validated_data['new_password']
            user_id = request.data.get('user_id')
            
            if not user_id:
                return Response(
                    {'error': 'User ID is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Reset password
            success, message = reset_user_password(token, user_id, new_password)
            
            if success:
                return Response(
                    {'message': message},
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'error': message},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(
                {'error': 'Validation failed', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        logger.error(f"Password reset confirm error: {str(e)}")
        return Response(
            {'error': 'Failed to reset password', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_reset_token(request):
    """Verify password reset token validity"""
    from .email_service import PasswordResetService
    
    try:
        token = request.data.get('token')
        user_id = request.data.get('user_id')
        
        if not token or not user_id:
            return Response(
                {
                    'error': 'Token and user ID are required',
                    'error_code': 'MISSING_PARAMETERS'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify token
        success, message = PasswordResetService.verify_reset_token(token, user_id)
        
        if success:
            # Get user information for additional context
            try:
                user = User.objects.get(id=user_id)
                return Response(
                    {
                        'valid': True,
                        'message': 'Token is valid',
                        'expires_in_hours': PasswordResetService.PASSWORD_RESET_EXPIRY_HOURS,
                        'user': {
                            'email': user.email,
                            'username': user.username,
                            'first_name': user.first_name,
                            'last_name': user.last_name
                        }
                    },
                    status=status.HTTP_200_OK
                )
            except User.DoesNotExist:
                return Response(
                    {
                        'valid': False,
                        'message': 'User not found',
                        'error_code': 'USER_NOT_FOUND'
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            return Response(
                {
                    'valid': False,
                    'message': 'Token is invalid or expired',
                    'error_code': 'INVALID_TOKEN'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        logger.error(f"Token verification error: {str(e)}")
        return Response(
            {
                'error': 'Failed to verify token',
                'error_code': 'VERIFICATION_ERROR',
                'details': str(e) if settings.DEBUG else 'Internal server error'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def revoke_all_tokens(request):
    """Revoke all JWT tokens for the current user (logout from all devices)"""
    try:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
        
        # Get all outstanding tokens for the user
        tokens = OutstandingToken.objects.filter(user=request.user)
        
        # Blacklist all tokens
        for token in tokens:
            try:
                refresh_token = RefreshToken(token.token)
                refresh_token.blacklist()
            except Exception as e:
                logger.warning(f"Failed to blacklist token {token.id}: {str(e)}")
        
        # Track the activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='logout',
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={'method': 'revoke_all_tokens', 'tokens_revoked': tokens.count()}
        )
        
        return Response(
            {
                'message': f'Successfully revoked {tokens.count()} tokens',
                'tokens_revoked': tokens.count()
            },
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        logger.error(f"Token revocation error: {str(e)}")
        return Response(
            {'error': 'Failed to revoke tokens', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def get_client_ip(request):
    """Utility function to get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip