from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import uuid

class User(AbstractUser):
    """Enhanced User model with student-specific fields"""
    
    # Student-specific fields
    student_id = models.CharField(
        max_length=20, 
        unique=True, 
        null=True, 
        blank=True,
        validators=[RegexValidator(
            regex=r'^[A-Z0-9]{6,20}$',
            message='Student ID must be 6-20 characters, letters and numbers only'
        )],
        help_text='Cardiff University Student ID'
    )
    phone_number = models.CharField(
        max_length=20, 
        blank=True,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message='Phone number must be entered in the format: "+999999999". Up to 15 digits allowed.'
        )]
    )
    department = models.CharField(max_length=100, blank=True, help_text='Academic department')
    year_of_study = models.IntegerField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text='Current year of study (1-10)'
    )
    
    # Access management fields
    USER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('faculty', 'Faculty'),
        ('researcher', 'Researcher'),
        ('visitor', 'Visitor'),
        ('admin', 'Administrator'),
    ]
    
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='student',
        help_text='User type/role in the university'
    )
    supervisor_email = models.EmailField(
        blank=True,
        help_text='Email of supervisor/advisor (required for students and researchers)'
    )
    access_granted_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Date and time when access expires'
    )
    access_reason = models.TextField(
        blank=True,
        help_text='Reason for granting access to the system'
    )
    request_id = models.CharField(
        max_length=50,
        blank=True,
        unique=True,
        help_text='Unique request ID for access approval tracking'
    )
    
    # Profile fields
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, help_text='Short bio or description')
    
    # Preferences
    email_notifications = models.BooleanField(default=True, help_text='Receive email notifications')
    sms_notifications = models.BooleanField(default=False, help_text='Receive SMS notifications')
    
    # Authentication fields
    email_verified = models.BooleanField(default=False, help_text='Whether the user has verified their email address')
    email_verification_token = models.CharField(max_length=255, blank=True, help_text='Token for email verification')
    email_verification_sent_at = models.DateTimeField(null=True, blank=True, help_text='When verification email was sent')
    
    # Password reset fields
    password_reset_token = models.CharField(max_length=255, blank=True, help_text='Token for password reset')
    password_reset_sent_at = models.DateTimeField(null=True, blank=True, help_text='When password reset email was sent')
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    
    # Fix related_name conflicts
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="api_user_set",
        related_query_name="api_user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="api_user_set",
        related_query_name="api_user",
    )
    
    class Meta:
        db_table = 'api_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.username})" if self.get_full_name() else self.username
    
    def save(self, *args, **kwargs):
        """Ensure a unique request_id is generated when missing or blank.
        This prevents UNIQUE constraint errors when creating users via Admin.
        """
        if not getattr(self, 'request_id', None) or not str(self.request_id).strip():
            self.request_id = f"REQ-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)
    
    def get_display_name(self):
        """Get user's display name"""
        return self.get_full_name() or self.username
    
    @property
    def is_student(self):
        """Check if user is a student"""
        return self.user_type == 'student' or bool(self.student_id and not self.is_staff)
    
    @property
    def is_staff_member(self):
        """Check if user is staff"""
        return self.user_type in ['staff', 'faculty', 'admin'] or self.is_staff
    
    def has_valid_access(self):
        """Check if user has valid access (not expired)"""
        if not self.access_granted_until:
            return True  # No expiry set means permanent access
        return timezone.now() <= self.access_granted_until
    
    def get_access_status(self):
        """Get user's access status"""
        if not self.has_valid_access():
            return 'expired'
        elif self.access_granted_until:
            days_remaining = (self.access_granted_until - timezone.now()).days
            if days_remaining <= 7:
                return 'expiring_soon'
        return 'active'
    
    def requires_supervisor(self):
        """Check if user type requires supervisor approval"""
        return self.user_type in ['student', 'researcher', 'visitor']

class DeviceCategory(models.Model):
    """Device categories for better organization"""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Icon class name')
    color = models.CharField(
        max_length=7, 
        default='#6B7280',
        validators=[RegexValidator(
            regex=r'^#[0-9A-Fa-f]{6}$',
            message='Color must be a valid hex color code (e.g., #FF0000)'
        )],
        help_text='Hex color code for category'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_device_category'
        verbose_name = 'Device Category'
        verbose_name_plural = 'Device Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Location(models.Model):
    """Physical locations where devices are stored"""
    
    name = models.CharField(max_length=100, unique=True)
    building = models.CharField(max_length=100, blank=True)
    room = models.CharField(max_length=50, blank=True)
    floor = models.CharField(max_length=20, blank=True)
    description = models.TextField(blank=True)
    contact_person = models.CharField(max_length=100, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    
    # Location image
    image = models.ImageField(
        upload_to='locations/',
        blank=True,
        null=True,
        help_text='Location image showing the physical space'
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_location'
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'
        ordering = ['building', 'room']
    
    def __str__(self):
        if self.building and self.room:
            return f"{self.name} ({self.building} - {self.room})"
        return self.name

class Device(models.Model):
    """Enhanced Device model with comprehensive fields"""
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('in_use', 'In Use'),
        ('maintenance', 'Under Maintenance'),
        ('retired', 'Retired'),
        ('damaged', 'Damaged'),
    ]
    
    CONDITION_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
        ('needs_repair', 'Needs Repair'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField()
    model_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True, unique=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    
    # Categorization
    category = models.ForeignKey(
        DeviceCategory, 
        on_delete=models.PROTECT,
        related_name='devices',
        help_text='Device category'
    )
    location = models.ForeignKey(
        Location, 
        on_delete=models.PROTECT,
        related_name='devices',
        help_text='Physical location of the device'
    )
    
    # Status and condition
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', db_index=True)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    
    # Media
    image = models.ImageField(upload_to='devices/', blank=True, null=True)
    manual_url = models.URLField(blank=True, help_text='Link to device manual or documentation')
    
    # Technical specifications (JSON field for flexibility)
    specifications = models.JSONField(
        default=dict, 
        blank=True,
        help_text='Technical specifications as JSON (e.g., {"weight": "2.5kg", "power": "100W"})'
    )
    
    # Operational details
    purchase_date = models.DateField(null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)
    last_maintenance = models.DateField(null=True, blank=True)
    next_maintenance = models.DateField(null=True, blank=True)
    
    # Usage restrictions
    requires_training = models.BooleanField(default=False, help_text='Requires special training to use')
    requires_venue = models.BooleanField(default=False, help_text='Requires a venue to use')
    max_reservation_hours = models.IntegerField(
        default=168,
        validators=[MinValueValidator(1), MaxValueValidator(168)],
        help_text='Maximum hours per reservation (1-168)'
    )
    advance_booking_days = models.IntegerField(
        default=30,
        validators=[MinValueValidator(1), MaxValueValidator(365)],
        help_text='How many days in advance can this device be booked'
    )
    
    # System fields
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='created_devices'
    )
    
    class Meta:
        db_table = 'api_device'
        verbose_name = 'Device'
        verbose_name_plural = 'Devices'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'is_active']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['location', 'status']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.category.name})"
    
    def save(self, *args, **kwargs):
        """Ensure a unique serial number is generated when missing or blank.
        This prevents UNIQUE constraint errors caused by empty strings.
        """
        if not self.serial_number or not self.serial_number.strip():
            self.serial_number = f"SN-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)
    
    def is_available(self):
        """Check if device is currently available for reservation"""
        if not self.is_active or self.status != 'available':
            return False
        
        # Check if there's an active reservation
        now = timezone.now()
        active_reservations = self.reservations.filter(
            status='approved',
            start_time__lte=now,
            end_time__gte=now
        )
        return not active_reservations.exists()
    
    def get_current_reservation(self):
        """Get current active reservation if any"""
        now = timezone.now()
        return self.reservations.filter(
            status='approved',
            start_time__lte=now,
            end_time__gte=now
        ).first()
    
    def get_next_reservation(self):
        """Get next upcoming reservation"""
        now = timezone.now()
        return self.reservations.filter(
            status='approved',
            start_time__gt=now
        ).order_by('start_time').first()
    
    def get_availability_status(self):
        """Get detailed availability status"""
        if not self.is_active:
            return {'status': 'inactive', 'message': 'Device is inactive'}
        
        if self.status != 'available':
            return {'status': self.status, 'message': f'Device is {self.get_status_display().lower()}'}
        
        current_reservation = self.get_current_reservation()
        if current_reservation:
            return {
                'status': 'in_use',
                'message': f'In use until {current_reservation.end_time.strftime("%Y-%m-%d %H:%M")}',
                'reservation': current_reservation
            }
        
        return {'status': 'available', 'message': 'Available for reservation'}


class Accessory(models.Model):
    """Accessory model associated with a specific device and location."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    device = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        related_name='accessories',
        help_text='Device this accessory belongs to'
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name='accessories',
        help_text='Physical location of the accessory'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'api_accessory'
        verbose_name = 'Accessory'
        verbose_name_plural = 'Accessories'
        ordering = ['name']
        indexes = [
            models.Index(fields=['device', 'is_active']),
            models.Index(fields=['location', 'is_active']),
        ]

    def __str__(self):
        return self.name


class Computer(Device):
    """Proxy model representing computer-type devices for dedicated admin CRUD."""
    class Meta:
        proxy = True
        verbose_name = 'Computer'
        verbose_name_plural = 'Computers'

class Reservation(models.Model):
    """Enhanced Reservation model with approval workflow"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('no_show', 'No Show'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='reservations')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    
    # Time details
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(db_index=True)
    duration_hours = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        editable=False,
        help_text='Calculated duration in hours'
    )
    
    # Purpose and details
    purpose = models.TextField(help_text='Purpose of the reservation')
    notes = models.TextField(blank=True, help_text='Additional notes or requirements')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    
    # Status and approval
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', db_index=True)
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='approved_reservations',
        help_text='Staff member who approved/rejected this reservation'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, help_text='Reason for rejection')
    
    # Usage tracking
    actual_start_time = models.DateTimeField(null=True, blank=True)
    actual_end_time = models.DateTimeField(null=True, blank=True)
    usage_notes = models.TextField(blank=True, help_text='Notes about actual usage')
    
    # System fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_reservation'
        verbose_name = 'Reservation'
        verbose_name_plural = 'Reservations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['device', 'start_time', 'end_time']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'start_time']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_time__gt=models.F('start_time')),
                name='end_time_after_start_time'
            ),
        ]
    
    def __str__(self):
        return f"{self.user.get_display_name()} - {self.device.name} ({self.get_status_display()})"
    
    def save(self, *args, **kwargs):
        # Calculate duration
        if self.start_time and self.end_time:
            duration = self.end_time - self.start_time
            self.duration_hours = round(duration.total_seconds() / 3600, 2)
        super().save(*args, **kwargs)
    
    def can_be_cancelled(self):
        """Check if reservation can be cancelled by user"""
        if self.status not in ['pending', 'approved']:
            return False
        
        # Allow cancellation if reservation hasn't ended yet
        # Users can cancel even after start time, but not after end time
        return self.end_time > timezone.now()
    
    def can_be_modified(self):
        """Check if reservation can be modified by user"""
        if self.status != 'pending':
            return False
        
        # Can't modify if it starts within 2 hours
        return self.start_time > timezone.now() + timedelta(hours=2)
    
    def is_overdue(self):
        """Check if reservation is overdue (past end time but not completed)"""
        if self.status not in ['approved']:
            return False
        
        return timezone.now() > self.end_time


class DueReservation(Reservation):
    """Proxy model for overdue/return-due reservations for admin management."""
    class Meta:
        proxy = True
        verbose_name = 'Due Return'
        verbose_name_plural = 'Due Returns'

class Feedback(models.Model):
    """Enhanced Feedback model with categorization"""
    
    TYPE_CHOICES = [
        ('equipment_issue', 'Equipment Issue'),
        ('booking_problem', 'Booking Problem'),
        ('general_feedback', 'General Feedback'),
        ('technical_support', 'Technical Support'),
        ('feature_request', 'Feature Request'),
        ('complaint', 'Complaint'),
        ('compliment', 'Compliment'),
    ]
    
    # Removed PRIORITY_CHOICES - priority field will be removed
    
    # Simplified status - only read/unread
    # STATUS_CHOICES removed - using is_read boolean field instead
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(
        Device, 
        on_delete=models.CASCADE, 
        related_name='feedback',
        null=True, 
        blank=True,
        help_text='Related device (optional)'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedback')
    
    # Categorization
    feedback_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='general_feedback')
    
    # Simplified status system - only read/unread
    is_read = models.BooleanField(default=False, db_index=True, help_text='Whether the feedback has been read by staff')
    read_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='read_feedback',
        help_text='Staff member who marked as read'
    )
    read_at = models.DateTimeField(null=True, blank=True, help_text='When the feedback was marked as read')
    
    # Content
    subject = models.CharField(max_length=200, default='General Feedback', help_text='Brief subject line')
    message = models.TextField(help_text='Detailed feedback message')
    
    # Response
    response = models.TextField(blank=True, help_text='Staff response to feedback')
    responded_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='responded_feedback',
        help_text='Staff member who responded'
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    # Attachments
    attachment = models.FileField(upload_to='feedback/', blank=True, null=True)
    
    # System fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_feedback'
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedback'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['feedback_type', 'is_read']),
            models.Index(fields=['is_read', 'created_at']),
        ]
    
    def __str__(self):
        status = "Read" if self.is_read else "Unread"
        return f"{self.subject} - {self.user.get_display_name()} ({status})"
    
    def mark_as_read(self, user=None):
        """Mark feedback as read"""
        from django.utils import timezone
        self.is_read = True
        self.read_by = user
        self.read_at = timezone.now()
        self.save(update_fields=['is_read', 'read_by', 'read_at'])
    
    def mark_as_unread(self):
        """Mark feedback as unread"""
        self.is_read = False
        self.read_by = None
        self.read_at = None
        self.save(update_fields=['is_read', 'read_by', 'read_at'])
    
    def has_response(self):
        """Check if feedback has been responded to"""
        return bool(self.response and self.responded_by)

class Notification(models.Model):
    """Enhanced Notification model with categorization"""
    
    TYPE_CHOICES = [
        ('reservation_approved', 'Reservation Approved'),
        ('reservation_rejected', 'Reservation Rejected'),
        ('reservation_cancelled', 'Reservation Cancelled'),
        ('reservation_reminder', 'Reservation Reminder'),
        ('device_available', 'Device Available'),
        ('maintenance_scheduled', 'Maintenance Scheduled'),
        ('feedback_response', 'Feedback Response'),
        ('system_announcement', 'System Announcement'),
        ('account_update', 'Account Update'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    
    # Content
    notification_type = models.CharField(max_length=25, choices=TYPE_CHOICES, default='system_announcement')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    title = models.CharField(max_length=200, default='Notification')
    message = models.TextField()
    
    # Related objects
    related_reservation = models.ForeignKey(
        Reservation, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='notifications'
    )
    related_device = models.ForeignKey(
        Device, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='notifications'
    )
    related_feedback = models.ForeignKey(
        Feedback, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='notifications'
    )
    
    # Status
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)
    sms_sent = models.BooleanField(default=False)
    sms_sent_at = models.DateTimeField(null=True, blank=True)
    
    # System fields
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text='When notification expires')
    
    class Meta:
        db_table = 'api_notification'
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['notification_type', 'created_at']),
            models.Index(fields=['priority', 'is_read']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.user.get_display_name()}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])
    
    def is_expired(self):
        """Check if notification has expired"""
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at


class UserActivity(models.Model):
    """User activity tracking and audit logs"""
    
    ACTIVITY_CHOICES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('token_refresh', 'Token Refresh'),
        ('profile_update', 'Profile Update'),
        ('password_change', 'Password Change'),
        ('reservation_create', 'Reservation Created'),
        ('reservation_update', 'Reservation Updated'),
        ('reservation_cancel', 'Reservation Cancelled'),
        ('feedback_submit', 'Feedback Submitted'),
        ('device_view', 'Device Viewed'),
        ('api_access', 'API Access'),
        ('admin_action', 'Admin Action'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    
    # Activity details
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_CHOICES, db_index=True)
    description = models.CharField(max_length=255, blank=True, help_text='Brief description of the activity')
    
    # Technical details
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, help_text='Browser/client user agent')
    session_key = models.CharField(max_length=40, blank=True, help_text='Django session key')
    
    # Additional data (JSON field for flexibility)
    details = models.JSONField(
        default=dict, 
        blank=True,
        help_text='Additional activity details as JSON'
    )
    
    # Related objects
    related_reservation = models.ForeignKey(
        Reservation, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='activities'
    )
    related_device = models.ForeignKey(
        Device, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='activities'
    )
    related_feedback = models.ForeignKey(
        Feedback, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='activities'
    )
    
    # System fields
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'api_user_activity'
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['activity_type', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['ip_address', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.get_display_name()} - {self.get_activity_type_display()} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
    
    def get_activity_summary(self):
        """Get a human-readable summary of the activity"""
        base = f"{self.get_activity_type_display()}"
        if self.description:
            base += f": {self.description}"
        return base


class AuditLog(models.Model):
    """Model for storing audit logs"""
    
    ACTION_CHOICES = [
        # User actions
        ('user_login', 'User Login'),
        ('user_logout', 'User Logout'),
        ('user_register', 'User Registration'),
        ('user_profile_update', 'User Profile Update'),
        ('password_change', 'Password Change'),
        ('password_reset', 'Password Reset'),
        
        # Device actions
        ('device_create', 'Device Created'),
        ('device_update', 'Device Updated'),
        ('device_delete', 'Device Deleted'),
        ('device_view', 'Device Viewed'),
        
        # Reservation actions
        ('reservation_create', 'Reservation Created'),
        ('reservation_update', 'Reservation Updated'),
        ('reservation_cancel', 'Reservation Cancelled'),
        ('reservation_approve', 'Reservation Approved'),
        ('reservation_reject', 'Reservation Rejected'),
        ('reservation_complete', 'Reservation Completed'),
        
        # Feedback actions
        ('feedback_submit', 'Feedback Submitted'),
        ('feedback_respond', 'Feedback Response'),
        ('feedback_update', 'Feedback Updated'),
        ('feedback_delete', 'Feedback Deleted'),
        
        # Admin actions
        ('admin_login', 'Admin Login'),
        ('admin_user_create', 'Admin Created User'),
        ('admin_user_update', 'Admin Updated User'),
        ('admin_user_delete', 'Admin Deleted User'),
        ('admin_permission_change', 'Admin Changed Permissions'),
        ('admin_system_config', 'Admin System Configuration'),
        
        # Security events
        ('security_failed_login', 'Failed Login Attempt'),
        ('security_suspicious_activity', 'Suspicious Activity'),
        ('security_rate_limit', 'Rate Limit Exceeded'),
        ('security_permission_denied', 'Permission Denied'),
        ('security_data_breach_attempt', 'Data Breach Attempt'),
        
        # System events
        ('system_startup', 'System Startup'),
        ('system_shutdown', 'System Shutdown'),
        ('system_error', 'System Error'),
        ('system_maintenance', 'System Maintenance'),
    ]
    
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    # Basic information
    id = models.AutoField(primary_key=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES, db_index=True)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='medium', db_index=True)
    
    # User information
    user = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='audit_logs'
    )
    user_email = models.EmailField(blank=True, help_text='Email at time of action')
    user_role = models.CharField(max_length=50, blank=True, help_text='User role at time of action')
    
    # Request information
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    user_agent = models.TextField(blank=True)
    session_key = models.CharField(max_length=40, blank=True)
    
    # Action details
    description = models.TextField(help_text='Human-readable description of the action')
    
    # Related object (generic foreign key)
    content_type = models.ForeignKey(ContentType, on_delete=models.SET_NULL, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Additional data
    old_values = models.JSONField(default=dict, blank=True, help_text='Previous values before change')
    new_values = models.JSONField(default=dict, blank=True, help_text='New values after change')
    metadata = models.JSONField(default=dict, blank=True, help_text='Additional metadata')
    
    # Status
    success = models.BooleanField(default=True, help_text='Whether the action was successful')
    error_message = models.TextField(blank=True, help_text='Error message if action failed')
    
    class Meta:
        db_table = 'api_audit_log'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp', 'action']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
            models.Index(fields=['severity', 'timestamp']),
            models.Index(fields=['action', 'success']),
        ]
    
    def __str__(self):
        user_str = self.user.get_display_name() if self.user else 'Anonymous'
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} - {user_str} - {self.get_action_display()}"
    
    def get_action_summary(self):
        """Get a summary of the action"""
        summary = self.get_action_display()
        if self.content_object:
            summary += f" ({self.content_object})"
        return summary


class Venue(models.Model):
    """Simple venue model for lab center locations"""
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text='Venue name (e.g., Venue 1, Venue 2)')
    number = models.IntegerField(help_text='Venue number (1, 2, 3, etc.)')
    description = models.TextField(blank=True, help_text='Brief description of the venue')
    
    # Location relationship
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='venues',
        help_text='Lab location where this venue is located'
    )
    
    # Status management
    is_active = models.BooleanField(default=True, help_text='Whether the venue is available for booking')
    capacity = models.IntegerField(default=1, help_text='Maximum number of concurrent reservations')
    # Image for venue (displayed on selection)
    image = models.ImageField(upload_to='venues/', null=True, blank=True)
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_venues'
    )
    
    class Meta:
        db_table = 'api_venue'
        verbose_name = 'Venue'
        verbose_name_plural = 'Venues'
        ordering = ['location', 'number']
        unique_together = ['location', 'number']
        indexes = [
            models.Index(fields=['location', 'is_active']),
            models.Index(fields=['number', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.location.name})"
    
    def is_available_at_time(self, start_time, end_time):
        """Check if venue is available during the specified time period"""
        if not self.is_active:
            return False
        # Conflict if any approved reservation overlaps requested window
        conflicts = self.enhanced_reservations.filter(
            reservation__status='approved',
            reservation__start_time__lt=end_time,
            reservation__end_time__gt=start_time
        ).count()
        return conflicts < self.capacity
    
    def get_current_reservations(self):
        """Get current active reservations for this venue"""
        now = timezone.now()
        return self.enhanced_reservations.filter(
            reservation__status='approved',
            reservation__start_time__lte=now,
            reservation__end_time__gte=now
        )
    
    def get_usage_percentage(self):
        """Get current usage percentage"""
        current_reservations = self.get_current_reservations().count()
        return (current_reservations / self.capacity) * 100 if self.capacity > 0 else 0


class EnhancedReservation(models.Model):
    """Enhanced reservation model extending the basic Reservation with venue and workflow support"""
    
    WORKFLOW_STATUS_CHOICES = [
        ('device_selected', 'Device Selected'),
        ('info_filled', 'Information Filled'),
        ('venue_selected', 'Venue Selected'),
        ('location_confirmed', 'Location Confirmed'),
        ('pending_approval', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name='enhanced_details'
    )
    
    # Venue information
    venue = models.ForeignKey(
        Venue,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='enhanced_reservations',
        help_text='Selected venue for this reservation'
    )
    
    # Workflow status
    workflow_status = models.CharField(
        max_length=20,
        choices=WORKFLOW_STATUS_CHOICES,
        default='device_selected',
        help_text='Current step in the reservation workflow'
    )
    
    # Time restriction validation
    created_within_24h = models.BooleanField(
        default=True,
        help_text='Whether this reservation was created within 24-hour limit'
    )
    
    # Approval process
    approval_notes = models.TextField(
        blank=True,
        help_text='Additional notes from the approval process'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_enhanced_reservations',
        help_text='Staff member who approved this reservation'
    )
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_enhanced_reservation'
        verbose_name = 'Enhanced Reservation'
        verbose_name_plural = 'Enhanced Reservations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workflow_status', 'created_at']),
            models.Index(fields=['venue', 'workflow_status']),
            models.Index(fields=['approved_by', 'approved_at']),
        ]
    
    def __str__(self):
        return f"Enhanced: {self.reservation}"
    
    def save(self, *args, **kwargs):
        """Override save to validate 24-hour limit"""
        # Check if this is a new object by looking at the _state
        if self._state.adding:  # New reservation
            now = timezone.now()
            max_advance_time = now + timedelta(hours=24)
            
            if self.reservation.start_time > max_advance_time:
                self.created_within_24h = False
            else:
                self.created_within_24h = True
        
        super().save(*args, **kwargs)
    
    def can_select_venue(self):
        """Check if venue selection is allowed for this reservation"""
        return self.workflow_status in ['device_selected', 'info_filled']
    
    def can_confirm_location(self):
        """Check if location confirmation is allowed"""
        return self.workflow_status == 'venue_selected' and self.venue is not None
    
    def advance_workflow(self, new_status):
        """Advance the workflow to the next status"""
        valid_transitions = {
            'device_selected': ['info_filled'],
            'info_filled': ['venue_selected', 'pending_approval'],  # Skip venue if not needed
            'venue_selected': ['location_confirmed'],
            'location_confirmed': ['pending_approval'],
            'pending_approval': ['approved', 'rejected'],
            'approved': ['completed'],
            'rejected': [],  # Terminal state
            'completed': [],  # Terminal state
        }
        
        if new_status in valid_transitions.get(self.workflow_status, []):
            self.workflow_status = new_status
            self.save()
            return True
        return False
    
    def requires_venue(self):
        """Check if this reservation requires venue selection"""
        # For now, assume all reservations require venue selection
        # This can be enhanced based on device type or other criteria
        return True
    
    def get_workflow_progress(self):
        """Get workflow progress as percentage"""
        status_order = [
            'device_selected',
            'info_filled', 
            'venue_selected',
            'location_confirmed',
            'pending_approval',
            'approved',
            'completed'
        ]
        
        try:
            current_index = status_order.index(self.workflow_status)
            return (current_index / (len(status_order) - 1)) * 100
        except ValueError:
            return 0


class ComputerRental(models.Model):
    """Computer rental model for managing computer equipment rentals"""
    
    RENTAL_STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('active', 'Active Rental'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]
    
    DELIVERY_METHOD_CHOICES = [
        ('pickup', 'Self Pickup'),
        ('delivery', 'Delivery'),
    ]
    
    COMPUTER_TYPE_CHOICES = [
        ('laptop_basic', 'Basic Laptop'),
        ('laptop_advanced', 'Advanced Laptop'),
        ('desktop_basic', 'Basic Desktop'),
        ('desktop_workstation', 'Workstation Desktop'),
        ('tablet', 'Tablet'),
        ('chromebook', 'Chromebook'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='computer_rentals'
    )
    
    # Computer information
    computer_type = models.CharField(
        max_length=50,
        choices=COMPUTER_TYPE_CHOICES,
        help_text='Type of computer being rented'
    )
    specifications = models.JSONField(
        default=dict,
        blank=True,
        help_text='Computer specifications as JSON (RAM, CPU, GPU, etc.)'
    )
    
    # Accessories - Many-to-Many relationship
    accessories = models.ManyToManyField(
        Accessory,
        blank=True,
        related_name='computer_rentals',
        help_text='Accessories included with this computer rental'
    )
    
    # Rental period
    start_date = models.DateTimeField(help_text='Rental start date and time')
    end_date = models.DateTimeField(help_text='Rental end date and time')
    actual_return_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Actual return date and time'
    )
    
    # Rental details
    purpose = models.TextField(help_text='Purpose for renting the computer')
    delivery_method = models.CharField(
        max_length=20,
        choices=DELIVERY_METHOD_CHOICES,
        default='pickup',
        help_text='How the computer will be delivered'
    )
    delivery_address = models.TextField(
        blank=True,
        help_text='Delivery address (required if delivery method is delivery)'
    )
    
    # Cost information
    daily_rate = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text='Daily rental rate'
    )
    total_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Total rental cost'
    )
    deposit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Security deposit amount'
    )
    
    # Status management
    status = models.CharField(
        max_length=20,
        choices=RENTAL_STATUS_CHOICES,
        default='pending'
    )
    
    # Notes and tracking
    admin_notes = models.TextField(
        blank=True,
        help_text='Internal notes for administrators'
    )
    user_notes = models.TextField(
        blank=True,
        help_text='Additional notes from the user'
    )
    
    # Approval information
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_computer_rentals',
        help_text='Staff member who approved this rental'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Return information
    return_method = models.CharField(
        max_length=20,
        choices=[
            ('pickup', 'Drop off at pickup location'),
            ('delivery', 'Schedule collection'),
        ],
        blank=True,
        help_text='Method used to return the equipment'
    )
    pickup_location = models.CharField(
        max_length=100,
        blank=True,
        help_text='Location where equipment was dropped off'
    )
    return_address = models.TextField(
        blank=True,
        help_text='Address where equipment was collected from'
    )
    condition = models.CharField(
        max_length=20,
        choices=[
            ('excellent', 'Excellent - No issues'),
            ('good', 'Good - Minor wear'),
            ('fair', 'Fair - Some wear but functional'),
            ('damaged', 'Damaged - Requires repair'),
        ],
        blank=True,
        help_text='Condition of equipment upon return'
    )
    damage_description = models.TextField(
        blank=True,
        help_text='Description of any damage to the equipment'
    )
    return_notes = models.TextField(
        blank=True,
        help_text='Additional notes about the return'
    )
    accessories_included = models.JSONField(
        default=list,
        blank=True,
        help_text='List of accessories returned with the equipment'
    )
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_computer_rental'
        verbose_name = 'Computer Reservation'
        verbose_name_plural = 'Computer Reservations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'start_date']),
            models.Index(fields=['computer_type', 'status']),
            models.Index(fields=['approved_by', 'approved_at']),
        ]
    
    def __str__(self):
        return f"{self.user.get_display_name()} - {self.get_computer_type_display()} ({self.get_status_display()})"
    
    def save(self, *args, **kwargs):
        """Override save to calculate total cost"""
        if self.start_date and self.end_date and self.daily_rate:
            duration = self.end_date - self.start_date
            rental_days = max(1, duration.days)  # Minimum 1 day
            self.total_cost = self.daily_rate * rental_days
        
        super().save(*args, **kwargs)
    
    def get_rental_duration_days(self):
        """Get rental duration in days"""
        if self.start_date and self.end_date:
            duration = self.end_date - self.start_date
            return max(1, duration.days)
        return 0
    
    def is_overdue(self):
        """Check if rental is overdue"""
        if self.status == 'active' and self.end_date:
            return timezone.now() > self.end_date
        return False
    
    def can_be_returned(self):
        """Check if rental can be returned"""
        return self.status in ['approved', 'active']
    
    def can_be_cancelled(self):
        """Check if rental can be cancelled"""
        return self.status in ['pending', 'approved'] and self.start_date > timezone.now()
    
    def get_days_until_due(self):
        """Get number of days until rental is due"""
        if self.end_date:
            delta = self.end_date - timezone.now()
            return delta.days
        return None
    
    def calculate_late_fee(self, daily_late_rate=None):
        """Calculate late fee if overdue"""
        if not self.is_overdue():
            return Decimal('0')
        
        if daily_late_rate is None:
            daily_late_rate = self.daily_rate * Decimal('0.1')  # 10% of daily rate as late fee
        
        overdue_days = (timezone.now() - self.end_date).days
        return daily_late_rate * overdue_days


class BusinessTimeRule(models.Model):
    """Business time rules for managing working hours, holidays, and special time restrictions"""
    
    RULE_TYPE_CHOICES = [
        ('working_hours', 'Working Hours'),
        ('holiday', 'Holiday'),
        ('special_hours', 'Special Hours'),
        ('maintenance_window', 'Maintenance Window'),
        ('blackout_period', 'Blackout Period'),
    ]
    
    PRIORITY_CHOICES = [
        (1, 'Highest'),
        (2, 'High'),
        (3, 'Normal'),
        (4, 'Low'),
        (5, 'Lowest'),
    ]
    
    WEEKDAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text='Name of the time rule')
    description = models.TextField(blank=True, help_text='Description of the time rule')
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE_CHOICES, default='working_hours')
    priority = models.IntegerField(choices=PRIORITY_CHOICES, default=3, help_text='Rule priority (1=highest, 5=lowest)')
    
    # Time configuration
    start_date = models.DateField(null=True, blank=True, help_text='Start date for the rule (leave blank for recurring rules)')
    end_date = models.DateField(null=True, blank=True, help_text='End date for the rule (leave blank for recurring rules)')
    start_time = models.TimeField(null=True, blank=True, help_text='Start time of day')
    end_time = models.TimeField(null=True, blank=True, help_text='End time of day')
    
    # Recurring rules
    is_recurring = models.BooleanField(default=False, help_text='Whether this rule repeats')
    weekdays = models.JSONField(
        default=list,
        blank=True,
        help_text='List of weekdays (0=Monday, 6=Sunday) for recurring rules'
    )
    
    # Scope - what this rule applies to
    applies_to_all_devices = models.BooleanField(default=True, help_text='Apply to all devices')
    device_categories = models.ManyToManyField(
        DeviceCategory,
        blank=True,
        related_name='time_rules',
        help_text='Device categories this rule applies to'
    )
    devices = models.ManyToManyField(
        Device,
        blank=True,
        related_name='time_rules',
        help_text='Specific devices this rule applies to'
    )
    
    applies_to_all_venues = models.BooleanField(default=True, help_text='Apply to all venues')
    venues = models.ManyToManyField(
        'Venue',
        blank=True,
        related_name='time_rules',
        help_text='Specific venues this rule applies to'
    )
    
    # Rule behavior
    allows_reservations = models.BooleanField(default=True, help_text='Whether reservations are allowed during this time')
    max_reservation_hours = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(168)],
        help_text='Maximum reservation hours during this time period'
    )
    requires_approval = models.BooleanField(default=False, help_text='Whether reservations require special approval')
    
    # Status
    is_active = models.BooleanField(default=True, help_text='Whether this rule is currently active')
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_time_rules'
    )
    
    class Meta:
        db_table = 'api_business_time_rule'
        verbose_name = 'Business Time Rule'
        verbose_name_plural = 'Business Time Rules'
        ordering = ['priority', '-created_at']
        indexes = [
            models.Index(fields=['rule_type', 'is_active']),
            models.Index(fields=['priority', 'is_active']),
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['is_recurring', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_rule_type_display()})"
    
    def is_applicable_on_date(self, date):
        """Check if this rule applies on a specific date"""
        if not self.is_active:
            return False
        
        # Check date range for non-recurring rules
        if not self.is_recurring:
            if self.start_date and date < self.start_date:
                return False
            if self.end_date and date > self.end_date:
                return False
            return True
        
        # Check weekday for recurring rules
        if self.is_recurring and self.weekdays:
            return date.weekday() in self.weekdays
        
        return True
    
    def is_applicable_at_time(self, time):
        """Check if this rule applies at a specific time of day"""
        if not self.start_time or not self.end_time:
            return True
        
        # Handle overnight time ranges (e.g., 22:00 to 06:00)
        if self.start_time <= self.end_time:
            return self.start_time <= time <= self.end_time
        else:
            return time >= self.start_time or time <= self.end_time
    
    def is_applicable_for_device(self, device):
        """Check if this rule applies to a specific device"""
        if self.applies_to_all_devices:
            return True
        
        if self.devices.filter(id=device.id).exists():
            return True
        
        if self.device_categories.filter(id=device.category.id).exists():
            return True
        
        return False
    
    def is_applicable_for_venue(self, venue):
        """Check if this rule applies to a specific venue"""
        if self.applies_to_all_venues:
            return True
        
        return self.venues.filter(id=venue.id).exists()
    
    def get_effective_max_hours(self):
        """Get the effective maximum reservation hours"""
        return self.max_reservation_hours or 24


class TimeRuleException(models.Model):
    """Exceptions to business time rules for specific dates or situations"""
    
    EXCEPTION_TYPE_CHOICES = [
        ('override', 'Override Rule'),
        ('extend_hours', 'Extend Hours'),
        ('special_access', 'Special Access'),
        ('emergency', 'Emergency Access'),
    ]
    
    # Basic information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text='Name of the exception')
    description = models.TextField(blank=True, help_text='Description of the exception')
    exception_type = models.CharField(max_length=20, choices=EXCEPTION_TYPE_CHOICES, default='override')
    
    # Time configuration
    start_datetime = models.DateTimeField(help_text='Start date and time for the exception')
    end_datetime = models.DateTimeField(help_text='End date and time for the exception')
    
    # Related rule
    overrides_rule = models.ForeignKey(
        BusinessTimeRule,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='exceptions',
        help_text='The rule this exception overrides'
    )
    
    # Exception behavior
    allows_reservations = models.BooleanField(default=True, help_text='Whether reservations are allowed during this exception')
    max_reservation_hours = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(168)],
        help_text='Maximum reservation hours during this exception'
    )
    requires_approval = models.BooleanField(default=False, help_text='Whether reservations require special approval')
    
    # Approval
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_time_exceptions'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True, help_text='Whether this exception is currently active')
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_time_exceptions'
    )
    
    class Meta:
        db_table = 'api_time_rule_exception'
        verbose_name = 'Time Rule Exception'
        verbose_name_plural = 'Time Rule Exceptions'
        ordering = ['-start_datetime']
        indexes = [
            models.Index(fields=['start_datetime', 'end_datetime']),
            models.Index(fields=['exception_type', 'is_active']),
            models.Index(fields=['overrides_rule', 'is_active']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_datetime__gt=models.F('start_datetime')),
                name='exception_end_after_start'
            ),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.start_datetime.strftime('%Y-%m-%d %H:%M')} - {self.end_datetime.strftime('%Y-%m-%d %H:%M')})"
    
    def is_active_at_datetime(self, datetime_obj):
        """Check if this exception is active at a specific datetime"""
        if not self.is_active:
            return False
        
        return self.start_datetime <= datetime_obj <= self.end_datetime
    
    def get_effective_max_hours(self):
        """Get the effective maximum reservation hours"""
        return self.max_reservation_hours or 24


class SystemConfig(models.Model):
    """System-wide configuration flags (singleton)."""
    id = models.AutoField(primary_key=True)
    auto_approve_enabled = models.BooleanField(
        default=False,
        help_text='When enabled, new reservations and computer rentals are auto-approved.'
    )
    auto_return_enabled = models.BooleanField(
        default=False,
        help_text='When enabled, devices are automatically returned when reservations expire.'
    )
    auto_return_grace_period = models.IntegerField(
        default=30,
        validators=[MinValueValidator(0), MaxValueValidator(1440)],
        help_text='Grace period in minutes after expiration before auto-return (0-1440 minutes, default: 30)'
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'api_system_config'
        verbose_name = 'System Configuration'
        verbose_name_plural = 'System Configuration'

    def __str__(self):
        return f"SystemConfig(auto_approve={self.auto_approve_enabled}, auto_return={self.auto_return_enabled})"

    @classmethod
    def get_config(cls):
        """Get the singleton config instance, creating a default one if absent."""
        obj = cls.objects.first()
        if not obj:
            obj = cls.objects.create(auto_approve_enabled=False)
        return obj