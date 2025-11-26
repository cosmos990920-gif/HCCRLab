#!/usr/bin/env python
"""
Backup and restore tools for Robot Warehouse Management System
Provides functionality to backup and restore test data for different environments.
"""

import os
import sys
import django
import json
import argparse
from datetime import datetime, timedelta
from django.utils import timezone
from django.core import serializers
from django.core.management import call_command
from django.apps import apps
import subprocess
import shutil

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from django.contrib.auth import get_user_model
from api.models import (
    DeviceCategory, Location, Device, Reservation, 
    Feedback, Notification, UserActivity, AuditLog
)

User = get_user_model()

class BackupRestoreManager:
    """Manages backup and restore operations for test data"""
    
    def __init__(self):
        self.backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
        self.ensure_backup_directory()
        
    def ensure_backup_directory(self):
        """Ensure backup directory exists"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            print(f"📁 Created backup directory: {self.backup_dir}")
            
    def create_backup(self, backup_name=None, include_media=False):
        """Create a complete backup of the current data"""
        if not backup_name:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
        backup_path = os.path.join(self.backup_dir, backup_name)
        os.makedirs(backup_path, exist_ok=True)
        
        print(f"💾 Creating backup: {backup_name}")
        
        # 1. Create database dump using Django's dumpdata
        self._create_database_dump(backup_path)
        
        # 2. Create individual model dumps for easier restoration
        self._create_model_dumps(backup_path)
        
        # 3. Backup media files if requested
        if include_media:
            self._backup_media_files(backup_path)
            
        # 4. Create backup metadata
        self._create_backup_metadata(backup_path, include_media)
        
        print(f"✅ Backup created successfully: {backup_path}")
        return backup_path
        
    def _create_database_dump(self, backup_path):
        """Create a complete database dump"""
        print("📊 Creating database dump...")
        
        dump_file = os.path.join(backup_path, 'full_database.json')
        
        with open(dump_file, 'w') as f:
            call_command('dumpdata', 
                        '--natural-foreign', 
                        '--natural-primary',
                        '--indent=2',
                        stdout=f)
                        
        print(f"✅ Database dump created: {dump_file}")
        
    def _create_model_dumps(self, backup_path):
        """Create individual dumps for each model"""
        print("📋 Creating individual model dumps...")
        
        models_to_backup = [
            ('auth.User', 'users.json'),
            ('api.DeviceCategory', 'device_categories.json'),
            ('api.Location', 'locations.json'),
            ('api.Device', 'devices.json'),
            ('api.Reservation', 'reservations.json'),
            ('api.Feedback', 'feedback.json'),
            ('api.Notification', 'notifications.json'),
            ('api.UserActivity', 'user_activities.json'),
            ('api.AuditLog', 'audit_logs.json'),
        ]
        
        for model_name, filename in models_to_backup:
            dump_file = os.path.join(backup_path, filename)
            
            try:
                with open(dump_file, 'w') as f:
                    call_command('dumpdata', 
                                model_name,
                                '--natural-foreign', 
                                '--natural-primary',
                                '--indent=2',
                                stdout=f)
                print(f"  ✅ {model_name} -> {filename}")
            except Exception as e:
                print(f"  ⚠️  Failed to backup {model_name}: {e}")
                
    def _backup_media_files(self, backup_path):
        """Backup media files"""
        print("📁 Backing up media files...")
        
        from django.conf import settings
        
        if hasattr(settings, 'MEDIA_ROOT') and os.path.exists(settings.MEDIA_ROOT):
            media_backup_path = os.path.join(backup_path, 'media')
            shutil.copytree(settings.MEDIA_ROOT, media_backup_path)
            print(f"✅ Media files backed up to: {media_backup_path}")
        else:
            print("⚠️  No media files to backup")
            
    def _create_backup_metadata(self, backup_path, include_media):
        """Create metadata file for the backup"""
        metadata = {
            'created_at': datetime.now().isoformat(),
            'django_version': django.get_version(),
            'include_media': include_media,
            'models_count': {
                'users': User.objects.count(),
                'device_categories': DeviceCategory.objects.count(),
                'locations': Location.objects.count(),
                'devices': Device.objects.count(),
                'reservations': Reservation.objects.count(),
                'feedback': Feedback.objects.count(),
                'notifications': Notification.objects.count(),
                'user_activities': UserActivity.objects.count(),
                'audit_logs': AuditLog.objects.count(),
            },
            'description': f"Backup created on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        }
        
        metadata_file = os.path.join(backup_path, 'metadata.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
            
        print(f"✅ Metadata created: {metadata_file}")
        
    def list_backups(self):
        """List all available backups"""
        print("📋 Available backups:")
        print("=" * 50)
        
        if not os.path.exists(self.backup_dir):
            print("No backups found.")
            return []
            
        backups = []
        for item in os.listdir(self.backup_dir):
            backup_path = os.path.join(self.backup_dir, item)
            if os.path.isdir(backup_path):
                metadata_file = os.path.join(backup_path, 'metadata.json')
                
                if os.path.exists(metadata_file):
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    print(f"\n📦 {item}")
                    print(f"   Created: {metadata.get('created_at', 'Unknown')}")
                    print(f"   Description: {metadata.get('description', 'No description')}")
                    print(f"   Models: {sum(metadata.get('models_count', {}).values())} total records")
                    print(f"   Media: {'Yes' if metadata.get('include_media', False) else 'No'}")
                    
                    backups.append({
                        'name': item,
                        'path': backup_path,
                        'metadata': metadata
                    })
                else:
                    print(f"\n📦 {item} (No metadata)")
                    backups.append({
                        'name': item,
                        'path': backup_path,
                        'metadata': None
                    })
                    
        return backups
        
    def restore_backup(self, backup_name, clear_existing=True, restore_media=True):
        """Restore data from a backup"""
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            raise ValueError(f"Backup not found: {backup_name}")
            
        print(f"🔄 Restoring backup: {backup_name}")
        
        # Load metadata
        metadata_file = os.path.join(backup_path, 'metadata.json')
        metadata = None
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            print(f"📋 Backup created: {metadata.get('created_at', 'Unknown')}")
            
        # Clear existing data if requested
        if clear_existing:
            self._clear_existing_data()
            
        # Restore database data
        self._restore_database_data(backup_path)
        
        # Restore media files if requested and available
        if restore_media:
            self._restore_media_files(backup_path)
            
        print(f"✅ Backup restored successfully: {backup_name}")
        
        # Print summary
        if metadata:
            self._print_restore_summary(metadata)
            
    def _clear_existing_data(self):
        """Clear existing data before restore"""
        print("🗑️  Clearing existing data...")
        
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
        
        print("✅ Existing data cleared")
        
    def _restore_database_data(self, backup_path):
        """Restore database data from backup"""
        print("📊 Restoring database data...")
        
        # Try to restore from full database dump first
        full_dump = os.path.join(backup_path, 'full_database.json')
        if os.path.exists(full_dump):
            print("  📋 Restoring from full database dump...")
            call_command('loaddata', full_dump, verbosity=0)
            print("  ✅ Full database restored")
        else:
            # Restore from individual model dumps
            print("  📋 Restoring from individual model dumps...")
            
            model_files = [
                'device_categories.json',
                'locations.json',
                'users.json',
                'devices.json',
                'reservations.json',
                'feedback.json',
                'notifications.json',
                'user_activities.json',
                'audit_logs.json',
            ]
            
            for filename in model_files:
                file_path = os.path.join(backup_path, filename)
                if os.path.exists(file_path):
                    try:
                        call_command('loaddata', file_path, verbosity=0)
                        print(f"    ✅ {filename}")
                    except Exception as e:
                        print(f"    ⚠️  Failed to restore {filename}: {e}")
                else:
                    print(f"    ⚠️  File not found: {filename}")
                    
    def _restore_media_files(self, backup_path):
        """Restore media files from backup"""
        print("📁 Restoring media files...")
        
        from django.conf import settings
        
        media_backup_path = os.path.join(backup_path, 'media')
        
        if os.path.exists(media_backup_path):
            if hasattr(settings, 'MEDIA_ROOT'):
                # Remove existing media files
                if os.path.exists(settings.MEDIA_ROOT):
                    shutil.rmtree(settings.MEDIA_ROOT)
                    
                # Restore media files
                shutil.copytree(media_backup_path, settings.MEDIA_ROOT)
                print(f"✅ Media files restored to: {settings.MEDIA_ROOT}")
            else:
                print("⚠️  MEDIA_ROOT not configured")
        else:
            print("⚠️  No media files in backup")
            
    def _print_restore_summary(self, metadata):
        """Print summary of restored data"""
        print("\n📊 Restore Summary:")
        print("=" * 30)
        
        models_count = metadata.get('models_count', {})
        for model_name, count in models_count.items():
            print(f"  {model_name}: {count}")
            
    def create_test_data_snapshots(self):
        """Create predefined snapshots for different test scenarios"""
        print("📸 Creating test data snapshots...")
        
        from .data_seeder import DataSeeder
        
        seeder = DataSeeder()
        
        # Create minimal data snapshot
        print("\n1. Creating minimal data snapshot...")
        seeder.seed_with_options('minimal', clear_data=True, run_migrations=False)
        self.create_backup('minimal_data', include_media=False)
        
        # Create development data snapshot
        print("\n2. Creating development data snapshot...")
        seeder.seed_with_options('development', clear_data=True, run_migrations=False)
        self.create_backup('development_data', include_media=True)
        
        # Create testing data snapshot
        print("\n3. Creating testing data snapshot...")
        seeder.seed_with_options('testing', clear_data=True, run_migrations=False)
        self.create_backup('testing_data', include_media=False)
        
        # Create production demo snapshot
        print("\n4. Creating production demo snapshot...")
        seeder.seed_with_options('production_demo', clear_data=True, run_migrations=False)
        self.create_backup('production_demo_data', include_media=True)
        
        print("✅ All test data snapshots created!")
        
    def quick_restore(self, data_type):
        """Quickly restore to a predefined data state"""
        backup_mapping = {
            'minimal': 'minimal_data',
            'development': 'development_data',
            'testing': 'testing_data',
            'production_demo': 'production_demo_data'
        }
        
        if data_type not in backup_mapping:
            raise ValueError(f"Unknown data type: {data_type}. Available: {list(backup_mapping.keys())}")
            
        backup_name = backup_mapping[data_type]
        
        print(f"⚡ Quick restore to {data_type} data...")
        self.restore_backup(backup_name, clear_existing=True, restore_media=True)
        print(f"✅ Quick restore completed!")

def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(description='Backup and restore data for Robot Warehouse Management System')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Backup command
    backup_parser = subparsers.add_parser('backup', help='Create a backup')
    backup_parser.add_argument('--name', help='Backup name (default: timestamp)')
    backup_parser.add_argument('--include-media', action='store_true', help='Include media files')
    
    # Restore command
    restore_parser = subparsers.add_parser('restore', help='Restore from backup')
    restore_parser.add_argument('name', help='Backup name to restore')
    restore_parser.add_argument('--no-clear', action='store_true', help='Don\'t clear existing data')
    restore_parser.add_argument('--no-media', action='store_true', help='Don\'t restore media files')
    
    # List command
    subparsers.add_parser('list', help='List available backups')
    
    # Snapshots command
    subparsers.add_parser('snapshots', help='Create test data snapshots')
    
    # Quick restore command
    quick_parser = subparsers.add_parser('quick', help='Quick restore to predefined state')
    quick_parser.add_argument('type', choices=['minimal', 'development', 'testing', 'production_demo'],
                             help='Data type to restore')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
        
    manager = BackupRestoreManager()
    
    if args.command == 'backup':
        manager.create_backup(args.name, args.include_media)
    elif args.command == 'restore':
        manager.restore_backup(args.name, not args.no_clear, not args.no_media)
    elif args.command == 'list':
        manager.list_backups()
    elif args.command == 'snapshots':
        manager.create_test_data_snapshots()
    elif args.command == 'quick':
        manager.quick_restore(args.type)

if __name__ == '__main__':
    main()