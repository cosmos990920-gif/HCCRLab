#!/usr/bin/env python
"""
Test scenario fixtures for Robot Warehouse Management System
Creates specific test scenarios for different testing needs.
"""

import os
import sys
import django
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from api.models import (
    DeviceCategory, Location, Device, Reservation, 
    Feedback, Notification, UserActivity, AuditLog
)
from .base_fixtures import BaseFixtures

User = get_user_model()

class TestScenarios:
    """Creates specific test scenarios for different testing needs"""
    
    def __init__(self):
        self.base_fixtures = BaseFixtures()
        self.base_data = None
        
    def setup_base_data(self):
        """Setup base data if not already created"""
        if not self.base_data:
            self.base_data = self.base_fixtures.create_all()
        return self.base_data
        
    def scenario_reservation_conflicts(self):
        """Create scenario for testing reservation conflicts"""
        print("📅 Creating reservation conflict scenario...")
        
        base_data = self.setup_base_data()
        device = list(base_data['devices'].values())[0]  # Get first device
        student1 = base_data['users']['student1']
        student2 = base_data['users']['student2']
        
        # Create overlapping reservations
        now = timezone.now()
        
        # First reservation
        reservation1 = Reservation.objects.create(
            device=device,
            user=student1,
            start_time=now + timedelta(days=1, hours=10),
            end_time=now + timedelta(days=1, hours=12),
            purpose='Testing reservation conflicts - First reservation',
            status='approved',
            approved_by=base_data['users']['admin'],
            approved_at=now
        )
        
        # Conflicting reservation (should be rejected)
        reservation2 = Reservation.objects.create(
            device=device,
            user=student2,
            start_time=now + timedelta(days=1, hours=11),
            end_time=now + timedelta(days=1, hours=13),
            purpose='Testing reservation conflicts - Conflicting reservation',
            status='pending'
        )
        
        print("✅ Created reservation conflict scenario")
        return [reservation1, reservation2]
        
    def scenario_device_maintenance(self):
        """Create scenario for device maintenance testing"""
        print("🔧 Creating device maintenance scenario...")
        
        base_data = self.setup_base_data()
        device = list(base_data['devices'].values())[1]  # Get second device
        admin = base_data['users']['admin']
        
        # Set device to maintenance
        device.status = 'maintenance'
        device.maintenance_notes = 'Scheduled maintenance for battery replacement'
        device.maintenance_scheduled_date = timezone.now() + timedelta(days=2)
        device.save()
        
        # Create maintenance notification
        notification = Notification.objects.create(
            user=admin,
            title='Device Maintenance Scheduled',
            message=f'{device.name} is scheduled for maintenance on {device.maintenance_scheduled_date.strftime("%Y-%m-%d")}',
            notification_type='maintenance_scheduled',
            priority='high',
            is_read=False
        )
        
        print("✅ Created device maintenance scenario")
        return device, notification
        
    def scenario_feedback_workflow(self):
        """Create scenario for testing feedback workflow"""
        print("💬 Creating feedback workflow scenario...")
        
        base_data = self.setup_base_data()
        student = base_data['users']['student1']
        admin = base_data['users']['admin']
        
        # Create feedback with different statuses
        feedback_items = []
        
        # Open feedback
        feedback1 = Feedback.objects.create(
            user=student,
            feedback_type='equipment_issue',
            subject='Device not working properly',
            message='The TurtleBot3 seems to have a navigation issue. It keeps turning in circles.',
            priority='high',
            status='open'
        )
        feedback_items.append(feedback1)
        
        # In progress feedback
        feedback2 = Feedback.objects.create(
            user=student,
            feedback_type='feature_request',
            subject='Need more sensors',
            message='Would be great to have more temperature sensors available.',
            priority='normal',
            status='in_progress',
            admin_response='We are reviewing your request and will update our inventory accordingly.',
            responded_by=admin,
            responded_at=timezone.now() - timedelta(hours=2)
        )
        feedback_items.append(feedback2)
        
        # Resolved feedback
        feedback3 = Feedback.objects.create(
            user=student,
            feedback_type='technical_support',
            subject='Help with Arduino setup',
            message='I need help setting up the Arduino IDE with the library.',
            priority='low',
            status='resolved',
            admin_response='Please refer to the setup guide in our documentation. The link has been sent to your email.',
            responded_by=admin,
            responded_at=timezone.now() - timedelta(days=1),
            resolved_at=timezone.now() - timedelta(hours=12)
        )
        feedback_items.append(feedback3)
        
        print("✅ Created feedback workflow scenario")
        return feedback_items
        
    def scenario_user_activity_tracking(self):
        """Create scenario for testing user activity tracking"""
        print("📊 Creating user activity tracking scenario...")
        
        base_data = self.setup_base_data()
        student = base_data['users']['student1']
        device = list(base_data['devices'].values())[0]
        
        # Create various user activities
        activities = []
        now = timezone.now()
        
        activity_data = [
            {
                'activity_type': 'login',
                'description': 'User logged in successfully',
                'timestamp': now - timedelta(hours=3)
            },
            {
                'activity_type': 'device_view',
                'description': f'Viewed device details: {device.name}',
                'timestamp': now - timedelta(hours=2, minutes=45)
            },
            {
                'activity_type': 'reservation_create',
                'description': f'Created reservation for {device.name}',
                'timestamp': now - timedelta(hours=2, minutes=30)
            },
            {
                'activity_type': 'profile_update',
                'description': 'Updated profile information',
                'timestamp': now - timedelta(hours=1)
            },
            {
                'activity_type': 'logout',
                'description': 'User logged out',
                'timestamp': now - timedelta(minutes=30)
            }
        ]
        
        for activity_info in activity_data:
            activity = UserActivity.objects.create(
                user=student,
                activity_type=activity_info['activity_type'],
                description=activity_info['description'],
                ip_address='192.168.1.100',
                user_agent='Mozilla/5.0 (Test Browser)',
                created_at=activity_info['timestamp']
            )
            activities.append(activity)
            
        print("✅ Created user activity tracking scenario")
        return activities
        
    def scenario_notification_system(self):
        """Create scenario for testing notification system"""
        print("🔔 Creating notification system scenario...")
        
        base_data = self.setup_base_data()
        student = base_data['users']['student1']
        
        # Create notifications with different types and priorities
        notifications = []
        now = timezone.now()
        
        notification_data = [
            {
                'title': 'Reservation Approved',
                'message': 'Your reservation for TurtleBot3 has been approved.',
                'notification_type': 'reservation_approved',
                'priority': 'normal',
                'is_read': False,
                'created_at': now - timedelta(hours=1)
            },
            {
                'title': 'Reservation Reminder',
                'message': 'Your reservation starts in 1 hour. Please arrive on time.',
                'notification_type': 'reservation_reminder',
                'priority': 'high',
                'is_read': False,
                'created_at': now - timedelta(minutes=30)
            },
            {
                'title': 'System Maintenance',
                'message': 'System will be under maintenance tonight from 2 AM to 4 AM.',
                'notification_type': 'system_announcement',
                'priority': 'low',
                'is_read': True,
                'created_at': now - timedelta(days=1),
                'read_at': now - timedelta(hours=12)
            },
            {
                'title': 'New Equipment Available',
                'message': 'New Raspberry Pi 4 units are now available for reservation.',
                'notification_type': 'device_available',
                'priority': 'normal',
                'is_read': False,
                'created_at': now - timedelta(hours=6)
            }
        ]
        
        for notif_data in notification_data:
            notification = Notification.objects.create(
                user=student,
                **notif_data
            )
            notifications.append(notification)
            
        print("✅ Created notification system scenario")
        return notifications
        
    def scenario_audit_logging(self):
        """Create scenario for testing audit logging"""
        print("📋 Creating audit logging scenario...")
        
        base_data = self.setup_base_data()
        admin = base_data['users']['admin']
        student = base_data['users']['student1']
        device = list(base_data['devices'].values())[0]
        
        # Create audit log entries
        audit_logs = []
        now = timezone.now()
        
        audit_data = [
            {
                'user': admin,
                'action': 'device_create',
                'description': f'Created new device: {device.name}',
                'object_type': 'Device',
                'object_id': device.id,
                'timestamp': now - timedelta(days=7)
            },
            {
                'user': admin,
                'action': 'user_permission_change',
                'description': f'Changed permissions for user: {student.username}',
                'object_type': 'User',
                'object_id': student.id,
                'timestamp': now - timedelta(days=3)
            },
            {
                'user': student,
                'action': 'reservation_create',
                'description': f'Created reservation for device: {device.name}',
                'object_type': 'Reservation',
                'object_id': 1,  # Placeholder ID
                'timestamp': now - timedelta(hours=2)
            },
            {
                'user': admin,
                'action': 'system_backup',
                'description': 'Performed system backup',
                'object_type': 'System',
                'object_id': None,
                'timestamp': now - timedelta(days=1)
            }
        ]
        
        for audit_info in audit_data:
            audit_log = AuditLog.objects.create(
                user=audit_info['user'],
                action=audit_info['action'],
                description=audit_info['description'],
                object_type=audit_info['object_type'],
                object_id=audit_info['object_id'],
                ip_address='192.168.1.100',
                user_agent='Mozilla/5.0 (Admin Browser)',
                created_at=audit_info['timestamp']
            )
            audit_logs.append(audit_log)
            
        print("✅ Created audit logging scenario")
        return audit_logs
        
    def create_all_scenarios(self):
        """Create all test scenarios"""
        print("🎭 Creating all test scenarios...")
        
        scenarios = {
            'reservation_conflicts': self.scenario_reservation_conflicts(),
            'device_maintenance': self.scenario_device_maintenance(),
            'feedback_workflow': self.scenario_feedback_workflow(),
            'user_activity_tracking': self.scenario_user_activity_tracking(),
            'notification_system': self.scenario_notification_system(),
            'audit_logging': self.scenario_audit_logging()
        }
        
        print("✅ All test scenarios created successfully!")
        return scenarios

if __name__ == '__main__':
    scenarios = TestScenarios()
    scenarios.create_all_scenarios()