"""
Email service for authentication-related emails
Handles email verification and password reset functionality
"""

import secrets
import hashlib
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.cache import cache
import logging
import os
import requests
import time
from smtplib import SMTPException

User = get_user_model()
logger = logging.getLogger(__name__)

# Fallback storage for when cache is not available
_token_storage = {}

# Email sending configuration
EMAIL_RETRY_ATTEMPTS = 3
EMAIL_RETRY_DELAY = 2  # seconds
EMAIL_RATE_LIMIT_DELAY = 1  # seconds between emails

# Import email queue for async sending
try:
    from .email_queue import send_email_async
    EMAIL_QUEUE_AVAILABLE = True
except ImportError:
    EMAIL_QUEUE_AVAILABLE = False
    logger.warning("Email queue not available, emails will be sent synchronously")


class EmailService:
    """Service for handling authentication-related emails"""
    
    # Token configuration
    EMAIL_VERIFICATION_EXPIRY_HOURS = 48
    PASSWORD_RESET_EXPIRY_HOURS = 24
    TOKEN_LENGTH = 32
    
    @classmethod
    def generate_secure_token(cls):
        """Generate a secure random token"""
        return secrets.token_urlsafe(cls.TOKEN_LENGTH)
    
    @classmethod
    def hash_token(cls, token):
        """Create a hash of the token for secure storage"""
        return hashlib.sha256(token.encode()).hexdigest()
    
    @classmethod
    def store_token(cls, cache_key, token_data, expiry_hours):
        """Store token data in cache with fallback to memory storage"""
        try:
            cache.set(cache_key, token_data, timeout=expiry_hours * 3600)
        except Exception as e:
            logger.warning(f"Cache unavailable, using fallback storage: {str(e)}")
            # Use fallback storage when cache is not available
            _token_storage[cache_key] = {
                **token_data,
                'expires_at': timezone.now() + timedelta(hours=expiry_hours)
            }
    
    @classmethod
    def get_token_data(cls, cache_key):
        """Retrieve token data from cache or fallback storage"""
        token_data = None
        try:
            token_data = cache.get(cache_key)
        except Exception as e:
            logger.warning(f"Cache unavailable, checking fallback storage: {str(e)}")
            # Check fallback storage
            token_data = _token_storage.get(cache_key)
            if token_data and 'expires_at' in token_data:
                # Check if token has expired in fallback storage
                if timezone.now() > token_data['expires_at']:
                    del _token_storage[cache_key]
                    token_data = None
        return token_data
    
    @classmethod
    def invalidate_token(cls, cache_key):
        """Remove token from cache and fallback storage"""
        try:
            cache.delete(cache_key)
        except Exception as e:
            logger.warning(f"Cache unavailable for token invalidation: {str(e)}")
        
        # Also remove from fallback storage
        _token_storage.pop(cache_key, None)
    
    @classmethod
    def send_email(cls, subject, template_name, context, recipient_email, use_queue=True):
        """Send email using both HTML and plain text templates (prefers Mailtrap API if configured)."""
        # Render email templates
        html_message = render_to_string(f'emails/{template_name}.html', context)
        plain_message = render_to_string(f'emails/{template_name}.txt', context)

        # Try Mailtrap API first if configured (always synchronous)
        api_token = os.getenv('MAILTRAP_API_TOKEN')
        if api_token:
            if cls._send_via_mailtrap_api(subject, plain_message, html_message, recipient_email):
                logger.info(f"Email (Mailtrap API) sent to {recipient_email}: {subject}")
                return True
            # If API fails, fall back to SMTP

        # Use email queue if available and requested
        if use_queue and EMAIL_QUEUE_AVAILABLE:
            send_email_async(subject, plain_message, recipient_email, html_message, priority=5)
            logger.info(f"Email queued for {recipient_email}: {subject}")
            return True

        # Fallback to synchronous sending with retry mechanism
        return cls._send_with_retry(
            subject=subject,
            message=plain_message,
            recipient_email=recipient_email,
            html_message=html_message
        )
    
    @classmethod
    def _send_with_retry(cls, subject, message, recipient_email, html_message=None):
        """Send email with retry mechanism for rate limiting"""
        last_error = None
        
        for attempt in range(EMAIL_RETRY_ATTEMPTS):
            try:
                # Add delay between attempts to avoid rate limiting
                if attempt > 0:
                    delay = EMAIL_RETRY_DELAY * (2 ** (attempt - 1))  # Exponential backoff
                    logger.info(f"Retrying email send (attempt {attempt + 1}/{EMAIL_RETRY_ATTEMPTS}) after {delay}s delay")
                    time.sleep(delay)
                
                # Add small delay between all emails to avoid rate limiting
                time.sleep(EMAIL_RATE_LIMIT_DELAY)
                
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient_email],
                    html_message=html_message,
                    fail_silently=False
                )
                logger.info(f"Email (SMTP) sent to {recipient_email}: {subject}")
                return True
                
            except SMTPException as e:
                last_error = e
                error_str = str(e).lower()
                
                # Check if it's a rate limiting error
                if 'connection refused' in error_str or '111' in error_str:
                    logger.warning(f"SMTP connection refused (attempt {attempt + 1}/{EMAIL_RETRY_ATTEMPTS}): {str(e)}")
                    if attempt < EMAIL_RETRY_ATTEMPTS - 1:
                        continue  # Retry
                elif 'rate limit' in error_str or '421' in error_str or '450' in error_str:
                    logger.warning(f"SMTP rate limit hit (attempt {attempt + 1}/{EMAIL_RETRY_ATTEMPTS}): {str(e)}")
                    if attempt < EMAIL_RETRY_ATTEMPTS - 1:
                        continue  # Retry
                else:
                    logger.error(f"SMTP error sending email to {recipient_email}: {str(e)}")
                    break  # Don't retry for other errors
                    
            except Exception as e:
                last_error = e
                logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
                break  # Don't retry for non-SMTP errors
        
        logger.error(f"Failed to send email after {EMAIL_RETRY_ATTEMPTS} attempts: {str(last_error)}")
        return False

    @classmethod
    def send_raw_email(cls, subject, plain_message, html_message, recipient_email, use_queue=True):
        """Send a pre-rendered email (plain/html). Uses Mailtrap API when available, else SMTP."""
        api_token = os.getenv('MAILTRAP_API_TOKEN')
        if api_token:
            if cls._send_via_mailtrap_api(subject, plain_message, html_message, recipient_email):
                return True
        
        # Use email queue if available and requested
        if use_queue and EMAIL_QUEUE_AVAILABLE:
            send_email_async(subject, plain_message or '', recipient_email, html_message, priority=5)
            logger.info(f"Raw email queued for {recipient_email}: {subject}")
            return True
        
        # Use retry mechanism for SMTP
        return cls._send_with_retry(
            subject=subject,
            message=plain_message or '',
            recipient_email=recipient_email,
            html_message=html_message
        )

    @classmethod
    def _send_via_mailtrap_api(cls, subject, plain_message, html_message, recipient_email):
        """Send email via Mailtrap Send API if configured via env.

        Required env:
        - MAILTRAP_API_TOKEN: Bearer token
        Optional env:
        - MAILTRAP_API_BASE: default 'https://send.api.mailtrap.io/api/send'
        - MAILTRAP_SENDER_EMAIL: overrides DEFAULT_FROM_EMAIL
        - MAILTRAP_SENDER_NAME: optional sender name
        """
        try:
            api_token = os.getenv('MAILTRAP_API_TOKEN')
            if not api_token:
                return False
            api_base = os.getenv('MAILTRAP_API_BASE', 'https://send.api.mailtrap.io/api/send')
            sender_email = os.getenv('MAILTRAP_SENDER_EMAIL', getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'))
            sender_name = os.getenv('MAILTRAP_SENDER_NAME', 'Robot Warehouse')

            payload = {
                'from': {
                    'email': sender_email,
                    'name': sender_name
                },
                'to': [{
                    'email': recipient_email
                }],
                'subject': subject,
                'text': plain_message or '',
                'html': html_message or ''
            }

            headers = {
                'Authorization': f'Bearer {api_token}',
                'Content-Type': 'application/json'
            }

            response = requests.post(api_base, json=payload, headers=headers, timeout=15)
            if 200 <= response.status_code < 300:
                return True
            logger.error(f"Mailtrap API error {response.status_code}: {response.text}")
            return False
        except Exception as e:
            logger.error(f"Mailtrap API send failed: {str(e)}")
            return False


class EmailVerificationService(EmailService):
    """Service for handling email verification"""
    
    @classmethod
    def generate_verification_token(cls, user):
        """Generate email verification token for user"""
        token = cls.generate_secure_token()
        token_hash = cls.hash_token(token)
        
        cache_key = f"email_verification_{user.id}"
        token_data = {
            'token_hash': token_hash,
            'created_at': timezone.now().isoformat(),
            'user_id': user.id,
            'email': user.email
        }
        
        cls.store_token(cache_key, token_data, cls.EMAIL_VERIFICATION_EXPIRY_HOURS)
        return token
    
    @classmethod
    def verify_email_token(cls, token, user_id):
        """Verify email verification token"""
        try:
            token_hash = cls.hash_token(token)
            cache_key = f"email_verification_{user_id}"
            
            token_data = cls.get_token_data(cache_key)
            if not token_data:
                return False, "Invalid or expired verification token"
            
            # Verify token hash matches
            if token_data['token_hash'] != token_hash:
                return False, "Invalid verification token"
            
            # Check if token has expired (for cache-based tokens)
            if 'created_at' in token_data:
                created_at = datetime.fromisoformat(token_data['created_at'])
                if timezone.now() - created_at > timedelta(hours=cls.EMAIL_VERIFICATION_EXPIRY_HOURS):
                    cls.invalidate_token(cache_key)
                    return False, "Verification token has expired"
            
            return True, "Token verified successfully"
            
        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            return False, f"Verification failed: {str(e)}"
    
    @classmethod
    def send_verification_email(cls, user):
        """Send email verification email to user"""
        token = cls.generate_verification_token(user)
        
        # Generate verification URL
        verification_url = f"{settings.FRONTEND_URL}/auth/verify-email?token={token}&user_id={user.id}"
        
        # Email context
        context = {
            'user': user,
            'verification_url': verification_url,
            'expiry_hours': cls.EMAIL_VERIFICATION_EXPIRY_HOURS,
            'site_name': 'Cardiff University Robot Warehouse',
        }
        
        subject = 'Email Verification - Cardiff University Robot Warehouse'
        success = cls.send_email(subject, 'email_verification', context, user.email)
        
        if success:
            logger.info(f"Email verification sent to {user.email}")
        
        return success
    
    @classmethod
    def verify_user_email(cls, token, user_id):
        """Verify user email and mark as verified"""
        try:
            # Verify token
            success, message = cls.verify_email_token(token, user_id)
            if not success:
                return False, message
            
            # Get user and mark email as verified
            try:
                user = User.objects.get(id=user_id)
                user.email_verified = True
                user.save()
                
                # Invalidate the token
                cls.invalidate_token(f"email_verification_{user_id}")
                
                # Track email verification activity
                from .models import UserActivity
                UserActivity.objects.create(
                    user=user,
                    activity_type='email_verification',
                    description='Email address verified',
                    details={'email': user.email}
                )
                
                logger.info(f"Email verified successfully for user {user.username}")
                return True, "Email verified successfully"
                
            except User.DoesNotExist:
                return False, "User not found"
            
        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            return False, f"Email verification failed: {str(e)}"


class PasswordResetService(EmailService):
    """Service for handling password reset emails"""
    
    @classmethod
    def generate_reset_token(cls, user):
        """Generate password reset token for user"""
        token = cls.generate_secure_token()
        token_hash = cls.hash_token(token)
        
        cache_key = f"password_reset_{user.id}"
        token_data = {
            'token_hash': token_hash,
            'created_at': timezone.now().isoformat(),
            'user_id': user.id,
            'email': user.email
        }
        
        cls.store_token(cache_key, token_data, cls.PASSWORD_RESET_EXPIRY_HOURS)
        return token
    
    @classmethod
    def verify_reset_token(cls, token, user_id):
        """Verify password reset token"""
        try:
            token_hash = cls.hash_token(token)
            cache_key = f"password_reset_{user_id}"
            
            token_data = cls.get_token_data(cache_key)
            if not token_data:
                return False, "Invalid or expired reset token"
            
            # Verify token hash matches
            if token_data['token_hash'] != token_hash:
                return False, "Invalid reset token"
            
            # Check if token has expired (for cache-based tokens)
            if 'created_at' in token_data:
                created_at = datetime.fromisoformat(token_data['created_at'])
                if timezone.now() - created_at > timedelta(hours=cls.PASSWORD_RESET_EXPIRY_HOURS):
                    cls.invalidate_token(cache_key)
                    return False, "Reset token has expired"
            
            return True, "Token verified successfully"
            
        except Exception as e:
            logger.error(f"Password reset token verification error: {str(e)}")
            return False, f"Token verification failed: {str(e)}"
    
    @classmethod
    def send_password_reset_email(cls, user):
        """Send password reset email to user"""
        token = cls.generate_reset_token(user)
        
        # Generate reset URL
        reset_url = f"{settings.FRONTEND_URL}/auth/reset-password?token={token}&user_id={user.id}"
        
        # Email context
        context = {
            'user': user,
            'reset_url': reset_url,
            'expiry_hours': cls.PASSWORD_RESET_EXPIRY_HOURS,
            'site_name': 'Cardiff University Robot Warehouse',
        }
        
        subject = 'Password Reset Request - Cardiff University Robot Warehouse'
        success = cls.send_email(subject, 'password_reset', context, user.email)
        
        if success:
            logger.info(f"Password reset email sent to {user.email}")
        
        return success
    
    @classmethod
    def reset_user_password(cls, token, user_id, new_password):
        """Reset user password using token"""
        try:
            # Verify token
            success, message = cls.verify_reset_token(token, user_id)
            if not success:
                return False, message
            
            # Get user and reset password
            try:
                user = User.objects.get(id=user_id)
                user.set_password(new_password)
                user.save()
                
                # Invalidate the token
                cls.invalidate_token(f"password_reset_{user_id}")
                
                # Track password reset activity
                from .models import UserActivity
                UserActivity.objects.create(
                    user=user,
                    activity_type='password_change',
                    description='Password reset via email',
                    details={'method': 'email_reset'}
                )
                
                logger.info(f"Password reset successful for user {user.username}")
                return True, "Password reset successful"
                
            except User.DoesNotExist:
                return False, "User not found"
            
        except Exception as e:
            logger.error(f"Password reset error: {str(e)}")
            return False, f"Password reset failed: {str(e)}"


# Convenience functions for backward compatibility and ease of use
def send_verification_email(user):
    """Send email verification email to user"""
    return EmailVerificationService.send_verification_email(user)


def verify_user_email(token, user_id):
    """Verify user email using token"""
    return EmailVerificationService.verify_user_email(token, user_id)


def send_password_reset_email(user):
    """Send password reset email to user"""
    return PasswordResetService.send_password_reset_email(user)


def reset_user_password(token, user_id, new_password):
    """Reset user password using token"""
    return PasswordResetService.reset_user_password(token, user_id, new_password)


def test_email_configuration():
    """Test email configuration by sending a test email"""
    try:
        from django.core.mail import send_mail
        from django.conf import settings
        
        # Try to send a simple test email
        send_mail(
            subject='Email Configuration Test - Cardiff University Robot Warehouse',
            message='This is a test email to verify email configuration is working correctly.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER] if settings.EMAIL_HOST_USER else ['test@example.com'],
            fail_silently=False
        )
        
        logger.info("Email configuration test successful")
        return True, "Email configuration is working correctly"
        
    except Exception as e:
        logger.error(f"Email configuration test failed: {str(e)}")
        return False, f"Email configuration error: {str(e)}"