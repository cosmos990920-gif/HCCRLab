"""
Django management command for backing up and restoring test data
Usage: python manage.py backup_data [options]
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import sys
import os

# Add fixtures to path
fixtures_path = os.path.join(settings.BASE_DIR, 'fixtures')
if fixtures_path not in sys.path:
    sys.path.append(fixtures_path)

from fixtures.backup_restore import BackupRestoreManager

class Command(BaseCommand):
    help = 'Backup and restore data for Robot Warehouse Management System'
    
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(dest='action', help='Action to perform')
        
        # Backup subcommand
        backup_parser = subparsers.add_parser('backup', help='Create a backup')
        backup_parser.add_argument('--name', help='Backup name (default: timestamp)')
        backup_parser.add_argument('--include-media', action='store_true', help='Include media files')
        
        # Restore subcommand
        restore_parser = subparsers.add_parser('restore', help='Restore from backup')
        restore_parser.add_argument('name', help='Backup name to restore')
        restore_parser.add_argument('--no-clear', action='store_true', help='Don\'t clear existing data')
        restore_parser.add_argument('--no-media', action='store_true', help='Don\'t restore media files')
        
        # List subcommand
        subparsers.add_parser('list', help='List available backups')
        
        # Snapshots subcommand
        subparsers.add_parser('snapshots', help='Create test data snapshots')
        
        # Quick restore subcommand
        quick_parser = subparsers.add_parser('quick', help='Quick restore to predefined state')
        quick_parser.add_argument('type', choices=['minimal', 'development', 'testing', 'production_demo'],
                                 help='Data type to restore')
        
    def handle(self, *args, **options):
        if not options.get('action'):
            self.stdout.write(
                self.style.ERROR('Please specify an action: backup, restore, list, snapshots, or quick')
            )
            return
            
        try:
            manager = BackupRestoreManager()
            
            if options['action'] == 'backup':
                backup_path = manager.create_backup(
                    options.get('name'), 
                    options.get('include_media', False)
                )
                self.stdout.write(
                    self.style.SUCCESS(f'Backup created: {backup_path}')
                )
                
            elif options['action'] == 'restore':
                manager.restore_backup(
                    options['name'],
                    not options.get('no_clear', False),
                    not options.get('no_media', False)
                )
                self.stdout.write(
                    self.style.SUCCESS(f'Backup restored: {options["name"]}')
                )
                
            elif options['action'] == 'list':
                backups = manager.list_backups()
                if not backups:
                    self.stdout.write(self.style.WARNING('No backups found'))
                    
            elif options['action'] == 'snapshots':
                manager.create_test_data_snapshots()
                self.stdout.write(
                    self.style.SUCCESS('Test data snapshots created')
                )
                
            elif options['action'] == 'quick':
                manager.quick_restore(options['type'])
                self.stdout.write(
                    self.style.SUCCESS(f'Quick restore to {options["type"]} completed')
                )
                
        except Exception as e:
            raise CommandError(f'Backup/restore operation failed: {str(e)}')