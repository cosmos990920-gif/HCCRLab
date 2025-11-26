"""
Password reset functionality with token generation and email sending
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
from django.core.cache.backends.dummy import DummyCache
import logging

User = get_user_model()
logger = logging.getLogger(__name__)

# Fallback storage for when cache is not available
_token_storage = {}


class PasswordResetManager:
    """Manager for password reset operations"""
    
    TOKEN_EXPIRY_HOURS = 24
    TOKEN_LENGTH = 32
    
    @classmethod
    def generate_reset_token(cls, user):
        """Generate a secure password reset token"""
        # Generate a random token
        token = secrets.token_urlsafe(cls.TOKEN_LENGTH)
        
        # Create a hash of the token for storage
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Store token hash in cache with expiry
        cache_key = f"password_reset_{user.id}"
        token_data = {
            'token_hash': token_hash,
            'created_at': timezone.now().isoformat(),
            'user_id': user.id
        }
        
        try:
            cache.set(cache_key, token_data, timeout=cls.TOKEN_EXPIRY_HOURS * 3600)
        except Exception as e:
            logger.warning(f"Cache unavailable, using fallback storage: {str(e)}")
            # Use fallback storage when cache is not available
            _token_storage[cache_key] = {
                **token_data,
                'expires_at': timezone.now() + timedelta(hours=cls.TOKEN_EXPIRY_HOURS)
            }
        
        return token
    
    @classmethod
    def verify_reset_token(cls, token, user_id=None):
        """Verify a password reset token"""
        try:
            # Hash the provided token
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            
            if user_id:
                cache_key = f"password_reset_{user_id}"
            else:
                # If no user_id provided, we need to search through cache
                # This is less efficient but necessary for some use cases
                return None
            
            # Try to get token data from cache first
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
            
            if not token_data:
                return None
            
            # Verify token hash matches
            if token_data['token_hash'] != token_hash:
                return None
            
            # Check if token has expired (for cache-based tokens)
            if 'created_at' in token_data:
                created_at = datetime.fromisoformat(token_data['created_at'])
                if timezone.now() - created_at > timedelta(hours=cls.TOKEN_EXPIRY_HOURS):
                    # Token expired, remove from cache
                    try:
                        cache.delete(cache_key)
                    except Exception:
                        pass
                    # Also remove from fallback storage
                    _token_storage.pop(cache_key, None)
                    return None
            
            return token_data
            
        except Exception as e:
            logger.error(f"Token verification error: {str(e)}")
            return None
    
    @classmethod
    def invalidate_reset_token(cls, user_id):
        """Invalidate a password reset token"""
        cache_key = f"password_reset_{user_id}"
        try:
            cache.delete(cache_key)
        except Exception as e:
            logger.warning(f"Cache unavailable for token invalidation: {str(e)}")
        
        # Also remove from fallback storage
        _token_storage.pop(cache_key, None)
    
    @classmethod
    def send_reset_email(cls, user, token):
        """Send password reset email to user"""
        try:
            # Generate reset URL
            reset_url = f"{settings.FRONTEND_URL}/auth/reset-password?token={token}&user_id={user.id}"
            
            # Email context
            context = {
                'user': user,
                'reset_url': reset_url,
                'expiry_hours': cls.TOKEN_EXPIRY_HOURS,
                'site_name': 'Cardiff University Robot Warehouse',
            }
            
            # Render email templates
            subject = 'Password Reset Request - Cardiff University Robot Warehouse'
            html_message = render_to_string('emails/password_reset.html', context)
            plain_message = render_to_string('emails/password_reset.txt', context)
            
            # Send email
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False
            )
            
            logger.info(f"Password reset email sent to {user.email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send password reset email to {user.email}: {str(e)}")
            return False
    
    @classmethod
    def reset_password(cls, token, user_id, new_password):
        """Reset user password using token"""
        try:
            # Verify token
            token_data = cls.verify_reset_token(token, user_id)
            if not token_data:
                return False, "Invalid or expired token"
            
            # Get user
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return False, "User not found"
            
            # Set new password
            user.set_password(new_password)
            user.save()
            
            # Invalidate the token
            cls.invalidate_reset_token(user_id)
            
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
            
        except Exception as e:
            logger.error(f"Password reset error: {str(e)}")
            return False, f"Password reset failed: {str(e)}"


def send_password_reset_email(user):
    """Convenience function to send password reset email"""
    token = PasswordResetManager.generate_reset_token(user)
    return PasswordResetManager.send_reset_email(user, token)


def verify_and_reset_password(token, user_id, new_password):
    """Convenience function to verify token and reset password"""
    return PasswordResetManager.reset_password(token, user_id, new_password)