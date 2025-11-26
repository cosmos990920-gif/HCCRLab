"""
Django management command for seeding test data
Usage: python manage.py seed_data [options]
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import sys
import os

# Add fixtures to path
fixtures_path = os.path.join(settings.BASE_DIR, 'fixtures')
if fixtures_path not in sys.path:
    sys.path.append(fixtures_path)

from fixtures.data_seeder import DataSeeder

class Command(BaseCommand):
    help = 'Seed test data for Robot Warehouse Management System'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            choices=['minimal', 'development', 'testing', 'production_demo'],
            default='development',
            help='Type of data to seed (default: development)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding'
        )
        parser.add_argument(
            '--no-migrations',
            action='store_true',
            help='Skip running migrations'
        )
        parser.add_argument(
            '--collect-static',
            action='store_true',
            help='Collect static files after seeding'
        )
        
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(f'Starting data seeding with type: {options["type"]}')
        )
        
        try:
            seeder = DataSeeder()
            result = seeder.seed_with_options(
                seed_type=options['type'],
                clear_data=options['clear'],
                run_migrations=not options['no_migrations'],
                collect_static=options['collect_static']
            )
            
            self.stdout.write(
                self.style.SUCCESS('Data seeding completed successfully!')
            )
            
        except Exception as e:
            raise CommandError(f'Data seeding failed: {str(e)}')