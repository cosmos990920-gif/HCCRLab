from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from django.db.models import Count, Q
from .models import (
    Device, DeviceCategory, Location, Reservation, Feedback, Notification, UserActivity,
    Venue, EnhancedReservation, ComputerRental, BusinessTimeRule, TimeRuleException, Accessory
)

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """User serializer - for displaying user basic information"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_staff']
        read_only_fields = ['id', 'is_staff']


class UserProfileSerializer(serializers.ModelSerializer):
    """Enhanced user profile serializer with all user fields"""
    display_name = serializers.CharField(source='get_display_name', read_only=True)
    is_student = serializers.BooleanField(read_only=True)
    is_staff_member = serializers.BooleanField(read_only=True)
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    has_valid_access = serializers.BooleanField(read_only=True)
    access_status = serializers.CharField(source='get_access_status', read_only=True)
    requires_supervisor = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'student_id', 'phone_number', 'department', 'year_of_study',
            'profile_image', 'bio', 'email_notifications', 'sms_notifications',
            'user_type', 'supervisor_email', 'access_granted_until', 'access_reason', 'request_id',
            'is_staff', 'is_student', 'is_staff_member', 'display_name', 'full_name',
            'has_valid_access', 'access_status', 'requires_supervisor',
            'last_login', 'date_joined', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'username', 'is_staff', 'is_student', 'is_staff_member', 'display_name', 'full_name',
            'has_valid_access', 'access_status', 'requires_supervisor',
            'last_login', 'date_joined', 'created_at', 'updated_at'
        ]
    
    def validate_student_id(self, value):
        """Validate student ID format and uniqueness"""
        if value:
            # Check if student ID is already taken by another user
            if self.instance:
                existing = User.objects.filter(student_id=value).exclude(id=self.instance.id)
            else:
                existing = User.objects.filter(student_id=value)
            
            if existing.exists():
                raise serializers.ValidationError('This student ID is already registered.')
        
        return value
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        if value:
            # Check if email is already taken by another user
            if self.instance:
                existing = User.objects.filter(email=value).exclude(id=self.instance.id)
            else:
                existing = User.objects.filter(email=value)
            
            if existing.exists():
                raise serializers.ValidationError('This email address is already registered.')
        
        return value
    
    def validate_year_of_study(self, value):
        """Validate year of study"""
        if value is not None and (value < 1 or value > 10):
            raise serializers.ValidationError('Year of study must be between 1 and 10.')
        return value
    
    def validate_supervisor_email(self, value):
        """Validate supervisor email based on user type"""
        if value:
            # Basic email format validation is handled by EmailField
            # Additional validation can be added here if needed
            pass
        return value
    
    def validate_request_id(self, value):
        """Validate request ID uniqueness"""
        if value:
            # Check if request ID is already taken by another user
            if self.instance:
                existing = User.objects.filter(request_id=value).exclude(id=self.instance.id)
            else:
                existing = User.objects.filter(request_id=value)
            
            if existing.exists():
                raise serializers.ValidationError('This request ID is already in use.')
        
        return value
    
    def validate(self, data):
        """Cross-field validation for user profile"""
        user_type = data.get('user_type', getattr(self.instance, 'user_type', 'student'))
        supervisor_email = data.get('supervisor_email', getattr(self.instance, 'supervisor_email', ''))
        
        # Require supervisor email for students, researchers, and visitors
        if user_type in ['student', 'researcher', 'visitor'] and not supervisor_email:
            raise serializers.ValidationError({
                'supervisor_email': f'{user_type.title()}s must provide a supervisor email address.'
            })
        
        # Validate access expiry for non-permanent users
        access_granted_until = data.get('access_granted_until')
        if user_type in ['visitor'] and not access_granted_until:
            raise serializers.ValidationError({
                'access_granted_until': 'Visitors must have an access expiry date.'
            })
        
        return data


class UserActivitySerializer(serializers.ModelSerializer):
    """User activity serializer for audit logs"""
    activity_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    activity_summary = serializers.CharField(source='get_activity_summary', read_only=True)
    user_name = serializers.CharField(source='user.get_display_name', read_only=True)
    time_ago = serializers.SerializerMethodField()
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'user', 'user_name', 'activity_type', 'activity_display',
            'activity_summary', 'description', 'ip_address', 'user_agent',
            'details', 'created_at', 'time_ago'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_time_ago(self, obj):
        """Get human-readable time ago"""
        from datetime import datetime
        now = timezone.now()
        diff = now - obj.created_at
        
        if diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hours ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minutes ago"
        else:
            return "Just now"


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change"""
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    def validate_new_password(self, value):
        """Validate new password using Django's password validators"""
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value
    
    def validate(self, data):
        """Validate password change data"""
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'New passwords do not match.'
            })
        
        # Check if new password is different from current
        if data['current_password'] == data['new_password']:
            raise serializers.ValidationError({
                'new_password': 'New password must be different from current password.'
            })
        
        return data


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request"""
    email = serializers.EmailField()
    
    def validate_email(self, value):
        """Validate that email exists in the system"""
        try:
            User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError('No user found with this email address.')
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation"""
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    def validate_new_password(self, value):
        """Validate new password using Django's password validators"""
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value
    
    def validate(self, data):
        """Validate password reset data"""
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Passwords do not match.'
            })
        return data


class LoginSerializer(serializers.Serializer):
    """Serializer for standard email/password login"""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, data):
        """Validate login credentials"""
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            raise serializers.ValidationError("Email and password are required.")
        
        # Try to get user by email
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password.")
        
        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")
        
        # Authenticate user
        from django.contrib.auth import authenticate
        user = authenticate(username=user.username, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        
        data['user'] = user
        return data


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'student_id', 'phone_number', 'department', 'year_of_study',
            'user_type', 'supervisor_email', 'access_reason',
            'password', 'confirm_password'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'confirm_password': {'write_only': True}
        }
    
    def validate_password(self, value):
        """Validate password using Django's password validators"""
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value
    
    def validate(self, data):
        """Validate registration data"""
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Passwords do not match.'
            })
        
        # Validate supervisor email requirement
        user_type = data.get('user_type', 'student')
        supervisor_email = data.get('supervisor_email', '')
        
        if user_type in ['student', 'researcher', 'visitor'] and not supervisor_email:
            raise serializers.ValidationError({
                'supervisor_email': f'{user_type.title()}s must provide a supervisor email address.'
            })
        
        # Remove confirm_password from data as it's not a model field
        data.pop('confirm_password')
        return data
    
    def create(self, validated_data):
        """Create new user with hashed password"""
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class SessionInfoSerializer(serializers.Serializer):
    """Serializer for session information"""
    session_key = serializers.CharField(read_only=True)
    ip_address = serializers.IPAddressField(read_only=True)
    user_agent = serializers.CharField(read_only=True)
    last_activity = serializers.DateTimeField(read_only=True)
    is_current = serializers.BooleanField(read_only=True)
    location = serializers.CharField(read_only=True, required=False)
    device_type = serializers.CharField(read_only=True, required=False)

# Category and Location Serializers
class DeviceCategorySerializer(serializers.ModelSerializer):
    """Device category serializer"""
    device_count = serializers.SerializerMethodField()
    
    class Meta:
        model = DeviceCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'device_count', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_device_count(self, obj):
        """Get count of active devices in this category"""
        return obj.devices.filter(is_active=True).count()

class LocationSerializer(serializers.ModelSerializer):
    """Location serializer"""
    device_count = serializers.SerializerMethodField()
    full_address = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Location
        fields = [
            'id', 'name', 'building', 'room', 'floor', 'description',
            'contact_person', 'contact_email', 'contact_phone', 'image',
            'image_url', 'is_active', 'device_count', 'full_address', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_device_count(self, obj):
        """Get count of active devices at this location"""
        return obj.devices.filter(is_active=True).count()
    
    def get_full_address(self, obj):
        """Get formatted full address"""
        parts = [obj.name]
        if obj.building:
            parts.append(obj.building)
        if obj.room:
            parts.append(f"Room {obj.room}")
        if obj.floor:
            parts.append(f"Floor {obj.floor}")
        return ", ".join(parts)
    
    def get_image_url(self, obj):
        """Get location image URL"""
        request = self.context.get('request')
        if obj.image:
            try:
                if request:
                    return request.build_absolute_uri(obj.image.url)
                return obj.image.url
            except Exception:
                pass
        return None


class AccessorySerializer(serializers.ModelSerializer):
    """Accessory serializer with location info"""
    location_name = serializers.CharField(source='location.name', read_only=True)
    location_building = serializers.CharField(source='location.building', read_only=True)
    location_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Accessory
        fields = [
            'id', 'name', 'description', 'device', 'location',
            'location_name', 'location_building', 'location_image', 
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_location_image(self, obj):
        """Return the full URL of the location image if it exists"""
        if obj.location and obj.location.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.location.image.url)
            return obj.location.image.url
        return None

# Enhanced Device Serializer
class DeviceSerializer(serializers.ModelSerializer):
    """Enhanced device serializer with computed fields and relationships"""
    is_available = serializers.SerializerMethodField()
    current_reservation = serializers.SerializerMethodField()
    next_reservation = serializers.SerializerMethodField()
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_color = serializers.CharField(source='category.color', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    location_building = serializers.CharField(source='location.building', read_only=True)
    reservation_count = serializers.SerializerMethodField()
    usage_hours_today = serializers.SerializerMethodField()
    availability_status = serializers.SerializerMethodField()
    can_reserve = serializers.SerializerMethodField()
    requires_training = serializers.BooleanField(read_only=True)
    requires_venue = serializers.BooleanField(read_only=True)
    accessories = AccessorySerializer(many=True, read_only=True)

    class Meta:
        model = Device
        fields = [
            'id', 'name', 'description', 'model_number', 'serial_number', 'manufacturer',
            'category', 'category_name', 'category_color',
            'location', 'location_name', 'location_building',
            'status', 'condition', 'image',
            'is_available', 'current_reservation', 'next_reservation',
            'reservation_count', 'usage_hours_today', 'availability_status', 'can_reserve',
            'requires_training', 'requires_venue', 'max_reservation_hours', 'advance_booking_days',
            'purchase_date', 'warranty_expiry', 'last_maintenance', 'next_maintenance',
            'is_active', 'created_at', 'updated_at',
            'accessories'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_is_available(self, obj):
        """Check if device is currently available for reservation"""
        return obj.is_available()
    
    def get_current_reservation(self, obj):
        """Get current active reservation if any"""
        current = obj.get_current_reservation()
        if current:
            return {
                'id': str(current.id),
                'user': current.user.get_display_name(),
                'user_id': current.user.id,
                'start_time': current.start_time,
                'end_time': current.end_time,
                'purpose': current.purpose
            }
        return None
    
    def get_next_reservation(self, obj):
        """Get next upcoming reservation"""
        next_res = obj.get_next_reservation()
        if next_res:
            return {
                'id': str(next_res.id),
                'user': next_res.user.get_display_name(),
                'start_time': next_res.start_time,
                'end_time': next_res.end_time
            }
        return None
    
    def get_reservation_count(self, obj):
        """Get total number of reservations for this device"""
        return obj.reservations.count()
    
    def get_usage_hours_today(self, obj):
        """Get total usage hours for today"""
        from datetime import date
        today = date.today()
        reservations = obj.reservations.filter(
            status='approved',
            start_time__date=today
        )
        total_hours = 0
        for res in reservations:
            if res.actual_end_time and res.actual_start_time:
                duration = res.actual_end_time - res.actual_start_time
                total_hours += duration.total_seconds() / 3600
            elif res.end_time <= timezone.now():
                duration = res.end_time - res.start_time
                total_hours += duration.total_seconds() / 3600
        return round(total_hours, 2)
    
    def get_availability_status(self, obj):
        """Get detailed availability status"""
        return obj.get_availability_status()
    
    def get_can_reserve(self, obj):
        """Check if current user can reserve this device"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # Check if device is available
        if not obj.is_available():
            return False
        
        # Check if user has required training (if applicable)
        if obj.requires_training and not request.user.is_staff:
            # In a real system, you'd check user's training records
            # For now, assume staff can use any device
            return False
        
        return True

# Detailed Device Serializer for single device view
class DeviceDetailSerializer(DeviceSerializer):
    """Detailed device serializer with additional information"""
    recent_reservations = serializers.SerializerMethodField()
    maintenance_history = serializers.SerializerMethodField()
    usage_statistics = serializers.SerializerMethodField()
    
    class Meta(DeviceSerializer.Meta):
        fields = DeviceSerializer.Meta.fields + [
            'recent_reservations', 'maintenance_history', 'usage_statistics'
        ]
    
    def get_recent_reservations(self, obj):
        """Get recent reservations for this device"""
        recent = obj.reservations.filter(
            status__in=['approved', 'completed']
        ).order_by('-start_time')[:5]
        
        return [{
            'id': str(res.id),
            'user': res.user.get_display_name(),
            'start_time': res.start_time,
            'end_time': res.end_time,
            'status': res.status,
            'purpose': res.purpose
        } for res in recent]
    
    def get_maintenance_history(self, obj):
        """Get maintenance history"""
        history = []
        if obj.last_maintenance:
            history.append({
                'type': 'maintenance',
                'date': obj.last_maintenance,
                'description': 'Last maintenance performed'
            })
        if obj.next_maintenance:
            history.append({
                'type': 'scheduled',
                'date': obj.next_maintenance,
                'description': 'Next maintenance scheduled'
            })
        return history
    
    def get_usage_statistics(self, obj):
        """Get usage statistics for the device"""
        from datetime import date, timedelta
        
        # Get stats for last 30 days
        thirty_days_ago = date.today() - timedelta(days=30)
        recent_reservations = obj.reservations.filter(
            status__in=['approved', 'completed'],
            start_time__date__gte=thirty_days_ago
        )
        
        total_reservations = recent_reservations.count()
        total_hours = sum([
            (res.end_time - res.start_time).total_seconds() / 3600
            for res in recent_reservations
        ])
        
        return {
            'total_reservations_30_days': total_reservations,
            'total_hours_30_days': round(total_hours, 2),
            'average_reservation_duration': round(total_hours / total_reservations, 2) if total_reservations > 0 else 0,
            'utilization_rate': round((total_hours / (30 * 24)) * 100, 2)  # Percentage of time used
        }

# Enhanced Reservation Serializers
class ReservationSerializer(serializers.ModelSerializer):
    """Comprehensive reservation serializer with validation and computed fields"""
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_image = serializers.ImageField(source='device.image', read_only=True)
    device_category = serializers.CharField(source='device.category.name', read_only=True)
    device_location = serializers.CharField(source='device.location.name', read_only=True)
    user_name = serializers.CharField(source='user.get_display_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_department = serializers.CharField(source='user.department', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_display_name', read_only=True, allow_null=True, default=None)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    duration_hours = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    can_modify = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()
    time_until_start = serializers.SerializerMethodField()
    time_until_end = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    
    class Meta:
        model = Reservation
        fields = [
            'id', 'device', 'device_name', 'device_image', 'device_category', 'device_location',
            'user', 'user_name', 'user_email', 'user_department',
            'start_time', 'end_time', 'duration_hours', 'purpose', 'notes', 'priority',
            'status', 'status_display', 'priority_display',
            'approved_by', 'approved_by_name', 'approved_at', 'rejection_reason',
            'actual_start_time', 'actual_end_time', 'usage_notes',
            'can_cancel', 'can_modify', 'is_overdue',
            'time_until_start', 'time_until_end',
            'venue',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'approved_by', 'approved_at', 'duration_hours',
            'actual_start_time', 'actual_end_time', 'created_at', 'updated_at'
        ]
    
    def get_duration_hours(self, obj):
        """Calculate reservation duration in hours"""
        if obj.start_time and obj.end_time:
            duration = obj.end_time - obj.start_time
            return round(duration.total_seconds() / 3600, 2)
        return 0
    
    def get_can_cancel(self, obj):
        """Check if reservation can be cancelled by user"""
        return obj.can_be_cancelled()
    
    def get_can_modify(self, obj):
        """Check if reservation can be modified by user"""
        return obj.can_be_modified()
    
    def get_is_overdue(self, obj):
        """Check if reservation is overdue"""
        return obj.is_overdue()
    
    def get_time_until_start(self, obj):
        """Get time until reservation starts (in minutes)"""
        if obj.start_time > timezone.now():
            delta = obj.start_time - timezone.now()
            return int(delta.total_seconds() / 60)
        return 0
    
    def get_time_until_end(self, obj):
        """Get time until reservation ends (in minutes)"""
        if obj.end_time > timezone.now():
            delta = obj.end_time - timezone.now()
            return int(delta.total_seconds() / 60)
        return 0
    
    # Optional venue passed through normal reservation create; write_only so it doesn't show on GET
    venue = serializers.UUIDField(write_only=True, required=False, allow_null=True)

    def validate(self, data):
        """Comprehensive validation for reservation data"""
        # Basic time validation
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError({
                'end_time': 'End time must be after start time'
            })
        
        # Check if reserving past time
        if data['start_time'] <= timezone.now():
            raise serializers.ValidationError({
                'start_time': 'Cannot reserve past time'
            })
        
        # Get device and validate availability
        device = data['device']
        if not device.is_active:
            raise serializers.ValidationError({
                'device': f'Device {device.name} is not active'
            })
        
        if device.status != 'available':
            raise serializers.ValidationError({
                'device': f'Device {device.name} is currently {device.get_status_display().lower()}'
            })
        
        # For devices that mandate venue, require venue id in payload (handled in view afterwards)
        if getattr(device, 'requires_venue', False) and not data.get('venue'):
            raise serializers.ValidationError({
                'venue': 'Please select a venue for this device.'
            })
        
        # Validate reservation duration
        duration = data['end_time'] - data['start_time']
        duration_hours = duration.total_seconds() / 3600
        
        if duration_hours > device.max_reservation_hours:
            # Use days wording if device allows multiple days
            max_hours = int(device.max_reservation_hours)
            if max_hours % 24 == 0 and max_hours >= 24:
                days = max_hours // 24
                plural = 'days' if days > 1 else 'day'
                msg = f'Reservation duration cannot exceed {days} {plural}'
            else:
                msg = f'Reservation duration cannot exceed {max_hours} hours'
            raise serializers.ValidationError({'end_time': msg})
        
        if duration_hours < 0.5:  # Minimum 30 minutes
            raise serializers.ValidationError({
                'end_time': 'Minimum reservation duration is 30 minutes'
            })
        
        # Check advance booking limit
        advance_days = (data['start_time'].date() - timezone.now().date()).days
        if advance_days > device.advance_booking_days:
            raise serializers.ValidationError({
                'start_time': f'Cannot book more than {device.advance_booking_days} days in advance'
            })
        
        # Check for time conflicts
        conflicting_reservations = Reservation.objects.filter(
            device=device,
            status__in=['pending', 'approved'],
            start_time__lt=data['end_time'],
            end_time__gt=data['start_time']
        )
        
        # Exclude current reservation if updating
        if self.instance:
            conflicting_reservations = conflicting_reservations.exclude(id=self.instance.id)
        
        if conflicting_reservations.exists():
            conflict = conflicting_reservations.first()
            raise serializers.ValidationError({
                'non_field_errors': [
                    f'Time slot conflicts with existing reservation by {conflict.user.get_display_name()} '
                    f'from {conflict.start_time.strftime("%Y-%m-%d %H:%M")} to {conflict.end_time.strftime("%Y-%m-%d %H:%M")}'
                ]
            })
        
        # Removed fixed 9:00-18:00 and weekday restriction per requirement
        
        # Check if user has too many pending reservations
        request = self.context.get('request')
        if request and request.user:
            pending_count = Reservation.objects.filter(
                user=request.user,
                status='pending'
            ).count()
            
            if not self.instance and pending_count >= 5:  # New reservation
                raise serializers.ValidationError({
                    'non_field_errors': ['You cannot have more than 5 pending reservations']
                })
        
        # Validate purpose field
        if not data.get('purpose') or len(data['purpose'].strip()) < 10:
            raise serializers.ValidationError({
                'purpose': 'Purpose must be at least 10 characters long'
            })
        
        return data

class CreateReservationSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating reservations"""
    class Meta:
        model = Reservation
        fields = ['device', 'start_time', 'end_time', 'purpose', 'notes', 'priority']
    
    def validate(self, data):
        """Use the same validation as ReservationSerializer"""
        # Create a temporary ReservationSerializer instance for validation
        temp_serializer = ReservationSerializer(context=self.context)
        return temp_serializer.validate(data)

class ReservationApprovalSerializer(serializers.ModelSerializer):
    """Serializer for reservation approval/rejection by administrators"""
    class Meta:
        model = Reservation
        fields = ['status', 'rejection_reason']
    
    def validate_status(self, value):
        """Validate status transitions"""
        if self.instance:
            current_status = self.instance.status
            
            # Define allowed status transitions
            allowed_transitions = {
                'pending': ['approved', 'rejected'],
                'approved': ['cancelled', 'completed', 'no_show'],
                'rejected': [],  # Cannot change from rejected
                'cancelled': [],  # Cannot change from cancelled
                'completed': [],  # Cannot change from completed
                'no_show': []  # Cannot change from no_show
            }
            
            if value not in allowed_transitions.get(current_status, []):
                raise serializers.ValidationError(
                    f'Cannot change status from {current_status} to {value}'
                )
        
        return value
    
    def validate(self, data):
        """Validate approval/rejection data"""
        status = data.get('status')
        rejection_reason = data.get('rejection_reason', '')
        
        if status == 'rejected' and not rejection_reason.strip():
            raise serializers.ValidationError({
                'rejection_reason': 'Rejection reason is required when rejecting a reservation'
            })
        
        return data

class BatchReservationSerializer(serializers.Serializer):
    """Serializer for batch reservation operations"""
    reservation_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=50
    )
    action = serializers.ChoiceField(choices=['approve', 'reject', 'cancel'])
    rejection_reason = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        """Validate batch operation data"""
        action = data['action']
        rejection_reason = data.get('rejection_reason', '')
        
        if action == 'reject' and not rejection_reason.strip():
            raise serializers.ValidationError({
                'rejection_reason': 'Rejection reason is required for batch rejection'
            })
        
        # Validate that all reservations exist and can be modified
        reservation_ids = data['reservation_ids']
        reservations = Reservation.objects.filter(id__in=reservation_ids)
        
        if reservations.count() != len(reservation_ids):
            raise serializers.ValidationError({
                'reservation_ids': 'Some reservations do not exist'
            })
        
        # Check if all reservations can be modified based on action
        invalid_reservations = []
        for reservation in reservations:
            if action == 'approve' and reservation.status != 'pending':
                invalid_reservations.append(str(reservation.id))
            elif action == 'reject' and reservation.status != 'pending':
                invalid_reservations.append(str(reservation.id))
            elif action == 'cancel' and not reservation.can_be_cancelled():
                invalid_reservations.append(str(reservation.id))
        
        if invalid_reservations:
            raise serializers.ValidationError({
                'reservation_ids': f'Cannot perform {action} on reservations: {", ".join(invalid_reservations)}'
            })
        
        return data

class FeedbackSerializer(serializers.ModelSerializer):
    """Enhanced feedback serializer with categorization and comprehensive fields"""
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_category = serializers.CharField(source='device.category.name', read_only=True)
    user_name = serializers.CharField(source='user.get_display_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_department = serializers.CharField(source='user.department', read_only=True)
    responded_by_name = serializers.CharField(source='responded_by.get_display_name', read_only=True)
    has_response = serializers.SerializerMethodField()
    time_since_created = serializers.SerializerMethodField()
    time_since_responded = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()
    feedback_type_display = serializers.CharField(source='get_feedback_type_display', read_only=True)
    read_by_name = serializers.CharField(source='read_by.get_display_name', read_only=True)
    attachment_url = serializers.SerializerMethodField()
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Feedback
        fields = [
            'id', 'device', 'device_name', 'device_category', 'user', 'user_name', 
            'user_email', 'user_department', 'feedback_type', 'feedback_type_display',
            'is_read', 'read_by', 'read_by_name', 'read_at', 'status_display', 'subject', 
            'message', 'response', 'responded_by', 'responded_by_name', 'responded_at',
            'attachment', 'attachment_url', 'has_response', 'time_since_created', 
            'time_since_responded', 'can_edit', 'can_delete', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'responded_by', 'responded_at', 'read_by', 'read_at', 'created_at', 'updated_at'
        ]
    
    def get_has_response(self, obj):
        """Check if feedback has been responded to"""
        return obj.has_response()
    
    def get_time_since_created(self, obj):
        """Get human-readable time since creation"""
        from datetime import datetime
        now = timezone.now()
        diff = now - obj.created_at
        
        if diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hours ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minutes ago"
        else:
            return "Just now"
    
    def get_time_since_responded(self, obj):
        """Get human-readable time since response"""
        if not obj.responded_at:
            return None
        
        from datetime import datetime
        now = timezone.now()
        diff = now - obj.responded_at
        
        if diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hours ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minutes ago"
        else:
            return "Just now"
    
    def get_can_edit(self, obj):
        """Check if current user can edit this feedback"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # Staff can edit any feedback
        if request.user.is_staff:
            return True
        
        # Users can only edit their own feedback if it hasn't been responded to
        return obj.user == request.user and not obj.has_response()
    
    def get_can_delete(self, obj):
        """Check if current user can delete this feedback"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # Only staff can delete feedback
        if request.user.is_staff:
            return True
        
        # Users can delete their own feedback only if it's unread and no response
        return (obj.user == request.user and 
                not obj.is_read and 
                not obj.has_response())
    
    def get_status_display(self, obj):
        """Get human-readable status"""
        return "Read" if obj.is_read else "Unread"
    
    def get_attachment_url(self, obj):
        """Get attachment URL if exists"""
        if obj.attachment:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.attachment.url)
            return obj.attachment.url
        return None
    
    def validate_subject(self, value):
        """Validate subject field"""
        if not value or len(value.strip()) < 5:
            raise serializers.ValidationError('Subject must be at least 5 characters long')
        if len(value) > 200:
            raise serializers.ValidationError('Subject cannot exceed 200 characters')
        return value.strip()
    
    def validate_message(self, value):
        """Validate message field"""
        if not value or len(value.strip()) < 10:
            raise serializers.ValidationError('Message must be at least 10 characters long')
        if len(value) > 2000:
            raise serializers.ValidationError('Message cannot exceed 2000 characters')
        return value.strip()
    
    def validate_attachment(self, value):
        """Validate attachment file"""
        if value:
            # Check file size (max 10MB)
            if value.size > 10 * 1024 * 1024:
                raise serializers.ValidationError('File size cannot exceed 10MB')
            
            # Check file type
            allowed_types = [
                'image/jpeg', 'image/png', 'image/gif', 'image/webp',
                'application/pdf', 'text/plain', 'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ]
            
            if hasattr(value, 'content_type') and value.content_type not in allowed_types:
                raise serializers.ValidationError(
                    'Unsupported file type. Allowed types: images, PDF, text, Word documents'
                )
        
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Validate priority based on feedback type
        feedback_type = data.get('feedback_type')
        priority = data.get('priority', 'normal')
        
        # Equipment issues and technical support should have higher priority
        if feedback_type in ['equipment_issue', 'technical_support'] and priority == 'low':
            data['priority'] = 'normal'
        
        # Complaints should have at least normal priority
        if feedback_type == 'complaint' and priority == 'low':
            data['priority'] = 'normal'
        
        return data


class CreateFeedbackSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating feedback"""
    class Meta:
        model = Feedback
        fields = [
            'device', 'feedback_type', 'subject', 
            'message', 'attachment'
        ]
    
    def validate(self, data):
        """Use the same validation as FeedbackSerializer"""
        temp_serializer = FeedbackSerializer(context=self.context)
        return temp_serializer.validate(data)


class FeedbackResponseSerializer(serializers.ModelSerializer):
    """Serializer for staff responses to feedback"""
    class Meta:
        model = Feedback
        fields = ['response']
    
    def validate_response(self, value):
        """Validate response field"""
        if not value or len(value.strip()) < 10:
            raise serializers.ValidationError('Response must be at least 10 characters long')
        if len(value) > 2000:
            raise serializers.ValidationError('Response cannot exceed 2000 characters')
        return value.strip()


class FeedbackAnalyticsSerializer(serializers.Serializer):
    """Serializer for feedback analytics data"""
    total_feedback = serializers.IntegerField(read_only=True)
    feedback_by_type = serializers.DictField(read_only=True)
    unread_feedback = serializers.IntegerField(read_only=True)
    read_feedback = serializers.IntegerField(read_only=True)
    response_time_avg = serializers.FloatField(read_only=True)
    response_rate = serializers.FloatField(read_only=True)
    user_satisfaction = serializers.FloatField(read_only=True, required=False)
    trending_issues = serializers.ListField(read_only=True)
    monthly_stats = serializers.ListField(read_only=True)
    device_feedback_stats = serializers.ListField(read_only=True)


class BatchFeedbackSerializer(serializers.Serializer):
    """Serializer for batch feedback operations"""
    feedback_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=50
    )
    action = serializers.ChoiceField(choices=['mark_read', 'mark_unread', 'respond'])
    response = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        """Validate batch operation data"""
        action = data['action']
        response = data.get('response', '')
        
        if action == 'respond' and not response.strip():
            raise serializers.ValidationError({
                'response': 'Response is required for respond action'
            })
        
        # Validate that all feedback items exist and can be modified
        feedback_ids = data['feedback_ids']
        feedback_items = Feedback.objects.filter(id__in=feedback_ids)
        
        if feedback_items.count() != len(feedback_ids):
            raise serializers.ValidationError({
                'feedback_ids': 'Some feedback items do not exist'
            })
        
        # Check if all feedback items can be modified based on action
        invalid_feedback = []
        for feedback in feedback_items:
            if action in ['resolve', 'close'] and feedback.status == 'closed':
                invalid_feedback.append(str(feedback.id))
            elif action == 'reopen' and feedback.status not in ['resolved', 'closed']:
                invalid_feedback.append(str(feedback.id))
        
        if invalid_feedback:
            raise serializers.ValidationError({
                'feedback_ids': f'Cannot perform {action} on feedback: {", ".join(invalid_feedback)}'
            })
        
        return data

class NotificationSerializer(serializers.ModelSerializer):
    """Comprehensive notification serializer with metadata and relationships"""
    user_name = serializers.CharField(source='user.get_display_name', read_only=True)
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    time_ago = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    
    # Related object details
    related_device_name = serializers.CharField(source='related_device.name', read_only=True)
    related_device_category = serializers.CharField(source='related_device.category.name', read_only=True)
    related_reservation_id = serializers.UUIDField(source='related_reservation.id', read_only=True)
    related_feedback_subject = serializers.CharField(source='related_feedback.subject', read_only=True)
    
    # Delivery status
    delivery_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_name', 'notification_type', 'notification_type_display',
            'priority', 'priority_display', 'title', 'message',
            'related_reservation', 'related_reservation_id',
            'related_device', 'related_device_name', 'related_device_category',
            'related_feedback', 'related_feedback_subject',
            'is_read', 'read_at', 'email_sent', 'email_sent_at',
            'sms_sent', 'sms_sent_at', 'delivery_status',
            'created_at', 'expires_at', 'time_ago', 'is_expired'
        ]
        read_only_fields = [
            'id', 'user', 'email_sent', 'email_sent_at', 'sms_sent', 'sms_sent_at',
            'created_at', 'read_at'
        ]
    
    def get_time_ago(self, obj):
        """Get human-readable time ago"""
        now = timezone.now()
        diff = now - obj.created_at
        
        if diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hours ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minutes ago"
        else:
            return "Just now"
    
    def get_is_expired(self, obj):
        """Check if notification has expired"""
        return obj.is_expired()
    
    def get_delivery_status(self, obj):
        """Get comprehensive delivery status"""
        status = {
            'in_app': True,  # Always delivered in-app
            'email': {
                'sent': obj.email_sent,
                'sent_at': obj.email_sent_at,
                'enabled': obj.user.email_notifications and bool(obj.user.email)
            },
            'sms': {
                'sent': obj.sms_sent,
                'sent_at': obj.sms_sent_at,
                'enabled': obj.user.sms_notifications and bool(obj.user.phone_number)
            }
        }
        return status


class NotificationPreferencesSerializer(serializers.ModelSerializer):
    """Serializer for user notification preferences"""
    class Meta:
        model = User
        fields = ['email_notifications', 'sms_notifications']
    
    def validate(self, data):
        """Validate notification preferences"""
        # If enabling email notifications, ensure user has email
        if data.get('email_notifications', False) and not self.instance.email:
            raise serializers.ValidationError({
                'email_notifications': 'Cannot enable email notifications without an email address'
            })
        
        # If enabling SMS notifications, ensure user has phone number
        if data.get('sms_notifications', False) and not self.instance.phone_number:
            raise serializers.ValidationError({
                'sms_notifications': 'Cannot enable SMS notifications without a phone number'
            })
        
        return data


class CreateNotificationSerializer(serializers.ModelSerializer):
    """Serializer for creating notifications (admin use)"""
    user_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text='List of user IDs to send notification to. If empty, sends to all users.'
    )
    
    class Meta:
        model = Notification
        fields = [
            'notification_type', 'priority', 'title', 'message',
            'related_device', 'related_reservation', 'related_feedback',
            'expires_at', 'user_ids'
        ]
    
    def validate_expires_at(self, value):
        """Validate expiration date"""
        if value and value <= timezone.now():
            raise serializers.ValidationError('Expiration date must be in the future')
        return value
    
    def create(self, validated_data):
        """Create notifications for specified users or all users"""
        user_ids = validated_data.pop('user_ids', [])
        
        if user_ids:
            users = User.objects.filter(id__in=user_ids)
        else:
            users = User.objects.filter(is_active=True)
        
        notifications = []
        for user in users:
            notification_data = validated_data.copy()
            notification_data['user'] = user
            notifications.append(Notification(**notification_data))
        
        return Notification.objects.bulk_create(notifications)


class NotificationAnalyticsSerializer(serializers.Serializer):
    """Serializer for notification analytics data"""
    total_notifications = serializers.IntegerField(read_only=True)
    unread_notifications = serializers.IntegerField(read_only=True)
    read_notifications = serializers.IntegerField(read_only=True)
    expired_notifications = serializers.IntegerField(read_only=True)
    
    # By type
    notifications_by_type = serializers.DictField(read_only=True)
    
    # By priority
    notifications_by_priority = serializers.DictField(read_only=True)
    
    # Delivery statistics
    email_delivery_rate = serializers.FloatField(read_only=True)
    sms_delivery_rate = serializers.FloatField(read_only=True)
    
    # Time-based statistics
    notifications_last_7_days = serializers.IntegerField(read_only=True)
    notifications_last_30_days = serializers.IntegerField(read_only=True)
    
    # User engagement
    average_read_time = serializers.FloatField(read_only=True)  # Hours until read
    most_active_users = serializers.ListField(read_only=True)
    
    # System performance
    notification_volume_by_day = serializers.ListField(read_only=True)
    peak_notification_hours = serializers.ListField(read_only=True)


class BulkNotificationActionSerializer(serializers.Serializer):
    """Serializer for bulk notification actions"""
    notification_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=100
    )
    action = serializers.ChoiceField(choices=['mark_read', 'mark_unread', 'delete'])
    
    def validate_notification_ids(self, value):
        """Validate that all notifications exist and belong to the user"""
        request = self.context.get('request')
        if not request or not request.user:
            raise serializers.ValidationError('Authentication required')
        
        notifications = Notification.objects.filter(
            id__in=value,
            user=request.user
        )
        
        if notifications.count() != len(value):
            raise serializers.ValidationError('Some notifications do not exist or do not belong to you')
        
        return value

# Calendar and Analytics Serializers
class CalendarEventSerializer(serializers.Serializer):
    """Serializer for calendar view events"""
    id = serializers.UUIDField()
    title = serializers.CharField()
    start = serializers.DateTimeField()
    end = serializers.DateTimeField()
    device_id = serializers.UUIDField()
    device_name = serializers.CharField()
    user_name = serializers.CharField()
    status = serializers.CharField()
    priority = serializers.CharField()
    color = serializers.CharField()
    
class ReservationAnalyticsSerializer(serializers.Serializer):
    """Serializer for reservation analytics data"""
    total_reservations = serializers.IntegerField()
    pending_reservations = serializers.IntegerField()
    approved_reservations = serializers.IntegerField()
    completed_reservations = serializers.IntegerField()
    cancelled_reservations = serializers.IntegerField()
    average_duration = serializers.FloatField()
    most_popular_devices = serializers.ListField()
    busiest_hours = serializers.ListField()
    user_statistics = serializers.ListField()

class AdminUserManagementSerializer(serializers.ModelSerializer):
    """Admin serializer for comprehensive user management"""
    display_name = serializers.CharField(source='get_display_name', read_only=True)
    is_student = serializers.BooleanField(read_only=True)
    is_staff_member = serializers.BooleanField(read_only=True)
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    has_valid_access = serializers.BooleanField(read_only=True)
    access_status = serializers.CharField(source='get_access_status', read_only=True)
    requires_supervisor = serializers.BooleanField(read_only=True)
    reservation_count = serializers.SerializerMethodField()
    last_activity = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'student_id', 'phone_number', 'department', 'year_of_study',
            'profile_image', 'bio', 'email_notifications', 'sms_notifications',
            'user_type', 'supervisor_email', 'access_granted_until', 'access_reason', 'request_id',
            'is_staff', 'is_active', 'is_student', 'is_staff_member', 'display_name', 'full_name',
            'has_valid_access', 'access_status', 'requires_supervisor',
            'email_verified', 'reservation_count', 'last_activity',
            'last_login', 'date_joined', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'is_student', 'is_staff_member', 'display_name', 'full_name',
            'has_valid_access', 'access_status', 'requires_supervisor',
            'reservation_count', 'last_activity',
            'date_joined', 'created_at', 'updated_at'
        ]
    
    def get_reservation_count(self, obj):
        """Get total number of reservations made by user"""
        return obj.reservations.count()
    
    def get_last_activity(self, obj):
        """Get user's last activity"""
        last_activity = obj.activities.first()
        if last_activity:
            return {
                'activity_type': last_activity.get_activity_type_display(),
                'timestamp': last_activity.created_at,
                'description': last_activity.description
            }
        return None
    
    def validate_request_id(self, value):
        """Validate request ID uniqueness"""
        if value:
            # Check if request ID is already taken by another user
            if self.instance:
                existing = User.objects.filter(request_id=value).exclude(id=self.instance.id)
            else:
                existing = User.objects.filter(request_id=value)
            
            if existing.exists():
                raise serializers.ValidationError('This request ID is already in use.')
        
        return value
    
    def validate(self, data):
        """Admin-specific validation for user management"""
        user_type = data.get('user_type', getattr(self.instance, 'user_type', 'student'))
        supervisor_email = data.get('supervisor_email', getattr(self.instance, 'supervisor_email', ''))
        
        # Require supervisor email for students, researchers, and visitors
        if user_type in ['student', 'researcher', 'visitor'] and not supervisor_email:
            raise serializers.ValidationError({
                'supervisor_email': f'{user_type.title()}s must provide a supervisor email address.'
            })
        
        # Validate access expiry for visitors
        access_granted_until = data.get('access_granted_until')
        if user_type == 'visitor' and not access_granted_until:
            raise serializers.ValidationError({
                'access_granted_until': 'Visitors must have an access expiry date.'
            })
        
        # Validate access reason for non-staff users
        access_reason = data.get('access_reason', getattr(self.instance, 'access_reason', ''))
        if user_type in ['visitor', 'researcher'] and not access_reason:
            raise serializers.ValidationError({
                'access_reason': f'{user_type.title()}s must provide a reason for access.'
            })
        
        return data


class UserAccessRequestSerializer(serializers.ModelSerializer):
    """Serializer for user access requests (for approval workflow)"""
    display_name = serializers.CharField(source='get_display_name', read_only=True)
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    requires_supervisor = serializers.BooleanField(read_only=True)
    access_status = serializers.CharField(source='get_access_status', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'request_id', 'username', 'email', 'first_name', 'last_name',
            'display_name', 'full_name', 'user_type', 'supervisor_email',
            'access_reason', 'access_granted_until', 'requires_supervisor',
            'access_status', 'email_verified', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'display_name', 'full_name', 'requires_supervisor',
            'access_status', 'created_at', 'updated_at'
        ]
    
    def validate(self, data):
        """Validate access request data"""
        user_type = data.get('user_type', 'student')
        supervisor_email = data.get('supervisor_email', '')
        access_reason = data.get('access_reason', '')
        
        # Require supervisor email for students, researchers, and visitors
        if user_type in ['student', 'researcher', 'visitor'] and not supervisor_email:
            raise serializers.ValidationError({
                'supervisor_email': f'{user_type.title()}s must provide a supervisor email address.'
            })
        
        # Require access reason for visitors and researchers
        if user_type in ['visitor', 'researcher'] and not access_reason:
            raise serializers.ValidationError({
                'access_reason': f'{user_type.title()}s must provide a reason for access.'
            })
        
        # Require access expiry for visitors
        access_granted_until = data.get('access_granted_until')
        if user_type == 'visitor' and not access_granted_until:
            raise serializers.ValidationError({
                'access_granted_until': 'Visitors must have an access expiry date.'
            })
        
        return data

# Enhanced Reservation System Serializers

class VenueSerializer(serializers.ModelSerializer):
    """Venue serializer for lab center locations"""
    location_name = serializers.CharField(source='location.name', read_only=True)
    location_building = serializers.CharField(source='location.building', read_only=True)
    location_room = serializers.CharField(source='location.room', read_only=True)
    current_usage = serializers.SerializerMethodField()
    usage_percentage = serializers.SerializerMethodField()
    is_available = serializers.SerializerMethodField()
    current_reservations_count = serializers.SerializerMethodField()
    floor_plan_url = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Venue
        fields = [
            'id', 'name', 'number', 'description', 'location', 'location_name',
            'location_building', 'location_room', 'is_active', 'capacity', 'image',
            'image_url', 'current_usage', 'usage_percentage', 'is_available', 'floor_plan_url', 
            'current_reservations_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_current_usage(self, obj):
        """Get current usage count"""
        return obj.get_current_reservations().count()
    
    def get_usage_percentage(self, obj):
        """Get current usage percentage"""
        return obj.get_usage_percentage()
    
    def get_is_available(self, obj):
        """Check if venue is available now"""
        return obj.is_active and obj.get_current_reservations().count() < obj.capacity
    
    def get_current_reservations_count(self, obj):
        """Get count of current reservations"""
        return obj.get_current_reservations().count()

    def get_floor_plan_url(self, obj):
        """Get floor plan URL - now uses location image"""
        from django.conf import settings
        request = self.context.get('request')
        base = getattr(settings, 'BACKEND_BASE_URL', None)
        # Prefer venue.image, fallback to location.image
        try:
            if getattr(obj, 'image', None):
                url = obj.image.url
                if request:
                    return request.build_absolute_uri(url)
                if base:
                    return base.rstrip('/') + url
        except Exception:
            pass
        try:
            if getattr(obj.location, 'image', None):
                url = obj.location.image.url
                if request:
                    return request.build_absolute_uri(url)
                if base:
                    return base.rstrip('/') + url
        except Exception:
            pass
        return None

    def get_image_url(self, obj):
        """Get venue image URL"""
        request = self.context.get('request')
        if obj.image:
            try:
                if request:
                    return request.build_absolute_uri(obj.image.url)
                return obj.image.url
            except Exception:
                pass
        return None


class VenueAvailabilitySerializer(serializers.Serializer):
    """Serializer for venue availability queries"""
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    location_id = serializers.UUIDField(required=False)
    
    def validate(self, data):
        """Validate availability query parameters"""
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        if start_time and end_time:
            if end_time <= start_time:
                raise serializers.ValidationError({
                    'end_time': 'End time must be after start time.'
                })
            
            # Check if query is within reasonable time range (e.g., next 6 months)
            from datetime import timedelta
            max_future_time = timezone.now() + timedelta(days=180)
            if start_time > max_future_time:
                raise serializers.ValidationError({
                    'start_time': 'Cannot query availability more than 6 months in advance.'
                })
        
        return data


class EnhancedReservationSerializer(serializers.ModelSerializer):
    """Enhanced reservation serializer with venue and workflow support"""
    # Basic reservation info
    device_name = serializers.CharField(source='reservation.device.name', read_only=True)
    device_id = serializers.UUIDField(source='reservation.device.id', read_only=True)
    user_name = serializers.CharField(source='reservation.user.get_display_name', read_only=True)
    user_email = serializers.CharField(source='reservation.user.email', read_only=True)
    
    # Venue info
    venue = VenueSerializer(read_only=True)
    venue_name = serializers.CharField(source='venue.name', read_only=True)
    venue_number = serializers.IntegerField(source='venue.number', read_only=True)
    venue_location = serializers.CharField(source='venue.location.name', read_only=True)
    
    # Reservation details
    start_time = serializers.DateTimeField(source='reservation.start_time', read_only=True)
    end_time = serializers.DateTimeField(source='reservation.end_time', read_only=True)
    duration_hours = serializers.DecimalField(source='reservation.duration_hours', max_digits=5, decimal_places=2, read_only=True)
    purpose = serializers.CharField(source='reservation.purpose', read_only=True)
    status = serializers.CharField(source='reservation.status', read_only=True)
    priority = serializers.CharField(source='reservation.priority', read_only=True)
    
    # Workflow info
    workflow_progress = serializers.SerializerMethodField()
    can_select_venue = serializers.SerializerMethodField()
    can_confirm_location = serializers.SerializerMethodField()
    requires_venue = serializers.SerializerMethodField()
    
    # Approval info
    approved_by_name = serializers.CharField(source='approved_by.get_display_name', read_only=True, allow_null=True, default=None)
    rejection_reason = serializers.CharField(source='reservation.rejection_reason', read_only=True, allow_blank=True, default='')
    
    # Device accessories
    accessories = AccessorySerializer(source='reservation.device.accessories', many=True, read_only=True)
    
    class Meta:
        model = EnhancedReservation
        fields = [
            'id', 'reservation', 'venue', 'workflow_status', 'created_within_24h',
            'approval_notes', 'approved_at', 'approved_by', 'approved_by_name',
            'device_name', 'device_id', 'user_name', 'user_email',
            'venue_name', 'venue_number', 'venue_location',
            'start_time', 'end_time', 'duration_hours', 'purpose', 'status', 'priority',
            'rejection_reason', 'workflow_progress', 'can_select_venue', 'can_confirm_location', 'requires_venue', 'accessories',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_within_24h', 'approved_at', 'created_at', 'updated_at'
        ]
    
    def get_workflow_progress(self, obj):
        """Get workflow progress percentage"""
        return obj.get_workflow_progress()
    
    def get_can_select_venue(self, obj):
        """Check if venue selection is allowed"""
        return obj.can_select_venue()
    
    def get_can_confirm_location(self, obj):
        """Check if location confirmation is allowed"""
        return obj.can_confirm_location()
    
    def get_requires_venue(self, obj):
        """Check if venue selection is required"""
        return obj.requires_venue()


class CreateEnhancedReservationSerializer(serializers.ModelSerializer):
    """Serializer for creating enhanced reservations"""
    # Basic reservation fields
    device = serializers.UUIDField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    purpose = serializers.CharField()
    notes = serializers.CharField(required=False, allow_blank=True)
    priority = serializers.ChoiceField(choices=Reservation.PRIORITY_CHOICES, default='normal')
    
    # Enhanced fields
    venue = serializers.UUIDField(required=False, allow_null=True)
    
    class Meta:
        model = EnhancedReservation
        fields = [
            'device', 'start_time', 'end_time', 'purpose', 'notes', 'priority', 'venue'
        ]
    
    def validate(self, data):
        """Validate enhanced reservation data with comprehensive time validation"""
        from .models import Device, Venue
        # Simplified validation: use existing helpers; fallback gracefully if module shape differs
        try:
            from .time_validators import validate_24_hour_limit, validate_business_hours, validate_time_conflicts, TimeValidationError
        except Exception:
            validate_24_hour_limit = validate_business_hours = validate_time_conflicts = None
        
        # Validate device exists and is available
        try:
            device = Device.objects.get(id=data['device'])
        except Device.DoesNotExist:
            raise serializers.ValidationError({'device': 'Device not found.'})
        
        if not device.is_active:
            raise serializers.ValidationError({'device': 'Device is not active.'})
        
        # If device requires venue, ensure a venue is provided
        if getattr(device, 'requires_venue', False) and not data.get('venue'):
            raise serializers.ValidationError({'venue': 'This device requires selecting a venue.'})
        
        # Comprehensive time validation
        start_time = data['start_time']
        end_time = data['end_time']
        
        # Apply simplified validations if helpers available
        within_24h = True
        if validate_24_hour_limit:
            try:
                validate_24_hour_limit(start_time, end_time)
            except Exception as e:
                raise serializers.ValidationError({'start_time': str(e)})
            # compute flag
            from django.utils import timezone
            within_24h = (start_time - timezone.now()).total_seconds() <= 24*3600
        if validate_business_hours:
            try:
                validate_business_hours(start_time, end_time, device=device)
            except Exception as e:
                raise serializers.ValidationError({'non_field_errors': [str(e)]})
        if validate_time_conflicts:
            try:
                validate_time_conflicts(start_time, end_time, device=device)
            except Exception as e:
                raise serializers.ValidationError({'non_field_errors': [str(e)]})
        
        data['created_within_24h'] = within_24h
        
        # If device requires venue, ensure venue is provided
        if getattr(device, 'requires_venue', False) and not data.get('venue'):
            raise serializers.ValidationError({'venue': 'This device requires selecting a venue.'})

        # Validate venue if provided
        venue_id = data.get('venue')
        if venue_id:
            try:
                venue = Venue.objects.get(id=venue_id)
                if not venue.is_active:
                    raise serializers.ValidationError({'venue': 'Selected venue is not active.'})
            except Venue.DoesNotExist:
                raise serializers.ValidationError({'venue': 'Venue not found.'})
        
        return data
    
    def create(self, validated_data):
        """Create enhanced reservation with basic reservation"""
        from .models import Device, Reservation, EnhancedReservation, Venue
        from .models import SystemConfig
        from django.utils import timezone
        
        # Extract venue data
        venue_id = validated_data.pop('venue', None)
        venue = None
        if venue_id:
            venue = Venue.objects.get(id=venue_id)
        
        # Extract flag not belonging to Reservation
        created_within_24h = validated_data.pop('created_within_24h', True)
        
        # Create basic reservation
        device = Device.objects.get(id=validated_data.pop('device'))
        reservation = Reservation.objects.create(
            device=device,
            user=self.context['request'].user,
            **validated_data
        )
        
        # Create enhanced reservation
        # Determine workflow based on auto-approve setting
        auto_enabled = SystemConfig.get_config().auto_approve_enabled
        workflow = 'approved' if auto_enabled else 'pending_approval'

        enhanced_reservation = EnhancedReservation.objects.create(
            reservation=reservation,
            venue=venue,
            workflow_status=workflow,
            created_within_24h=created_within_24h
        )

        # Auto-approve reservation if flag is enabled
        if auto_enabled and reservation.status == 'pending':
            reservation.status = 'approved'
            reservation.approved_at = timezone.now()
            reservation.save(update_fields=['status', 'approved_at'])
        
        return enhanced_reservation

    def to_representation(self, instance):
        """Return the standard enhanced reservation representation after create"""
        return EnhancedReservationSerializer(instance, context=self.context).data


class WorkflowUpdateSerializer(serializers.Serializer):
    """Serializer for updating workflow status"""
    new_status = serializers.ChoiceField(choices=EnhancedReservation.WORKFLOW_STATUS_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_new_status(self, value):
        """Validate workflow status transition (without modifying the object)"""
        enhanced_reservation = self.context.get('enhanced_reservation')
        if enhanced_reservation and not enhanced_reservation.can_advance_workflow(value):
            raise serializers.ValidationError(
                f'Cannot transition from {enhanced_reservation.workflow_status} to {value}'
            )
        return value


class ComputerRentalSerializer(serializers.ModelSerializer):
    """Computer reservation serializer with comprehensive fields"""
    user_name = serializers.CharField(source='user.get_display_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    computer_type_display = serializers.CharField(source='get_computer_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    delivery_method_display = serializers.CharField(source='get_delivery_method_display', read_only=True)
    
    # Device information - get actual device name from specifications
    device_name = serializers.SerializerMethodField()
    device_id = serializers.SerializerMethodField()
    
    # Accessories information
    accessories = AccessorySerializer(many=True, read_only=True)
    accessory_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Accessory.objects.all(),
        write_only=True,
        required=False,
        source='accessories'
    )
    
    # Computed fields
    rental_duration_days = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()
    can_be_returned = serializers.SerializerMethodField()
    can_be_cancelled = serializers.SerializerMethodField()
    days_until_due = serializers.SerializerMethodField()
    late_fee = serializers.SerializerMethodField()
    
    # Approval info
    approved_by_name = serializers.CharField(source='approved_by.get_display_name', read_only=True)
    
    class Meta:
        model = ComputerRental
        fields = [
            'id', 'user', 'user_name', 'user_email', 'computer_type', 'computer_type_display',
            'device_name', 'device_id',  # Add device info
            'specifications', 'accessories', 'accessory_ids', 'start_date', 'end_date', 'actual_return_date',
            'purpose', 'delivery_method', 'delivery_method_display', 'delivery_address',
            'daily_rate', 'total_cost', 'deposit', 'status', 'status_display',
            'admin_notes', 'user_notes', 'approved_by', 'approved_by_name', 'approved_at',
            'rental_duration_days', 'is_overdue', 'can_be_returned', 'can_be_cancelled',
            'days_until_due', 'late_fee', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'total_cost', 'approved_by', 'approved_at', 'created_at', 'updated_at'
        ]
    
    def get_device_name(self, obj):
        """Get actual device name from specifications"""
        if obj.specifications and 'selected_device_id' in obj.specifications:
            try:
                device = Device.objects.get(id=obj.specifications['selected_device_id'])
                return device.name
            except Device.DoesNotExist:
                pass
        return obj.get_computer_type_display()
    
    def get_device_id(self, obj):
        """Get device ID from specifications"""
        if obj.specifications and 'selected_device_id' in obj.specifications:
            return obj.specifications['selected_device_id']
        return None
    
    def get_rental_duration_days(self, obj):
        """Get rental duration in days"""
        return obj.get_rental_duration_days()
    
    def get_is_overdue(self, obj):
        """Check if rental is overdue"""
        return obj.is_overdue()
    
    def get_can_be_returned(self, obj):
        """Check if rental can be returned"""
        return obj.can_be_returned()
    
    def get_can_be_cancelled(self, obj):
        """Check if rental can be cancelled"""
        return obj.can_be_cancelled()
    
    def get_days_until_due(self, obj):
        """Get days until rental is due"""
        return obj.get_days_until_due()
    
    def get_late_fee(self, obj):
        """Calculate late fee if applicable"""
        return obj.calculate_late_fee()


class CreateComputerRentalSerializer(serializers.ModelSerializer):
    """Serializer for creating computer rentals"""
    accessory_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Accessory.objects.all(),
        required=False,
        write_only=True
    )
    
    class Meta:
        model = ComputerRental
        fields = [
            'computer_type', 'specifications', 'accessory_ids', 'start_date', 'end_date',
            'purpose', 'delivery_method', 'delivery_address', 'user_notes'
        ]
        extra_kwargs = {
            'computer_type': { 'required': False },
        }
    
    def validate(self, data):
        """Validate computer rental data"""
        # Default computer_type if omitted (UI now selects a specific device)
        if not data.get('computer_type'):
            data['computer_type'] = 'laptop_basic'
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        delivery_method = data.get('delivery_method')
        delivery_address = data.get('delivery_address', '')
        
        # Validate date range
        if end_date <= start_date:
            raise serializers.ValidationError({'end_date': 'End date must be after start date.'})
        
        # Validate delivery address for delivery method
        if delivery_method == 'delivery' and not delivery_address.strip():
            raise serializers.ValidationError({
                'delivery_address': 'Delivery address is required when delivery method is "delivery".'
            })
        
        # Validate rental duration (e.g., max 30 days)
        duration = end_date - start_date
        if duration.days > 30:
            raise serializers.ValidationError({
                'end_date': 'Rental duration cannot exceed 30 days.'
            })
        
        return data
    
    def create(self, validated_data):
        """Create computer rental with calculated costs"""
        from decimal import Decimal
        
        # Extract accessories if provided
        accessory_ids = validated_data.pop('accessory_ids', [])
        
        # Set default daily rates based on computer type
        daily_rates = {
            'laptop_basic': Decimal('15.00'),
            'laptop_advanced': Decimal('25.00'),
            'desktop_basic': Decimal('20.00'),
            'desktop_workstation': Decimal('35.00'),
            'tablet': Decimal('12.00'),
            'chromebook': Decimal('10.00'),
        }
        
        # Set default deposits based on computer type
        deposits = {
            'laptop_basic': Decimal('100.00'),
            'laptop_advanced': Decimal('200.00'),
            'desktop_basic': Decimal('150.00'),
            'desktop_workstation': Decimal('300.00'),
            'tablet': Decimal('150.00'),
            'chromebook': Decimal('80.00'),
        }
        
        computer_type = validated_data['computer_type']
        validated_data['daily_rate'] = daily_rates.get(computer_type, Decimal('20.00'))
        validated_data['deposit'] = deposits.get(computer_type, Decimal('150.00'))
        validated_data['user'] = self.context['request'].user
        
        # Create the rental
        rental = super().create(validated_data)
        
        # Add accessories if provided
        if accessory_ids:
            rental.accessories.set(accessory_ids)
        
        return rental


class ComputerRentalStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating computer rental status"""
    status = serializers.ChoiceField(choices=ComputerRental.RENTAL_STATUS_CHOICES)
    admin_notes = serializers.CharField(required=False, allow_blank=True)
    actual_return_date = serializers.DateTimeField(required=False, allow_null=True)
    
    def validate(self, data):
        """Validate status update"""
        rental = self.context.get('rental')
        new_status = data.get('status')
        
        if not rental:
            raise serializers.ValidationError('Rental context is required.')
        
        # Validate status transitions
        valid_transitions = {
            'pending': ['approved', 'cancelled'],
            'approved': ['active', 'cancelled'],
            'active': ['returned', 'overdue'],
            'returned': [],  # Terminal state
            'overdue': ['returned'],
            'cancelled': [],  # Terminal state
        }
        
        current_status = rental.status
        if new_status not in valid_transitions.get(current_status, []):
            raise serializers.ValidationError({
                'status': f'Cannot transition from {current_status} to {new_status}'
            })
        
        # Require actual return date for returned status
        if new_status == 'returned' and not data.get('actual_return_date'):
            data['actual_return_date'] = timezone.now()
        
        return data


class ComputerAvailabilitySerializer(serializers.Serializer):
    """Serializer for computer availability queries"""
    computer_type = serializers.ChoiceField(
        choices=ComputerRental.COMPUTER_TYPE_CHOICES,
        required=False
    )
    start_date = serializers.DateTimeField()
    end_date = serializers.DateTimeField()
    specifications = serializers.JSONField(required=False)
    
    def validate(self, data):
        """Validate availability query"""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if end_date <= start_date:
            raise serializers.ValidationError({'end_date': 'End date must be after start date.'})
        
        # Validate specifications format
        specifications = data.get('specifications', {})
        if specifications and not isinstance(specifications, dict):
            raise serializers.ValidationError({
                'specifications': 'Specifications must be a valid JSON object.'
            })
        
        return data


class CostCalculationSerializer(serializers.Serializer):
    """Enhanced serializer for cost calculation requests"""
    computer_type = serializers.ChoiceField(choices=ComputerRental.COMPUTER_TYPE_CHOICES)
    start_date = serializers.DateTimeField()
    end_date = serializers.DateTimeField()
    delivery_method = serializers.ChoiceField(
        choices=[('pickup', 'Pickup'), ('delivery', 'Delivery')],
        default='pickup',
        required=False
    )
    specifications = serializers.JSONField(required=False, default=dict)
    
    def validate(self, data):
        """Validate cost calculation parameters"""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if end_date <= start_date:
            raise serializers.ValidationError({'end_date': 'End date must be after start date.'})
        
        # Validate specifications if provided
        specifications = data.get('specifications', {})
        if specifications:
            valid_ram_options = ['8GB', '16GB', '32GB', '64GB']
            valid_cpu_options = ['Intel i5', 'Intel i7', 'Intel i9', 'AMD Ryzen 5', 'AMD Ryzen 7', 'AMD Ryzen 9']
            valid_gpu_options = ['integrated', 'nvidia_gtx', 'nvidia_rtx', 'amd_radeon']
            
            if 'ram' in specifications and specifications['ram'] not in valid_ram_options:
                raise serializers.ValidationError({'specifications': f'Invalid RAM option. Must be one of: {valid_ram_options}'})
            
            if 'cpu' in specifications and specifications['cpu'] not in valid_cpu_options:
                raise serializers.ValidationError({'specifications': f'Invalid CPU option. Must be one of: {valid_cpu_options}'})
            
            if 'gpu' in specifications and specifications['gpu'] not in valid_gpu_options:
                raise serializers.ValidationError({'specifications': f'Invalid GPU option. Must be one of: {valid_gpu_options}'})
        
        return data


# Business Time Rule Management Serializers

class BusinessTimeRuleSerializer(serializers.ModelSerializer):
    """Business time rule serializer with comprehensive validation"""
    rule_type_display = serializers.CharField(source='get_rule_type_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_display_name', read_only=True)
    device_category_names = serializers.SerializerMethodField()
    device_names = serializers.SerializerMethodField()
    venue_names = serializers.SerializerMethodField()
    effective_max_hours = serializers.SerializerMethodField()
    weekday_names = serializers.SerializerMethodField()
    
    class Meta:
        model = BusinessTimeRule
        fields = [
            'id', 'name', 'description', 'rule_type', 'rule_type_display',
            'priority', 'priority_display', 'start_date', 'end_date',
            'start_time', 'end_time', 'is_recurring', 'weekdays', 'weekday_names',
            'applies_to_all_devices', 'device_categories', 'device_category_names',
            'devices', 'device_names', 'applies_to_all_venues', 'venues', 'venue_names',
            'allows_reservations', 'max_reservation_hours', 'effective_max_hours',
            'requires_approval', 'is_active', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_device_category_names(self, obj):
        """Get names of device categories this rule applies to"""
        return [category.name for category in obj.device_categories.all()]
    
    def get_device_names(self, obj):
        """Get names of devices this rule applies to"""
        return [device.name for device in obj.devices.all()]
    
    def get_venue_names(self, obj):
        """Get names of venues this rule applies to"""
        return [venue.name for venue in obj.venues.all()]
    
    def get_effective_max_hours(self, obj):
        """Get effective maximum reservation hours"""
        return obj.get_effective_max_hours()
    
    def get_weekday_names(self, obj):
        """Get human-readable weekday names"""
        if not obj.weekdays:
            return []
        
        weekday_map = {
            0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday',
            4: 'Friday', 5: 'Saturday', 6: 'Sunday'
        }
        return [weekday_map.get(day, f'Day {day}') for day in obj.weekdays]
    
    def validate(self, data):
        """Comprehensive validation for business time rules"""
        rule_type = data.get('rule_type')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        is_recurring = data.get('is_recurring', False)
        weekdays = data.get('weekdays', [])
        
        # Validate date range for non-recurring rules
        if not is_recurring:
            if start_date and end_date and start_date >= end_date:
                raise serializers.ValidationError({
                    'end_date': 'End date must be after start date for non-recurring rules.'
                })
        
        # Validate time range
        if start_time and end_time:
            # Allow overnight time ranges (e.g., 22:00 to 06:00)
            pass  # Both same-day and overnight ranges are valid
        
        # Validate recurring rule requirements
        if is_recurring:
            if not weekdays:
                raise serializers.ValidationError({
                    'weekdays': 'Recurring rules must specify at least one weekday.'
                })
            
            # Validate weekday values
            invalid_weekdays = [day for day in weekdays if day not in range(7)]
            if invalid_weekdays:
                raise serializers.ValidationError({
                    'weekdays': f'Invalid weekday values: {invalid_weekdays}. Must be 0-6 (Monday-Sunday).'
                })
        
        # Validate rule type specific requirements
        if rule_type == 'working_hours':
            if not start_time or not end_time:
                raise serializers.ValidationError({
                    'non_field_errors': 'Working hours rules must specify start and end times.'
                })
        
        elif rule_type == 'holiday':
            if is_recurring and not weekdays:
                # For non-recurring holidays, dates are required
                if not start_date:
                    raise serializers.ValidationError({
                        'start_date': 'Holiday rules must specify a start date or be recurring with weekdays.'
                    })
        
        elif rule_type == 'maintenance_window':
            if not start_time or not end_time:
                raise serializers.ValidationError({
                    'non_field_errors': 'Maintenance window rules must specify start and end times.'
                })
        
        # Validate max reservation hours
        max_hours = data.get('max_reservation_hours')
        if max_hours is not None and (max_hours < 1 or max_hours > 168):
            raise serializers.ValidationError({
                'max_reservation_hours': 'Maximum reservation hours must be between 1 and 168 (1 week).'
            })
        
        # Validate scope - must apply to something
        applies_to_all_devices = data.get('applies_to_all_devices', True)
        applies_to_all_venues = data.get('applies_to_all_venues', True)
        device_categories = data.get('device_categories', [])
        devices = data.get('devices', [])
        venues = data.get('venues', [])
        
        if not applies_to_all_devices and not device_categories and not devices:
            raise serializers.ValidationError({
                'non_field_errors': 'Rule must apply to all devices or specify specific devices/categories.'
            })
        
        if not applies_to_all_venues and not venues:
            raise serializers.ValidationError({
                'non_field_errors': 'Rule must apply to all venues or specify specific venues.'
            })
        
        return data


class CreateBusinessTimeRuleSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating business time rules"""
    class Meta:
        model = BusinessTimeRule
        fields = [
            'name', 'description', 'rule_type', 'priority',
            'start_date', 'end_date', 'start_time', 'end_time',
            'is_recurring', 'weekdays', 'applies_to_all_devices',
            'device_categories', 'devices', 'applies_to_all_venues', 'venues',
            'allows_reservations', 'max_reservation_hours', 'requires_approval'
        ]
    
    def validate(self, data):
        """Use the same validation as BusinessTimeRuleSerializer"""
        temp_serializer = BusinessTimeRuleSerializer(context=self.context)
        return temp_serializer.validate(data)


class TimeRuleExceptionSerializer(serializers.ModelSerializer):
    """Time rule exception serializer"""
    exception_type_display = serializers.CharField(source='get_exception_type_display', read_only=True)
    overrides_rule_name = serializers.CharField(source='overrides_rule.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_display_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_display_name', read_only=True)
    effective_max_hours = serializers.SerializerMethodField()
    is_currently_active = serializers.SerializerMethodField()
    duration_hours = serializers.SerializerMethodField()
    
    class Meta:
        model = TimeRuleException
        fields = [
            'id', 'name', 'description', 'exception_type', 'exception_type_display',
            'start_datetime', 'end_datetime', 'duration_hours',
            'overrides_rule', 'overrides_rule_name', 'allows_reservations',
            'max_reservation_hours', 'effective_max_hours', 'requires_approval',
            'approved_by', 'approved_by_name', 'approved_at',
            'is_active', 'is_currently_active', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'approved_by', 'approved_at', 'created_by', 'created_at', 'updated_at']
    
    def get_effective_max_hours(self, obj):
        """Get effective maximum reservation hours"""
        return obj.get_effective_max_hours()
    
    def get_is_currently_active(self, obj):
        """Check if exception is currently active"""
        return obj.is_active_at_datetime(timezone.now())
    
    def get_duration_hours(self, obj):
        """Get duration of the exception in hours"""
        if obj.start_datetime and obj.end_datetime:
            duration = obj.end_datetime - obj.start_datetime
            return round(duration.total_seconds() / 3600, 2)
        return 0
    
    def validate(self, data):
        """Validate time rule exception data"""
        start_datetime = data.get('start_datetime')
        end_datetime = data.get('end_datetime')
        
        if start_datetime and end_datetime:
            if end_datetime <= start_datetime:
                raise serializers.ValidationError({
                    'end_datetime': 'End datetime must be after start datetime.'
                })
            
            # Check if exception is in the past
            if end_datetime <= timezone.now():
                raise serializers.ValidationError({
                    'end_datetime': 'Exception cannot be entirely in the past.'
                })
            
            # Validate duration (max 7 days)
            duration = end_datetime - start_datetime
            if duration.total_seconds() > 7 * 24 * 3600:  # 7 days
                raise serializers.ValidationError({
                    'end_datetime': 'Exception duration cannot exceed 7 days.'
                })
        
        # Validate max reservation hours
        max_hours = data.get('max_reservation_hours')
        if max_hours is not None and (max_hours < 1 or max_hours > 168):
            raise serializers.ValidationError({
                'max_reservation_hours': 'Maximum reservation hours must be between 1 and 168 (1 week).'
            })
        
        return data


class CreateTimeRuleExceptionSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating time rule exceptions"""
    class Meta:
        model = TimeRuleException
        fields = [
            'name', 'description', 'exception_type', 'start_datetime', 'end_datetime',
            'overrides_rule', 'allows_reservations', 'max_reservation_hours', 'requires_approval'
        ]
    
    def validate(self, data):
        """Use the same validation as TimeRuleExceptionSerializer"""
        temp_serializer = TimeRuleExceptionSerializer(context=self.context)
        return temp_serializer.validate(data)


class TimeRuleValidationSerializer(serializers.Serializer):
    """Serializer for validating time against business rules"""
    device_id = serializers.UUIDField(required=False)
    venue_id = serializers.UUIDField(required=False)
    start_datetime = serializers.DateTimeField()
    end_datetime = serializers.DateTimeField()
    
    def validate(self, data):
        """Validate time rule validation request"""
        start_datetime = data.get('start_datetime')
        end_datetime = data.get('end_datetime')
        
        if end_datetime <= start_datetime:
            raise serializers.ValidationError({
                'end_datetime': 'End datetime must be after start datetime.'
            })
        
        if start_datetime <= timezone.now():
            raise serializers.ValidationError({
                'start_datetime': 'Start datetime cannot be in the past.'
            })
        
        return data


class BusinessHoursConfigSerializer(serializers.Serializer):
    """Serializer for business hours configuration"""
    monday_start = serializers.TimeField(required=False, allow_null=True)
    monday_end = serializers.TimeField(required=False, allow_null=True)
    tuesday_start = serializers.TimeField(required=False, allow_null=True)
    tuesday_end = serializers.TimeField(required=False, allow_null=True)
    wednesday_start = serializers.TimeField(required=False, allow_null=True)
    wednesday_end = serializers.TimeField(required=False, allow_null=True)
    thursday_start = serializers.TimeField(required=False, allow_null=True)
    thursday_end = serializers.TimeField(required=False, allow_null=True)
    friday_start = serializers.TimeField(required=False, allow_null=True)
    friday_end = serializers.TimeField(required=False, allow_null=True)
    saturday_start = serializers.TimeField(required=False, allow_null=True)
    saturday_end = serializers.TimeField(required=False, allow_null=True)
    sunday_start = serializers.TimeField(required=False, allow_null=True)
    sunday_end = serializers.TimeField(required=False, allow_null=True)
    
    def validate(self, data):
        """Validate business hours configuration"""
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        for day in weekdays:
            start_key = f'{day}_start'
            end_key = f'{day}_end'
            start_time = data.get(start_key)
            end_time = data.get(end_key)
            
            # If one is provided, both must be provided
            if (start_time is None) != (end_time is None):
                raise serializers.ValidationError({
                    day: f'Both start and end times must be provided for {day}, or both must be null.'
                })
            
            # Validate time order (allow overnight hours)
            if start_time and end_time:
                # Both same-day and overnight ranges are valid
                pass
        
        return data