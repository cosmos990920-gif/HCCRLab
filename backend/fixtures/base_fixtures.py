#!/usr/bin/env python
"""
Base fixtures for Robot Warehouse Management System
Provides foundational test data for different testing scenarios.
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

User = get_user_model()

class BaseFixtures:
    """Base class for creating test fixtures"""
    
    def __init__(self):
        self.users = {}
        self.categories = {}
        self.locations = {}
        self.devices = {}
        self.reservations = {}
        
    def create_users(self):
        """Create base users for testing"""
        print("👥 Creating base users...")
        
        # Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@cardiff.ac.uk',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'student_id': 'ADMIN001',
                'department': 'IT Services',
                'phone_number': '+44 29 2087 4000',
                'email_notifications': True,
                'sms_notifications': False
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        self.users['admin'] = admin_user
        
        # Lab manager
        lab_manager, created = User.objects.get_or_create(
            username='lab_manager',
            defaults={
                'email': 'lab.manager@cardiff.ac.uk',
                'first_name': 'Lab',
                'last_name': 'Manager',
                'is_staff': True,
                'is_superuser': False,
                'student_id': 'STAFF001',
                'department': 'Computer Science',
                'phone_number': '+44 29 2087 4001',
                'email_notifications': True,
                'sms_notifications': True
            }
        )
        if created:
            lab_manager.set_password('manager123')
            lab_manager.save()
        self.users['lab_manager'] = lab_manager
        
        # Regular student users
        students_data = [
            {
                'username': 'student1',
                'email': 'student1@cardiff.ac.uk',
                'first_name': 'Alice',
                'last_name': 'Johnson',
                'student_id': 'C1234567',
                'department': 'Computer Science',
                'year_of_study': 3,
                'phone_number': '+44 7700 900001'
            },
            {
                'username': 'student2',
                'email': 'student2@cardiff.ac.uk',
                'first_name': 'Bob',
                'last_name': 'Smith',
                'student_id': 'C1234568',
                'department': 'Engineering',
                'year_of_study': 2,
                'phone_number': '+44 7700 900002'
            },
            {
                'username': 'student3',
                'email': 'student3@cardiff.ac.uk',
                'first_name': 'Carol',
                'last_name': 'Williams',
                'student_id': 'C1234569',
                'department': 'Physics',
                'year_of_study': 4,
                'phone_number': '+44 7700 900003'
            }
        ]
        
        for student_data in students_data:
            user, created = User.objects.get_or_create(
                username=student_data['username'],
                defaults={
                    **student_data,
                    'is_staff': False,
                    'is_superuser': False,
                    'email_notifications': True,
                    'sms_notifications': False
                }
            )
            if created:
                user.set_password('student123')
                user.save()
            self.users[student_data['username']] = user
            
        print(f"✅ Created {len(self.users)} users")
        
    def create_categories(self):
        """Create device categories"""
        print("📱 Creating device categories...")
        
        categories_data = [
            {
                'name': 'Robots',
                'description': 'Autonomous and programmable robotic systems',
                'icon': 'robot',
                'is_active': True
            },
            {
                'name': 'Sensors',
                'description': 'Various sensors for data collection',
                'icon': 'sensor',
                'is_active': True
            },
            {
                'name': 'Microcontrollers',
                'description': 'Development boards and microcontrollers',
                'icon': 'microchip',
                'is_active': True
            },
            {
                'name': 'Tools',
                'description': 'Hardware tools and equipment',
                'icon': 'tools',
                'is_active': True
            },
            {
                'name': 'Cameras',
                'description': 'Digital cameras and imaging equipment',
                'icon': 'camera',
                'is_active': True
            }
        ]
        
        for cat_data in categories_data:
            category, created = DeviceCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            self.categories[cat_data['name']] = category
            
        print(f"✅ Created {len(self.categories)} categories")
        
    def create_locations(self):
        """Create locations"""
        print("📍 Creating locations...")
        
        locations_data = [
            {
                'name': 'Main Lab',
                'description': 'Primary robotics laboratory',
                'building': 'Queen\'s Building',
                'room': 'QE/1.23',
                'floor': '1st Floor',
                'contact_person': 'Dr. Smith',
                'contact_email': 'smith@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 4001',
                'is_active': True
            },
            {
                'name': 'Storage Room A',
                'description': 'Secure storage for equipment',
                'building': 'Queen\'s Building',
                'room': 'QE/1.15',
                'floor': '1st Floor',
                'contact_person': 'Lab Technician',
                'contact_email': 'lab.tech@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 4002',
                'is_active': True
            },
            {
                'name': 'Project Room',
                'description': 'Student project workspace',
                'building': 'Queen\'s Building',
                'room': 'QE/2.10',
                'floor': '2nd Floor',
                'contact_person': 'Dr. Jones',
                'contact_email': 'jones@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 4003',
                'is_active': True
            }
        ]
        
        for loc_data in locations_data:
            location, created = Location.objects.get_or_create(
                name=loc_data['name'],
                defaults=loc_data
            )
            self.locations[loc_data['name']] = location
            
        print(f"✅ Created {len(self.locations)} locations")
        
    def create_devices(self):
        """Create basic devices"""
        print("🤖 Creating devices...")
        
        devices_data = [
            {
                'name': 'TurtleBot3 Burger #1',
                'description': 'Compact robot platform for education',
                'category': 'Robots',
                'location': 'Main Lab',
                'status': 'available',
                'condition': 'good',
                'serial_number': 'TB3B-001',
                'model_number': 'TurtleBot3 Burger',
                'manufacturer': 'ROBOTIS',
                'purchase_date': timezone.now().date() - timedelta(days=365),
                'warranty_expiry': timezone.now().date() + timedelta(days=365),
                'requires_training': False,
                'max_reservation_hours': 24,
                'advance_booking_days': 30,
                'specifications': {
                    'dimensions': '138mm x 178mm x 192mm',
                    'weight': '1kg',
                    'max_speed': '0.22 m/s',
                    'sensors': ['LIDAR', 'IMU', 'Encoder'],
                    'connectivity': ['WiFi', 'Bluetooth'],
                    'battery_life': '2.5 hours'
                }
            },
            {
                'name': 'Arduino Uno R3 #1',
                'description': 'Microcontroller board for prototyping',
                'category': 'Microcontrollers',
                'location': 'Storage Room A',
                'status': 'available',
                'condition': 'excellent',
                'serial_number': 'ARD-UNO-001',
                'model_number': 'Arduino Uno R3',
                'manufacturer': 'Arduino',
                'purchase_date': timezone.now().date() - timedelta(days=180),
                'warranty_expiry': timezone.now().date() + timedelta(days=545),
                'requires_training': False,
                'max_reservation_hours': 12,
                'advance_booking_days': 14,
                'specifications': {
                    'microcontroller': 'ATmega328P',
                    'operating_voltage': '5V',
                    'digital_pins': 14,
                    'analog_pins': 6,
                    'flash_memory': '32KB'
                }
            },
            {
                'name': 'Ultrasonic Sensor #1',
                'description': 'Distance measurement sensor',
                'category': 'Sensors',
                'location': 'Storage Room A',
                'status': 'available',
                'condition': 'good',
                'serial_number': 'US-HC04-001',
                'model_number': 'HC-SR04',
                'manufacturer': 'Generic',
                'purchase_date': timezone.now().date() - timedelta(days=90),
                'warranty_expiry': timezone.now().date() + timedelta(days=275),
                'requires_training': False,
                'max_reservation_hours': 6,
                'advance_booking_days': 7,
                'specifications': {
                    'range': '2cm - 400cm',
                    'accuracy': '3mm',
                    'operating_voltage': '5V',
                    'frequency': '40Hz'
                }
            }
        ]
        
        for device_data in devices_data:
            device, created = Device.objects.get_or_create(
                serial_number=device_data['serial_number'],
                defaults={
                    'name': device_data['name'],
                    'description': device_data['description'],
                    'category': self.categories[device_data['category']],
                    'location': self.locations[device_data['location']],
                    'status': device_data['status'],
                    'model_number': device_data['model_number'],
                    'manufacturer': device_data['manufacturer'],
                    'purchase_date': device_data['purchase_date'],
                    'warranty_expiry': device_data['warranty_expiry'],
                    'specifications': device_data['specifications']
                }
            )
            self.devices[device_data['name']] = device
            
        print(f"✅ Created {len(self.devices)} devices")
        
    def create_all(self):
        """Create all base fixtures"""
        print("🚀 Creating base fixtures...")
        self.create_users()
        self.create_categories()
        self.create_locations()
        self.create_devices()
        print("✅ Base fixtures created successfully!")
        
        return {
            'users': self.users,
            'categories': self.categories,
            'locations': self.locations,
            'devices': self.devices
        }

if __name__ == '__main__':
    fixtures = BaseFixtures()
    fixtures.create_all()