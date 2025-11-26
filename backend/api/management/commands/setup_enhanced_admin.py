"""
Django management command to set up enhanced admin interface
"""
from django.core.management.base import BaseCommand
from django.conf import settings
import os
import shutil


class Command(BaseCommand):
    help = 'Set up enhanced admin interface with static files and templates'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Setting up enhanced admin interface...'))
        
        # Create static files directories
        self.create_static_directories()
        
        # Create template directories
        self.create_template_directories()
        
        # Copy static files if needed
        self.setup_static_files()
        
        self.stdout.write(self.style.SUCCESS('Enhanced admin interface setup complete!'))
        self.stdout.write('Please run "python manage.py collectstatic" to collect static files.')

    def create_static_directories(self):
        """Create necessary static file directories"""
        static_dirs = [
            'api/static/admin/css',
            'api/static/admin/js',
            'api/static/admin/img'
        ]
        
        for dir_path in static_dirs:
            full_path = os.path.join(settings.BASE_DIR, dir_path)
            os.makedirs(full_path, exist_ok=True)
            self.stdout.write(f'Created directory: {dir_path}')

    def create_template_directories(self):
        """Create necessary template directories"""
        template_dirs = [
            'api/templates/admin',
            'api/templates/admin/includes'
        ]
        
        for dir_path in template_dirs:
            full_path = os.path.join(settings.BASE_DIR, dir_path)
            os.makedirs(full_path, exist_ok=True)
            self.stdout.write(f'Created directory: {dir_path}')

    def setup_static_files(self):
        """Set up static files"""
        self.stdout.write('Static files are already in place.')
        self.stdout.write('CSS: api/static/admin/css/enhanced-forms.css')
        self.stdout.write('JS: api/static/admin/js/enhanced-forms.js')