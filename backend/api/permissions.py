"""
Custom permission classes for different user roles and access control
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser
from .models import User, Device, Reservation, Feedback


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object
        return obj.user == request.user


class IsOwnerOrStaff(permissions.BasePermission):
    """
    Custom permission to allow owners or staff to access objects.
    """
    
    def has_object_permission(self, request, view, obj):
        # Staff can access everything
        if request.user.is_staff:
            return True
        
        # Users can only access their own objects
        return hasattr(obj, 'user') and obj.user == request.user


class IsStaffOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow staff to edit objects.
    Regular users can only read.
    """
    
    def has_permission(self, request, view):
        # Read permissions for authenticated users
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        
        # Write permissions only for staff
        return request.user.is_authenticated and request.user.is_staff


class IsAdminUser(permissions.BasePermission):
    """
    Custom permission to only allow admin users.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff


class CanManageReservations(permissions.BasePermission):
    """
    Custom permission for reservation management.
    Users can manage their own reservations, staff can manage all.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Staff can manage all reservations
        if request.user.is_staff:
            return True
        
        # Users can only manage their own reservations
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class CanApproveReservations(permissions.BasePermission):
    """
    Custom permission for reservation approval.
    Only staff members can approve/reject reservations.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff


class CanManageDevices(permissions.BasePermission):
    """
    Custom permission for device management.
    Only staff can create/update/delete devices.
    """
    
    def has_permission(self, request, view):
        # Read permissions for authenticated users
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        
        # Write permissions only for staff
        return request.user.is_authenticated and request.user.is_staff


class CanViewUserProfiles(permissions.BasePermission):
    """
    Custom permission for viewing user profiles.
    Users can view their own profile, staff can view all.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Staff can view all profiles
        if request.user.is_staff:
            return True
        
        # Users can only view their own profile
        return obj == request.user


class CanManageFeedback(permissions.BasePermission):
    """
    Custom permission for feedback management.
    Users can manage their own feedback, staff can manage all.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Staff can manage all feedback
        if request.user.is_staff:
            return True
        
        # Users can only manage their own feedback
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class IsStudentUser(permissions.BasePermission):
    """
    Custom permission to check if user is a student.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            hasattr(request.user, 'is_student') and 
            request.user.is_student
        )


class CanMakeReservations(permissions.BasePermission):
    """
    Custom permission for making reservations.
    Only authenticated users with valid student status can make reservations.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can always make reservations
        if request.user.is_staff:
            return True
        
        # Students with valid student_id can make reservations
        return bool(request.user.student_id)


class CanAccessAdminFeatures(permissions.BasePermission):
    """
    Custom permission for admin-only features.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.is_staff and 
            request.user.is_active
        )


class CanViewAnalytics(permissions.BasePermission):
    """
    Custom permission for viewing analytics and reports.
    Only staff members can view analytics.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff


class CanManageUsers(permissions.BasePermission):
    """
    Custom permission for user management.
    Only superusers can manage other users.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.is_superuser
        )
    
    def has_object_permission(self, request, view, obj):
        # Superusers can manage all users
        if request.user.is_superuser:
            return True
        
        # Users can only manage their own profile
        return obj == request.user


class CanAccessSystemSettings(permissions.BasePermission):
    """
    Custom permission for system settings access.
    Only superusers can access system settings.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.is_superuser and 
            request.user.is_active
        )


class DevicePermission(permissions.BasePermission):
    """
    Comprehensive device permission class.
    """
    
    def has_permission(self, request, view):
        # Always allow safe (read-only) methods for anonymous users
        if request.method in permissions.SAFE_METHODS:
            return True

        # For non-safe (write) methods, require authenticated staff
        if not request.user.is_authenticated:
            return False

        return request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for all authenticated users
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions only for staff
        return request.user.is_staff


class ReservationPermission(permissions.BasePermission):
    """
    Comprehensive reservation permission class.
    """
    
    def has_permission(self, request, view):
        # Must be authenticated
        if not request.user.is_authenticated:
            return False
        
        # Staff can do everything
        if request.user.is_staff:
            return True
        
        # Students can create reservations if they have student_id
        if request.method == 'POST':
            return bool(request.user.student_id)
        
        # Read permissions for authenticated users
        return True
    
    def has_object_permission(self, request, view, obj):
        # Staff can manage all reservations
        if request.user.is_staff:
            return True
        
        # Users can only manage their own reservations
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class FeedbackPermission(permissions.BasePermission):
    """
    Comprehensive feedback permission class.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Staff can manage all feedback
        if request.user.is_staff:
            return True
        
        # Users can only manage their own feedback
        if hasattr(obj, 'user'):
            # Users can read their own feedback
            if request.method in permissions.SAFE_METHODS:
                return obj.user == request.user
            
            # Users can only create/update their own feedback
            # But cannot respond to feedback (that's staff only)
            if request.method in ['PUT', 'PATCH']:
                # Check if trying to update response fields
                response_fields = ['response', 'responded_by', 'responded_at', 'status']
                if any(field in request.data for field in response_fields):
                    return False
                return obj.user == request.user
            
            return obj.user == request.user
        
        return False


class RoleBasedPermission(permissions.BasePermission):
    """
    Enhanced role-based permission system with granular control
    """
    
    # Define role hierarchies
    ROLE_HIERARCHY = {
        'superuser': 100,
        'admin': 80,
        'staff': 60,
        'teacher': 40,
        'student': 20,
        'guest': 10
    }
    
    # Define action permissions for each role
    ROLE_PERMISSIONS = {
        'superuser': ['*'],  # All permissions
        'admin': [
            'view_all_users', 'manage_users', 'view_all_devices', 'manage_devices',
            'view_all_reservations', 'manage_reservations', 'approve_reservations',
            'view_all_feedback', 'respond_to_feedback', 'view_analytics',
            'manage_system_settings'
        ],
        'staff': [
            'view_devices', 'manage_devices', 'view_reservations', 'approve_reservations',
            'view_feedback', 'respond_to_feedback', 'view_basic_analytics'
        ],
        'teacher': [
            'view_devices', 'create_reservations', 'view_own_reservations',
            'cancel_own_reservations', 'submit_feedback', 'view_own_feedback'
        ],
        'student': [
            'view_devices', 'create_reservations', 'view_own_reservations',
            'cancel_own_reservations', 'submit_feedback', 'view_own_feedback'
        ],
        'guest': ['view_devices']
    }
    
    def __init__(self, required_permission=None, required_role=None):
        self.required_permission = required_permission
        self.required_role = required_role
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        user_role = self.get_user_role(request.user)
        
        # Check role requirement
        if self.required_role:
            if not self.has_role_or_higher(user_role, self.required_role):
                return False
        
        # Check specific permission
        if self.required_permission:
            if not self.has_permission_for_role(user_role, self.required_permission):
                return False
        
        return True
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        user_role = self.get_user_role(request.user)
        
        # Superusers and admins can access everything
        if user_role in ['superuser', 'admin']:
            return True
        
        # Staff can access most objects
        if user_role == 'staff':
            # Staff cannot modify superuser objects
            if hasattr(obj, 'user') and self.get_user_role(obj.user) == 'superuser':
                return request.method in permissions.SAFE_METHODS
            return True
        
        # Regular users can only access their own objects
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False
    
    def get_user_role(self, user):
        """Determine user role based on user attributes"""
        if user.is_superuser:
            return 'superuser'
        elif user.is_staff:
            # Check if user is admin (has additional permissions)
            if hasattr(user, 'is_admin') and user.is_admin:
                return 'admin'
            return 'staff'
        elif hasattr(user, 'is_teacher') and user.is_teacher:
            return 'teacher'
        elif user.student_id:
            return 'student'
        else:
            return 'guest'
    
    def has_role_or_higher(self, user_role, required_role):
        """Check if user has required role or higher"""
        user_level = self.ROLE_HIERARCHY.get(user_role, 0)
        required_level = self.ROLE_HIERARCHY.get(required_role, 0)
        return user_level >= required_level
    
    def has_permission_for_role(self, user_role, permission):
        """Check if role has specific permission"""
        role_permissions = self.ROLE_PERMISSIONS.get(user_role, [])
        return '*' in role_permissions or permission in role_permissions


class TimeBasedPermission(permissions.BasePermission):
    """
    Permission class that considers time-based restrictions
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can access anytime
        if request.user.is_staff:
            return True
        
        # Check if current time is within allowed hours
        from django.utils import timezone
        now = timezone.now()
        current_hour = now.hour
        
        # Allow access between 6 AM and 11 PM
        if 6 <= current_hour <= 23:
            return True
        
        # Outside hours, only allow viewing
        return request.method in permissions.SAFE_METHODS


class IPBasedPermission(permissions.BasePermission):
    """
    Permission class that considers IP-based restrictions
    """
    
    # Define allowed IP ranges (example)
    ALLOWED_IP_RANGES = [
        '192.168.1.0/24',    # Local network
        '10.0.0.0/8',        # Private network
        '172.16.0.0/12',     # Private network
        '131.251.0.0/16',    # Cardiff University IP range (example)
    ]
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Staff can access from anywhere
        if request.user.is_staff:
            return True
        
        # Check IP address
        client_ip = self.get_client_ip(request)
        
        # Allow localhost for development
        if client_ip in ['127.0.0.1', 'localhost', '::1']:
            return True
        
        # Check against allowed IP ranges
        import ipaddress
        try:
            client_ip_obj = ipaddress.ip_address(client_ip)
            for ip_range in self.ALLOWED_IP_RANGES:
                if client_ip_obj in ipaddress.ip_network(ip_range):
                    return True
        except ValueError:
            # Invalid IP address
            return False
        
        return False
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class DeviceAccessPermission(permissions.BasePermission):
    """
    Specialized permission for device access with training requirements
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Staff can access all devices
        if request.user.is_staff:
            return True
        
        # Check if device requires training
        if hasattr(obj, 'requires_training') and obj.requires_training:
            # Check if user has completed training
            if not self.user_has_training(request.user, obj):
                return False
        
        # Check if device is available for user's role
        user_role = RoleBasedPermission().get_user_role(request.user)
        if hasattr(obj, 'allowed_roles'):
            if user_role not in obj.allowed_roles:
                return False
        
        return True
    
    def user_has_training(self, user, device):
        """Check if user has completed required training for device"""
        # This would check against a training records system
        # For now, return True for staff and False for others
        return user.is_staff


class ReservationTimePermission(permissions.BasePermission):
    """
    Permission class for reservation time restrictions
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        from django.utils import timezone
        
        # Staff can manage all reservations
        if request.user.is_staff:
            return True
        
        # Users can only manage their own reservations
        if hasattr(obj, 'user') and obj.user != request.user:
            return False
        
        # Check if reservation can still be modified
        if request.method not in permissions.SAFE_METHODS:
            # Cannot modify reservations that have already started
            if hasattr(obj, 'start_time') and obj.start_time <= timezone.now():
                return False
            
            # Cannot modify reservations starting within 2 hours
            if hasattr(obj, 'start_time'):
                time_until_start = obj.start_time - timezone.now()
                if time_until_start.total_seconds() < 7200:  # 2 hours
                    return False
        
        return True