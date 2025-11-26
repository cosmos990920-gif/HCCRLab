"""
Comprehensive input validation classes for business rules and security
"""

import re
from datetime import datetime, timedelta
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, EmailValidator
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Device, Reservation, Feedback

User = get_user_model()


class BaseValidator:
    """Base validator class with common validation methods"""
    
    @staticmethod
    def validate_not_empty(value, field_name="Field"):
        """Validate that a field is not empty"""
        if not value or (isinstance(value, str) and not value.strip()):
            raise ValidationError(f"{field_name} cannot be empty")
        return value
    
    @staticmethod
    def validate_length(value, min_length=None, max_length=None, field_name="Field"):
        """Validate string length"""
        if value is None:
            return value
        
        length = len(str(value))
        if min_length and length < min_length:
            raise ValidationError(f"{field_name} must be at least {min_length} characters long")
        if max_length and length > max_length:
            raise ValidationError(f"{field_name} cannot exceed {max_length} characters")
        return value
    
    @staticmethod
    def validate_alphanumeric(value, field_name="Field", allow_spaces=False):
        """Validate that value contains only alphanumeric characters"""
        if not value:
            return value
        
        pattern = r'^[a-zA-Z0-9\s]+$' if allow_spaces else r'^[a-zA-Z0-9]+$'
        if not re.match(pattern, str(value)):
            spaces_text = " and spaces" if allow_spaces else ""
            raise ValidationError(f"{field_name} can only contain letters, numbers{spaces_text}")
        return value
    
    @staticmethod
    def validate_no_profanity(value, field_name="Field"):
        """Basic profanity filter"""
        if not value:
            return value
        
        # Basic profanity list - in production, use a more comprehensive solution
        profanity_words = [
            'spam', 'scam', 'hack', 'exploit', 'malware', 'virus',
            'phishing', 'fraud', 'illegal', 'drugs', 'weapon'
        ]
        
        value_lower = str(value).lower()
        for word in profanity_words:
            if word in value_lower:
                raise ValidationError(f"{field_name} contains inappropriate content")
        return value


class UserValidator(BaseValidator):
    """Validator for user-related data"""
    
    @staticmethod
    def validate_student_id(student_id):
        """Validate Cardiff University student ID format"""
        if not student_id:
            return student_id
        
        # Cardiff University student ID pattern: C followed by 8 digits
        pattern = r'^C\d{8}$'
        if not re.match(pattern, student_id):
            raise ValidationError(
                "Student ID must be in format C12345678 (C followed by 8 digits)"
            )
        return student_id
    
    @staticmethod
    def validate_phone_number(phone_number):
        """Validate phone number format"""
        if not phone_number:
            return phone_number
        
        # Remove spaces and common separators
        cleaned = re.sub(r'[\s\-\(\)]', '', phone_number)
        
        # UK phone number patterns
        uk_patterns = [
            r'^\+44[1-9]\d{8,9}$',  # +44 format
            r'^0[1-9]\d{8,9}$',     # 0 format
            r'^[1-9]\d{8,9}$'       # Without country code
        ]
        
        if not any(re.match(pattern, cleaned) for pattern in uk_patterns):
            raise ValidationError(
                "Please enter a valid UK phone number (e.g., +44 20 1234 5678 or 020 1234 5678)"
            )
        return phone_number
    
    @staticmethod
    def validate_department(department):
        """Validate academic department"""
        if not department:
            return department
        
        # List of valid Cardiff University departments
        valid_departments = [
            'Computer Science', 'Engineering', 'Mathematics', 'Physics',
            'Chemistry', 'Biology', 'Medicine', 'Business', 'Law',
            'Psychology', 'Architecture', 'Journalism', 'Music',
            'Art and Design', 'Languages', 'History', 'Geography',
            'Economics', 'Politics', 'Education', 'Social Sciences'
        ]
        
        if department not in valid_departments:
            raise ValidationError(
                f"Please select a valid department. Available options: {', '.join(valid_departments)}"
            )
        return department
    
    @staticmethod
    def validate_year_of_study(year):
        """Validate year of study"""
        if year is None:
            return year
        
        if not isinstance(year, int) or year < 1 or year > 10:
            raise ValidationError("Year of study must be between 1 and 10")
        return year
    
    @staticmethod
    def validate_bio(bio):
        """Validate user bio"""
        if not bio:
            return bio
        
        UserValidator.validate_length(bio, max_length=500, field_name="Bio")
        UserValidator.validate_no_profanity(bio, "Bio")
        
        # Check for suspicious patterns
        suspicious_patterns = [
            r'https?://',  # URLs
            r'www\.',      # Web addresses
            r'@\w+',       # Email-like patterns
            r'\b\d{10,}\b' # Long numbers (phone numbers, etc.)
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, bio, re.IGNORECASE):
                raise ValidationError("Bio cannot contain URLs, email addresses, or phone numbers")
        
        return bio


class DeviceValidator(BaseValidator):
    """Validator for device-related data"""
    
    @staticmethod
    def validate_device_name(name):
        """Validate device name"""
        DeviceValidator.validate_not_empty(name, "Device name")
        DeviceValidator.validate_length(name, min_length=3, max_length=255, field_name="Device name")
        DeviceValidator.validate_no_profanity(name, "Device name")
        
        # Check for valid characters (allow letters, numbers, spaces, hyphens, underscores)
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', name):
            raise ValidationError("Device name can only contain letters, numbers, spaces, hyphens, and underscores")
        
        return name.strip()
    
    @staticmethod
    def validate_serial_number(serial_number):
        """Validate device serial number"""
        if not serial_number:
            return serial_number
        
        DeviceValidator.validate_length(serial_number, min_length=3, max_length=100, field_name="Serial number")
        
        # Serial numbers should be alphanumeric with possible hyphens
        if not re.match(r'^[a-zA-Z0-9\-]+$', serial_number):
            raise ValidationError("Serial number can only contain letters, numbers, and hyphens")
        
        return serial_number.upper().strip()
    
    @staticmethod
    def validate_specifications(specifications):
        """Validate device specifications JSON"""
        if not specifications:
            return specifications
        
        if not isinstance(specifications, dict):
            raise ValidationError("Specifications must be a valid JSON object")
        
        # Validate specification keys and values
        for key, value in specifications.items():
            if not isinstance(key, str) or len(key) > 50:
                raise ValidationError("Specification keys must be strings with maximum 50 characters")
            
            if isinstance(value, str) and len(value) > 200:
                raise ValidationError("Specification values cannot exceed 200 characters")
            
            # Check for suspicious content
            DeviceValidator.validate_no_profanity(str(value), f"Specification '{key}'")
        
        return specifications
    
    @staticmethod
    def validate_max_reservation_hours(hours):
        """Validate maximum reservation hours"""
        if hours is None:
            return hours
        
        if not isinstance(hours, int) or hours < 1 or hours > 168:  # 1 week max
            raise ValidationError("Maximum reservation hours must be between 1 and 168 (1 week)")
        
        return hours
    
    @staticmethod
    def validate_advance_booking_days(days):
        """Validate advance booking days"""
        if days is None:
            return days
        
        if not isinstance(days, int) or days < 1 or days > 365:  # 1 year max
            raise ValidationError("Advance booking days must be between 1 and 365")
        
        return days


class ReservationValidator(BaseValidator):
    """Validator for reservation-related data"""
    
    @staticmethod
    def validate_reservation_times(start_time, end_time, device=None, exclude_reservation=None):
        """Comprehensive validation for reservation times"""
        # Basic time validation
        if not start_time or not end_time:
            raise ValidationError("Start time and end time are required")
        
        if start_time >= end_time:
            raise ValidationError("End time must be after start time")
        
        # Check if reserving past time
        now = timezone.now()
        if start_time <= now:
            raise ValidationError("Cannot reserve past time")
        
        # Minimum reservation duration (30 minutes)
        min_duration = timedelta(minutes=30)
        if end_time - start_time < min_duration:
            raise ValidationError("Minimum reservation duration is 30 minutes")
        
        # Maximum reservation duration check (if device is provided)
        if device:
            max_duration = timedelta(hours=device.max_reservation_hours)
            if end_time - start_time > max_duration:
                max_hours = int(device.max_reservation_hours)
                if max_hours % 24 == 0 and max_hours >= 24:
                    days = max_hours // 24
                    plural = 'days' if days > 1 else 'day'
                    message = f"Reservation duration cannot exceed {days} {plural}"
                else:
                    message = f"Reservation duration cannot exceed {max_hours} hours"
                raise ValidationError(message)
        
        # Business hours validation (9 AM to 6 PM, Monday to Friday)
        # Remove fixed business hour validation (9-18, weekdays) per requirement
        
        # Advance booking validation
        if device:
            advance_limit = timedelta(days=device.advance_booking_days)
            if start_time > now + advance_limit:
                raise ValidationError(
                    f"Cannot book more than {device.advance_booking_days} days in advance"
                )
        
        # Check for conflicts if device is provided
        if device:
            ReservationValidator.validate_no_conflicts(device, start_time, end_time, exclude_reservation)
        
        return start_time, end_time
    
    @staticmethod
    def validate_business_hours(start_time, end_time):
        """No-op: business hour constraints removed by requirements"""
        return
    
    @staticmethod
    def validate_no_conflicts(device, start_time, end_time, exclude_reservation=None):
        """Validate that there are no time conflicts"""
        conflicting_reservations = Reservation.objects.filter(
            device=device,
            status__in=['pending', 'approved'],
            start_time__lt=end_time,
            end_time__gt=start_time
        )
        
        if exclude_reservation:
            conflicting_reservations = conflicting_reservations.exclude(id=exclude_reservation.id)
        
        if conflicting_reservations.exists():
            conflict = conflicting_reservations.first()
            raise ValidationError(
                f"Time slot conflicts with existing reservation by {conflict.user.get_display_name()} "
                f"from {conflict.start_time.strftime('%Y-%m-%d %H:%M')} to {conflict.end_time.strftime('%Y-%m-%d %H:%M')}"
            )
    
    @staticmethod
    def validate_purpose(purpose):
        """Validate reservation purpose"""
        ReservationValidator.validate_not_empty(purpose, "Purpose")
        ReservationValidator.validate_length(purpose, min_length=10, max_length=1000, field_name="Purpose")
        ReservationValidator.validate_no_profanity(purpose, "Purpose")
        
        # Check for meaningful content
        if len(purpose.split()) < 3:
            raise ValidationError("Purpose must contain at least 3 words")
        
        return purpose.strip()
    
    @staticmethod
    def validate_user_reservation_limits(user, exclude_reservation=None):
        """Validate user reservation limits"""
        # Check pending reservations limit
        pending_reservations = Reservation.objects.filter(
            user=user,
            status='pending'
        )
        
        if exclude_reservation:
            pending_reservations = pending_reservations.exclude(id=exclude_reservation.id)
        
        if pending_reservations.count() >= 5:
            raise ValidationError("You cannot have more than 5 pending reservations")
        
        # Check daily reservation limit
        today = timezone.now().date()
        today_reservations = Reservation.objects.filter(
            user=user,
            start_time__date=today,
            status__in=['pending', 'approved']
        )
        
        if exclude_reservation:
            today_reservations = today_reservations.exclude(id=exclude_reservation.id)
        
        if today_reservations.count() >= 3:
            raise ValidationError("You cannot have more than 3 reservations per day")
        
        # Check weekly hours limit (40 hours per week for students)
        if user.student_id and not user.is_staff:
            week_start = timezone.now().date() - timedelta(days=timezone.now().weekday())
            week_reservations = Reservation.objects.filter(
                user=user,
                start_time__date__gte=week_start,
                status__in=['pending', 'approved']
            )
            
            if exclude_reservation:
                week_reservations = week_reservations.exclude(id=exclude_reservation.id)
            
            total_hours = sum([
                (res.end_time - res.start_time).total_seconds() / 3600
                for res in week_reservations
            ])
            
            if total_hours >= 40:
                raise ValidationError("Students cannot reserve more than 40 hours per week")


class FeedbackValidator(BaseValidator):
    """Validator for feedback-related data"""
    
    @staticmethod
    def validate_subject(subject):
        """Validate feedback subject"""
        FeedbackValidator.validate_not_empty(subject, "Subject")
        FeedbackValidator.validate_length(subject, min_length=5, max_length=200, field_name="Subject")
        FeedbackValidator.validate_no_profanity(subject, "Subject")
        
        return subject.strip()
    
    @staticmethod
    def validate_message(message):
        """Validate feedback message"""
        FeedbackValidator.validate_not_empty(message, "Message")
        FeedbackValidator.validate_length(message, min_length=20, max_length=2000, field_name="Message")
        FeedbackValidator.validate_no_profanity(message, "Message")
        
        # Check for meaningful content
        if len(message.split()) < 5:
            raise ValidationError("Message must contain at least 5 words")
        
        return message.strip()
    
    @staticmethod
    def validate_feedback_type(feedback_type):
        """Validate feedback type"""
        valid_types = [
            'equipment_issue', 'booking_problem', 'general_feedback',
            'technical_support', 'feature_request', 'complaint', 'compliment'
        ]
        
        if feedback_type not in valid_types:
            raise ValidationError(f"Invalid feedback type. Must be one of: {', '.join(valid_types)}")
        
        return feedback_type
    
    @staticmethod
    def validate_user_feedback_limits(user):
        """Validate user feedback submission limits"""
        # Check daily feedback limit
        today = timezone.now().date()
        today_feedback = Feedback.objects.filter(
            user=user,
            created_at__date=today
        ).count()
        
        if today_feedback >= 10:
            raise ValidationError("You cannot submit more than 10 feedback items per day")
        
        # Check for spam (multiple feedback in short time)
        recent_feedback = Feedback.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(minutes=5)
        ).count()
        
        if recent_feedback >= 3:
            raise ValidationError("Please wait before submitting more feedback")


class SecurityValidator(BaseValidator):
    """Security-focused validators"""
    
    @staticmethod
    def validate_no_sql_injection(value, field_name="Field"):
        """Basic SQL injection pattern detection"""
        if not value:
            return value
        
        # Common SQL injection patterns
        sql_patterns = [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
            r'(--|#|/\*|\*/)',
            r'(\bOR\b.*=.*\bOR\b)',
            r'(\bAND\b.*=.*\bAND\b)',
            r'(\'.*\'.*=.*\'.*\')',
            r'(\b1=1\b|\b1=0\b)',
            r'(\'\s*OR\s*\')',  # Matches ' OR '
            r'(\d+\'\s*OR\s*\'\d+=\'\d+)',  # Matches patterns like 1' OR '1'='1'
            r'(\'\s*=\s*\')',  # Matches '='
            r'(;\s*DROP\s+TABLE)',  # Matches ; DROP TABLE
            r'(UNION\s+SELECT)',  # Matches UNION SELECT
        ]
        
        value_upper = str(value).upper()
        for pattern in sql_patterns:
            if re.search(pattern, value_upper, re.IGNORECASE):
                raise ValidationError(f"{field_name} contains potentially malicious content")
        
        return value
    
    @staticmethod
    def validate_no_xss(value, field_name="Field"):
        """Basic XSS pattern detection"""
        if not value:
            return value
        
        # Common XSS patterns
        xss_patterns = [
            r'<script[^>]*>.*?</script>',
            r'javascript:',
            r'on\w+\s*=',
            r'<iframe[^>]*>',
            r'<object[^>]*>',
            r'<embed[^>]*>',
            r'<link[^>]*>',
            r'<meta[^>]*>'
        ]
        
        value_lower = str(value).lower()
        for pattern in xss_patterns:
            if re.search(pattern, value_lower, re.IGNORECASE):
                raise ValidationError(f"{field_name} contains potentially malicious content")
        
        return value
    
    @staticmethod
    def validate_file_upload(file_obj, allowed_extensions=None, max_size_mb=5):
        """Validate file uploads"""
        if not file_obj:
            return file_obj
        
        # Check file size
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_obj.size > max_size_bytes:
            raise ValidationError(f"File size cannot exceed {max_size_mb}MB")
        
        # Check file extension
        if allowed_extensions:
            file_extension = file_obj.name.split('.')[-1].lower()
            if file_extension not in allowed_extensions:
                raise ValidationError(
                    f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
                )
        
        # Check for executable files
        dangerous_extensions = [
            'exe', 'bat', 'cmd', 'com', 'pif', 'scr', 'vbs', 'js',
            'jar', 'php', 'py', 'pl', 'sh', 'asp', 'aspx'
        ]
        
        file_extension = file_obj.name.split('.')[-1].lower()
        if file_extension in dangerous_extensions:
            raise ValidationError("Executable files are not allowed")
        
        return file_obj
    
    @staticmethod
    def validate_ip_address(ip_address):
        """Validate IP address format"""
        if not ip_address:
            return ip_address
        
        # IPv4 pattern
        ipv4_pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        
        # IPv6 pattern (simplified)
        ipv6_pattern = r'^(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'
        
        if not (re.match(ipv4_pattern, ip_address) or re.match(ipv6_pattern, ip_address)):
            raise ValidationError("Invalid IP address format")
        
        return ip_address


# Validation decorator for views
def validate_request_data(validator_class, validation_method):
    """Decorator to validate request data in views"""
    def decorator(view_func):
        def wrapper(self, request, *args, **kwargs):
            try:
                # Get validation method from validator class
                validator = getattr(validator_class, validation_method)
                
                # Validate request data
                if hasattr(request, 'data'):
                    for key, value in request.data.items():
                        validator(value)
                
                return view_func(self, request, *args, **kwargs)
            
            except ValidationError as e:
                from rest_framework.response import Response
                from rest_framework import status
                
                return Response(
                    {
                        'error': True,
                        'message': 'Validation failed',
                        'details': {'validation_error': str(e)},
                        'status_code': 400
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return wrapper
    return decorator