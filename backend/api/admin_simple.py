"""
Simplified admin configuration
"""
from django.contrib import admin
from .models import User, DeviceCategory, Location, Device, Reservation, Feedback


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'user_type', 'is_staff', 'is_active', 'created_at']
    list_filter = ['user_type', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-created_at']


@admin.register(DeviceCategory)
class DeviceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['name', 'building', 'room', 'is_active']
    list_filter = ['building', 'is_active']
    search_fields = ['name', 'building', 'room']


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['name', 'serial_number', 'category', 'location', 'status', 'condition']
    list_filter = ['status', 'condition', 'category', 'location']
    search_fields = ['name', 'serial_number', 'description']
    ordering = ['name']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['user', 'device', 'start_time', 'end_time', 'status', 'created_at']
    list_filter = ['status', 'start_time']
    search_fields = ['user__username', 'device__name', 'purpose']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'device', 'approved_by']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'device', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['subject', 'message', 'user__username']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'device', 'responded_by']
