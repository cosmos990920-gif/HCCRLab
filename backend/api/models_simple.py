"""
Simplified models for Robot Warehouse Management System
大学实验室设备管理系统 - 简化版模型
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.utils import timezone
import uuid


class User(AbstractUser):
    """简化的用户模型"""
    
    USER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('admin', 'Administrator'),
    ]
    
    # 基本信息
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='student')
    department = models.CharField(max_length=100, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'api_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class DeviceCategory(models.Model):
    """设备分类"""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='device', help_text='Icon name for UI')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'api_devicecategory'
        verbose_name = 'Device Category'
        verbose_name_plural = 'Device Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Location(models.Model):
    """设备存放位置"""
    
    name = models.CharField(max_length=100, unique=True)
    building = models.CharField(max_length=100)
    room = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'api_location'
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'
        ordering = ['building', 'room']
    
    def __str__(self):
        return f"{self.name} ({self.building} - {self.room})"


class Device(models.Model):
    """设备"""
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('in_use', 'In Use'),
        ('maintenance', 'Under Maintenance'),
        ('retired', 'Retired'),
    ]
    
    CONDITION_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ]
    
    # 基本信息
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    serial_number = models.CharField(max_length=100, unique=True)
    
    # 分类和位置
    category = models.ForeignKey(DeviceCategory, on_delete=models.PROTECT, related_name='devices')
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name='devices')
    
    # 状态
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    
    # 图片
    image = models.ImageField(upload_to='devices/', blank=True, null=True)
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_device'
        verbose_name = 'Device'
        verbose_name_plural = 'Devices'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.serial_number})"
    
    @property
    def is_available(self):
        """检查设备是否可用"""
        return self.status == 'available'


class Reservation(models.Model):
    """预约"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # 基本信息
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='reservations')
    
    # 时间
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
    # 状态
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # 详情
    purpose = models.TextField(help_text='Purpose of reservation')
    notes = models.TextField(blank=True, help_text='Additional notes')
    
    # 审批
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='approved_reservations'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_reservation'
        verbose_name = 'Reservation'
        verbose_name_plural = 'Reservations'
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_time__gt=models.F('start_time')),
                name='end_time_after_start_time'
            )
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.device.name} ({self.get_status_display()})"
    
    @property
    def duration_hours(self):
        """计算预约时长（小时）"""
        if self.start_time and self.end_time:
            delta = self.end_time - self.start_time
            return delta.total_seconds() / 3600
        return 0
    
    def is_active(self):
        """检查预约是否在进行中"""
        now = timezone.now()
        return (
            self.status == 'approved' and
            self.start_time <= now <= self.end_time
        )
    
    def is_upcoming(self):
        """检查是否是即将到来的预约"""
        return (
            self.status == 'approved' and
            self.start_time > timezone.now()
        )


class Feedback(models.Model):
    """反馈"""
    
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    # 基本信息
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    device = models.ForeignKey(
        Device, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='feedbacks'
    )
    
    # 内容
    subject = models.CharField(max_length=200)
    message = models.TextField()
    
    # 状态
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    
    # 回复
    response = models.TextField(blank=True)
    responded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='responded_feedbacks'
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'api_feedback'
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject} - {self.user.username}"
    
    @property
    def is_resolved(self):
        """检查是否已解决"""
        return self.status in ['resolved', 'closed']
