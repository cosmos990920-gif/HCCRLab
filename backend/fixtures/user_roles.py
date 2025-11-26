#!/usr/bin/env python
"""
User roles and permissions fixtures for Robot Warehouse Management System
Creates users with different roles and permission levels for testing.
"""

import os
import sys
import django
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from api.models import (
    DeviceCategory, Location, Device, Reservation, 
    Feedback, Notification, UserActivity, AuditLog
)

User = get_user_model()

class UserRoleFixtures:
    """Creates users with different roles and permissions"""
    
    def __init__(self):
        self.groups = {}
        self.users = {}
        
    def create_permission_groups(self):
        """Create permission groups for different user roles"""
        print("🔐 Creating permission groups...")
        
        # Get content types
        device_ct = ContentType.objects.get_for_model(Device)
        reservation_ct = ContentType.objects.get_for_model(Reservation)
        feedback_ct = ContentType.objects.get_for_model(Feedback)
        user_ct = ContentType.objects.get_for_model(User)
        
        # Define groups and their permissions
        groups_data = {
            'System Administrators': {
                'description': 'Full system access and management',
                'permissions': [
                    # All permissions for all models
                    'add_device', 'change_device', 'delete_device', 'view_device',
                    'add_reservation', 'change_reservation', 'delete_reservation', 'view_reservation',
                    'add_feedback', 'change_feedback', 'delete_feedback', 'view_feedback',
                    'add_user', 'change_user', 'delete_user', 'view_user',
                    'add_devicecategory', 'change_devicecategory', 'delete_devicecategory', 'view_devicecategory',
                    'add_location', 'change_location', 'delete_location', 'view_location',
                    'add_notification', 'change_notification', 'delete_notification', 'view_notification',
                ]
            },
            'Lab Managers': {
                'description': 'Lab equipment and reservation management',
                'permissions': [
                    'add_device', 'change_device', 'view_device',
                    'add_reservation', 'change_reservation', 'view_reservation',
                    'change_feedback', 'view_feedback',
                    'view_user',
                    'add_devicecategory', 'change_devicecategory', 'view_devicecategory',
                    'add_location', 'change_location', 'view_location',
                    'add_notification', 'change_notification', 'view_notification',
                ]
            },
            'Lab Technicians': {
                'description': 'Equipment maintenance and basic management',
                'permissions': [
                    'change_device', 'view_device',
                    'view_reservation',
                    'view_feedback',
                    'view_user',
                    'view_devicecategory',
                    'view_location',
                    'view_notification',
                ]
            },
            'Teaching Staff': {
                'description': 'Course-related equipment access and student management',
                'permissions': [
                    'view_device',
                    'add_reservation', 'change_reservation', 'view_reservation',
                    'view_feedback',
                    'view_user',
                    'view_devicecategory',
                    'view_location',
                    'view_notification',
                ]
            },
            'Graduate Students': {
                'description': 'Extended access for research projects',
                'permissions': [
                    'view_device',
                    'add_reservation', 'view_reservation',
                    'add_feedback', 'view_feedback',
                    'view_devicecategory',
                    'view_location',
                    'view_notification',
                ]
            },
            'Undergraduate Students': {
                'description': 'Basic access for coursework',
                'permissions': [
                    'view_device',
                    'add_reservation', 'view_reservation',
                    'add_feedback', 'view_feedback',
                    'view_devicecategory',
                    'view_location',
                    'view_notification',
                ]
            }
        }
        
        for group_name, group_info in groups_data.items():
            group, created = Group.objects.get_or_create(name=group_name)
            
            if created:
                # Add permissions to group
                for perm_codename in group_info['permissions']:
                    try:
                        permission = Permission.objects.get(codename=perm_codename)
                        group.permissions.add(permission)
                    except Permission.DoesNotExist:
                        print(f"⚠️  Permission {perm_codename} not found")
                        
                print(f"✅ Created group: {group_name}")
            
            self.groups[group_name] = group
            
        print(f"✅ Created {len(self.groups)} permission groups")
        
    def create_role_based_users(self):
        """Create users for each role"""
        print("👥 Creating role-based users...")
        
        users_data = [
            # System Administrators
            {
                'username': 'sysadmin',
                'email': 'sysadmin@cardiff.ac.uk',
                'first_name': 'System',
                'last_name': 'Administrator',
                'student_id': 'SYSADMIN001',
                'department': 'IT Services',
                'is_staff': True,
                'is_superuser': True,
                'groups': ['System Administrators'],
                'password': 'sysadmin123'
            },
            
            # Lab Managers
            {
                'username': 'labmanager1',
                'email': 'labmanager1@cardiff.ac.uk',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'student_id': 'STAFF101',
                'department': 'Computer Science',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Lab Managers'],
                'password': 'manager123'
            },
            {
                'username': 'labmanager2',
                'email': 'labmanager2@cardiff.ac.uk',
                'first_name': 'Michael',
                'last_name': 'Brown',
                'student_id': 'STAFF102',
                'department': 'Engineering',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Lab Managers'],
                'password': 'manager123'
            },
            
            # Lab Technicians
            {
                'username': 'technician1',
                'email': 'technician1@cardiff.ac.uk',
                'first_name': 'David',
                'last_name': 'Wilson',
                'student_id': 'TECH101',
                'department': 'Computer Science',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Lab Technicians'],
                'password': 'tech123'
            },
            {
                'username': 'technician2',
                'email': 'technician2@cardiff.ac.uk',
                'first_name': 'Emma',
                'last_name': 'Davis',
                'student_id': 'TECH102',
                'department': 'Engineering',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Lab Technicians'],
                'password': 'tech123'
            },
            
            # Teaching Staff
            {
                'username': 'professor1',
                'email': 'professor1@cardiff.ac.uk',
                'first_name': 'Dr. James',
                'last_name': 'Smith',
                'student_id': 'PROF101',
                'department': 'Computer Science',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Teaching Staff'],
                'password': 'prof123'
            },
            {
                'username': 'lecturer1',
                'email': 'lecturer1@cardiff.ac.uk',
                'first_name': 'Dr. Lisa',
                'last_name': 'Anderson',
                'student_id': 'LECT101',
                'department': 'Engineering',
                'is_staff': True,
                'is_superuser': False,
                'groups': ['Teaching Staff'],
                'password': 'lect123'
            },
            
            # Graduate Students
            {
                'username': 'gradstudent1',
                'email': 'gradstudent1@cardiff.ac.uk',
                'first_name': 'Alex',
                'last_name': 'Thompson',
                'student_id': 'G1234567',
                'department': 'Computer Science',
                'year_of_study': 5,  # PhD year 1
                'is_staff': False,
                'is_superuser': False,
                'groups': ['Graduate Students'],
                'password': 'grad123'
            },
            {
                'username': 'gradstudent2',
                'email': 'gradstudent2@cardiff.ac.uk',
                'first_name': 'Maria',
                'last_name': 'Garcia',
                'student_id': 'G1234568',
                'department': 'Engineering',
                'year_of_study': 6,  # PhD year 2
                'is_staff': False,
                'is_superuser': False,
                'groups': ['Graduate Students'],
                'password': 'grad123'
            },
            
            # Undergraduate Students
            {
                'username': 'undergrad1',
                'email': 'undergrad1@cardiff.ac.uk',
                'first_name': 'John',
                'last_name': 'Miller',
                'student_id': 'U1234567',
                'department': 'Computer Science',
                'year_of_study': 3,
                'is_staff': False,
                'is_superuser': False,
                'groups': ['Undergraduate Students'],
                'password': 'student123'
            },
            {
                'username': 'undergrad2',
                'email': 'undergrad2@cardiff.ac.uk',
                'first_name': 'Sophie',
                'last_name': 'Taylor',
                'student_id': 'U1234568',
                'department': 'Engineering',
                'year_of_study': 2,
                'is_staff': False,
                'is_superuser': False,
                'groups': ['Undergraduate Students'],
                'password': 'student123'
            },
            {
                'username': 'undergrad3',
                'email': 'undergrad3@cardiff.ac.uk',
                'first_name': 'Ryan',
                'last_name': 'Clark',
                'student_id': 'U1234569',
                'department': 'Physics',
                'year_of_study': 4,
                'is_staff': False,
                'is_superuser': False,
                'groups': ['Undergraduate Students'],
                'password': 'student123'
            }
        ]
        
        for user_data in users_data:
            groups = user_data.pop('groups')
            password = user_data.pop('password')
            
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    **user_data,
                    'phone_number': f'+44 7700 90{len(self.users):04d}',
                    'email_notifications': True,
                    'sms_notifications': False
                }
            )
            
            if created:
                user.set_password(password)
                user.save()
                
                # Add user to groups
                for group_name in groups:
                    if group_name in self.groups:
                        user.groups.add(self.groups[group_name])
                        
                print(f"✅ Created user: {user.username} ({groups[0]})")
            
            self.users[user.username] = user
            
        print(f"✅ Created {len(self.users)} role-based users")
        
    def create_test_permissions_scenario(self):
        """Create a scenario to test different permission levels"""
        print("🧪 Creating permission testing scenario...")
        
        # This will be used to test that users can only access what they're allowed to
        scenarios = {
            'admin_full_access': {
                'user': self.users.get('sysadmin'),
                'can_create_device': True,
                'can_delete_device': True,
                'can_manage_users': True,
                'can_view_all_reservations': True
            },
            'lab_manager_limited': {
                'user': self.users.get('labmanager1'),
                'can_create_device': True,
                'can_delete_device': False,
                'can_manage_users': False,
                'can_view_all_reservations': True
            },
            'technician_view_only': {
                'user': self.users.get('technician1'),
                'can_create_device': False,
                'can_delete_device': False,
                'can_manage_users': False,
                'can_view_all_reservations': True
            },
            'student_basic_access': {
                'user': self.users.get('undergrad1'),
                'can_create_device': False,
                'can_delete_device': False,
                'can_manage_users': False,
                'can_view_all_reservations': False
            }
        }
        
        print("✅ Created permission testing scenarios")
        return scenarios
        
    def create_all_roles(self):
        """Create all role-based fixtures"""
        print("🎭 Creating all role-based fixtures...")
        
        self.create_permission_groups()
        self.create_role_based_users()
        permission_scenarios = self.create_test_permissions_scenario()
        
        print("✅ All role-based fixtures created successfully!")
        
        return {
            'groups': self.groups,
            'users': self.users,
            'permission_scenarios': permission_scenarios
        }
        
    def print_user_summary(self):
        """Print a summary of created users and their roles"""
        print("\n📊 User Role Summary:")
        print("=" * 50)
        
        for group_name, group in self.groups.items():
            users_in_group = [user.username for user in self.users.values() if group in user.groups.all()]
            print(f"\n{group_name}:")
            for username in users_in_group:
                user = self.users[username]
                print(f"  • {username} ({user.first_name} {user.last_name}) - {user.email}")
                
        print("\n🔑 Login Credentials:")
        print("  • System Admin: sysadmin / sysadmin123")
        print("  • Lab Manager: labmanager1 / manager123")
        print("  • Technician: technician1 / tech123")
        print("  • Professor: professor1 / prof123")
        print("  • Grad Student: gradstudent1 / grad123")
        print("  • Undergrad: undergrad1 / student123")

if __name__ == '__main__':
    role_fixtures = UserRoleFixtures()
    role_fixtures.create_all_roles()
    role_fixtures.print_user_summary()