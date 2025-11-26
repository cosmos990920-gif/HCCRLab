#!/usr/bin/env python
"""
Data seeder for Robot Warehouse Management System
Provides different data seeding options for development and testing environments.
"""

import os
import sys
import django
import argparse
from datetime import datetime, timedelta
from django.utils import timezone
from django.core.management import call_command

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from django.contrib.auth import get_user_model
from api.models import (
    DeviceCategory, Location, Device, Reservation, 
    Feedback, Notification, UserActivity, AuditLog
)
from .base_fixtures import BaseFixtures
from .test_scenarios import TestScenarios
from .user_roles import UserRoleFixtures

User = get_user_model()

class DataSeeder:
    """Main data seeding class with different seeding options"""
    
    def __init__(self):
        self.base_fixtures = BaseFixtures()
        self.test_scenarios = TestScenarios()
        self.user_roles = UserRoleFixtures()
        
    def clear_all_data(self):
        """Clear all existing data (use with caution!)"""
        print("🗑️  Clearing all existing data...")
        
        # Clear in reverse dependency order
        AuditLog.objects.all().delete()
        UserActivity.objects.all().delete()
        Notification.objects.all().delete()
        Feedback.objects.all().delete()
        Reservation.objects.all().delete()
        Device.objects.all().delete()
        Location.objects.all().delete()
        DeviceCategory.objects.all().delete()
        
        # Clear users except superusers
        User.objects.filter(is_superuser=False).delete()
        
        print("✅ All data cleared successfully!")
        
    def seed_minimal(self):
        """Seed minimal data for basic functionality"""
        print("🌱 Seeding minimal data...")
        
        # Create basic fixtures
        base_data = self.base_fixtures.create_all()
        
        print("✅ Minimal data seeding completed!")
        return base_data
        
    def seed_development(self):
        """Seed comprehensive data for development environment"""
        print("🌱 Seeding development data...")
        
        # Create base fixtures
        base_data = self.base_fixtures.create_all()
        
        # Create user roles
        role_data = self.user_roles.create_all_roles()
        
        # Create some test scenarios
        scenario_data = self.test_scenarios.create_all_scenarios()
        
        # Add some additional development-specific data
        self._add_development_extras()
        
        print("✅ Development data seeding completed!")
        return {
            'base_data': base_data,
            'role_data': role_data,
            'scenario_data': scenario_data
        }
        
    def seed_testing(self):
        """Seed data specifically for testing purposes"""
        print("🌱 Seeding testing data...")
        
        # Create base fixtures
        base_data = self.base_fixtures.create_all()
        
        # Create user roles for permission testing
        role_data = self.user_roles.create_all_roles()
        
        # Create all test scenarios
        scenario_data = self.test_scenarios.create_all_scenarios()
        
        # Add testing-specific data
        self._add_testing_extras()
        
        print("✅ Testing data seeding completed!")
        return {
            'base_data': base_data,
            'role_data': role_data,
            'scenario_data': scenario_data
        }
        
    def seed_production_demo(self):
        """Seed realistic demo data for production-like environment"""
        print("🌱 Seeding production demo data...")
        
        # Create base fixtures
        base_data = self.base_fixtures.create_all()
        
        # Create realistic user roles
        role_data = self.user_roles.create_all_roles()
        
        # Add production-like data
        self._add_production_demo_data()
        
        print("✅ Production demo data seeding completed!")
        return {
            'base_data': base_data,
            'role_data': role_data
        }
        
    def _add_development_extras(self):
        """Add extra data useful for development"""
        print("🔧 Adding development extras...")
        
        # Add more devices for testing pagination
        categories = list(DeviceCategory.objects.all())
        locations = list(Location.objects.all())
        
        for i in range(10, 25):  # Add devices 10-24
            Device.objects.get_or_create(
                serial_number=f'DEV-{i:03d}',
                defaults={
                    'name': f'Development Device {i}',
                    'description': f'Device for development testing purposes - {i}',
                    'category': categories[i % len(categories)],
                    'location': locations[i % len(locations)],
                    'status': ['available', 'maintenance', 'reserved'][i % 3],
                    'model_number': f'DEV-MODEL-{i}',
                    'manufacturer': 'Dev Manufacturer',
                    'purchase_date': timezone.now().date() - timedelta(days=i*10),
                    'warranty_expiry': timezone.now().date() + timedelta(days=365-i*5),
                    'specifications': {
                        'type': 'development',
                        'version': f'v{i}.0',
                        'features': ['feature1', 'feature2', 'feature3']
                    }
                }
            )
            
        print("✅ Development extras added")
        
    def _add_testing_extras(self):
        """Add extra data useful for testing"""
        print("🧪 Adding testing extras...")
        
        # Create edge case devices
        main_lab = Location.objects.get(name='Main Lab')
        robots_category = DeviceCategory.objects.get(name='Robots')
        
        # Device with very long name
        Device.objects.get_or_create(
            serial_number='LONG-NAME-001',
            defaults={
                'name': 'This is a very long device name that should test the UI layout and database field limits properly',
                'description': 'Device with an extremely long name for testing UI and database constraints',
                'category': robots_category,
                'location': main_lab,
                'status': 'available',
                'model_number': 'LONG-MODEL-NAME-V1.0',
                'manufacturer': 'Long Name Manufacturer Inc.',
                'specifications': {
                    'test_case': 'long_name',
                    'purpose': 'UI and database testing'
                }
            }
        )
        
        # Device with minimal data
        Device.objects.get_or_create(
            serial_number='MIN-001',
            defaults={
                'name': 'Min Device',
                'description': 'Minimal device for testing required fields only',
                'category': robots_category,
                'location': main_lab,
                'status': 'available',
                'specifications': {}
            }
        )
        
        print("✅ Testing extras added")
        
    def _add_production_demo_data(self):
        """Add realistic data for production demo"""
        print("🏭 Adding production demo data...")
        
        # Add realistic devices based on actual lab equipment
        categories = {cat.name: cat for cat in DeviceCategory.objects.all()}
        locations = {loc.name: loc for loc in Location.objects.all()}
        
        realistic_devices = [
            {
                'name': 'TurtleBot3 Waffle Pi #2',
                'description': 'Advanced mobile robot platform with enhanced sensors and computing power for research projects.',
                'category': categories['Robots'],
                'location': locations['Main Lab'],
                'status': 'available',
                'serial_number': 'TB3W-002',
                'model_number': 'TurtleBot3 Waffle Pi',
                'manufacturer': 'ROBOTIS',
                'specifications': {
                    'dimensions': '281mm x 306mm x 141mm',
                    'weight': '1.8kg',
                    'max_speed': '0.26 m/s',
                    'sensors': ['360° LiDAR', 'Intel RealSense Camera', 'IMU'],
                    'computing': 'Raspberry Pi 4B',
                    'battery_life': '2.5 hours',
                    'ros_version': 'ROS2 Humble'
                }
            },
            {
                'name': 'Intel RealSense D435i',
                'description': 'Depth camera with built-in IMU for computer vision and SLAM applications.',
                'category': categories['Cameras'],
                'location': locations['Project Room'],
                'status': 'available',
                'serial_number': 'RS-D435i-001',
                'model_number': 'RealSense D435i',
                'manufacturer': 'Intel',
                'specifications': {
                    'depth_resolution': '1280x720',
                    'rgb_resolution': '1920x1080',
                    'frame_rate': '30 fps',
                    'range': '0.1m - 10m',
                    'imu': '6-axis',
                    'interface': 'USB 3.0'
                }
            },
            {
                'name': 'NVIDIA Jetson Nano',
                'description': 'AI computing platform for edge AI and robotics applications.',
                'category': categories['Microcontrollers'],
                'location': locations['Storage Room A'],
                'status': 'available',
                'serial_number': 'JN-4GB-001',
                'model_number': 'Jetson Nano 4GB',
                'manufacturer': 'NVIDIA',
                'specifications': {
                    'gpu': '128-core Maxwell GPU',
                    'cpu': 'Quad-core ARM A57',
                    'memory': '4GB LPDDR4',
                    'storage': 'MicroSD',
                    'ai_performance': '472 GFLOPS',
                    'power': '5W-10W'
                }
            }
        ]
        
        for device_data in realistic_devices:
            Device.objects.get_or_create(
                serial_number=device_data['serial_number'],
                defaults={
                    **device_data,
                    'purchase_date': timezone.now().date() - timedelta(days=180),
                    'warranty_expiry': timezone.now().date() + timedelta(days=545)
                }
            )
            
        print("✅ Production demo data added")
        
    def run_migrations(self):
        """Run database migrations"""
        print("🔄 Running database migrations...")
        call_command('migrate', verbosity=0)
        print("✅ Migrations completed")
        
    def collect_static(self):
        """Collect static files"""
        print("📁 Collecting static files...")
        call_command('collectstatic', verbosity=0, interactive=False)
        print("✅ Static files collected")
        
    def seed_with_options(self, seed_type='development', clear_data=False, run_migrations=True, collect_static=False):
        """Seed data with various options"""
        print(f"🚀 Starting data seeding with type: {seed_type}")
        
        if run_migrations:
            self.run_migrations()
            
        if clear_data:
            self.clear_all_data()
            
        # Seed based on type
        if seed_type == 'minimal':
            result = self.seed_minimal()
        elif seed_type == 'development':
            result = self.seed_development()
        elif seed_type == 'testing':
            result = self.seed_testing()
        elif seed_type == 'production_demo':
            result = self.seed_production_demo()
        else:
            raise ValueError(f"Unknown seed type: {seed_type}")
            
        if collect_static:
            self.collect_static()
            
        self._print_summary()
        
        return result
        
    def _print_summary(self):
        """Print a summary of seeded data"""
        print("\n📊 Data Seeding Summary:")
        print("=" * 50)
        print(f"👥 Users: {User.objects.count()}")
        print(f"📱 Device Categories: {DeviceCategory.objects.count()}")
        print(f"📍 Locations: {Location.objects.count()}")
        print(f"🤖 Devices: {Device.objects.count()}")
        print(f"📅 Reservations: {Reservation.objects.count()}")
        print(f"💬 Feedback: {Feedback.objects.count()}")
        print(f"🔔 Notifications: {Notification.objects.count()}")
        print(f"📊 User Activities: {UserActivity.objects.count()}")
        print(f"📋 Audit Logs: {AuditLog.objects.count()}")
        
        print("\n🌐 Access Information:")
        print("  • Admin Panel: http://localhost:8000/admin/")
        print("  • API Documentation: http://localhost:8000/api/docs/")
        print("  • API Root: http://localhost:8000/api/")

def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(description='Seed data for Robot Warehouse Management System')
    parser.add_argument(
        '--type', 
        choices=['minimal', 'development', 'testing', 'production_demo'],
        default='development',
        help='Type of data to seed'
    )
    parser.add_argument('--clear', action='store_true', help='Clear existing data before seeding')
    parser.add_argument('--no-migrations', action='store_true', help='Skip running migrations')
    parser.add_argument('--collect-static', action='store_true', help='Collect static files after seeding')
    
    args = parser.parse_args()
    
    seeder = DataSeeder()
    seeder.seed_with_options(
        seed_type=args.type,
        clear_data=args.clear,
        run_migrations=not args.no_migrations,
        collect_static=args.collect_static
    )

if __name__ == '__main__':
    main()