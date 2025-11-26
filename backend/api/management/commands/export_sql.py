"""
Django management command to export database data as SQL
Usage: python manage.py export_sql [options]
"""

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection
from django.apps import apps
import os
import sys
from io import StringIO

class Command(BaseCommand):
    help = 'Export database data as SQL dump'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='database_dump.sql',
            help='Output SQL file name (default: database_dump.sql)'
        )
        parser.add_argument(
            '--tables',
            type=str,
            nargs='*',
            help='Specific tables to export (default: all tables)'
        )
        parser.add_argument(
            '--data-only',
            action='store_true',
            help='Export data only (no schema)'
        )
        parser.add_argument(
            '--schema-only',
            action='store_true',
            help='Export schema only (no data)'
        )
        
    def handle(self, *args, **options):
        output_file = options['output']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting SQL export to {output_file}...')
        )
        
        try:
            # Get database connection info
            db_settings = connection.settings_dict
            
            if db_settings['ENGINE'] == 'django.db.backends.postgresql':
                self.export_postgresql(output_file, options)
            elif db_settings['ENGINE'] == 'django.db.backends.sqlite3':
                self.export_sqlite(output_file, options)
            else:
                self.stdout.write(
                    self.style.ERROR(f'Unsupported database engine: {db_settings["ENGINE"]}')
                )
                return
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Export failed: {str(e)}')
            )
            
    def export_postgresql(self, output_file, options):
        """Export PostgreSQL database"""
        db_settings = connection.settings_dict
        
        # Build pg_dump command
        cmd_parts = ['pg_dump']
        
        if options['data_only']:
            cmd_parts.append('--data-only')
        elif options['schema_only']:
            cmd_parts.append('--schema-only')
        
        # Add connection parameters
        cmd_parts.extend([
            f"--host={db_settings['HOST']}",
            f"--port={db_settings['PORT']}",
            f"--username={db_settings['USER']}",
            f"--dbname={db_settings['NAME']}",
            '--no-password',
            '--verbose',
            '--clean',
            '--no-acl',
            '--no-owner'
        ])
        
        # Add specific tables if specified
        if options['tables']:
            for table in options['tables']:
                cmd_parts.extend(['--table', table])
        
        # Add output file
        cmd_parts.extend(['--file', output_file])
        
        # Set password environment variable
        env = os.environ.copy()
        env['PGPASSWORD'] = db_settings['PASSWORD']
        
        self.stdout.write(f'Running: {" ".join(cmd_parts)}')
        
        # Execute pg_dump
        import subprocess
        try:
            result = subprocess.run(
                cmd_parts,
                env=env,
                capture_output=True,
                text=True,
                check=True
            )
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ PostgreSQL dump exported to {output_file}')
            )
            
            if result.stderr:
                self.stdout.write(f'Warnings: {result.stderr}')
                
        except subprocess.CalledProcessError as e:
            self.stdout.write(
                self.style.ERROR(f'pg_dump failed: {e.stderr}')
            )
            
    def export_sqlite(self, output_file, options):
        """Export SQLite database"""
        db_settings = connection.settings_dict
        db_path = db_settings['NAME']
        
        if not os.path.exists(db_path):
            self.stdout.write(
                self.style.ERROR(f'SQLite database not found: {db_path}')
            )
            return
        
        # Use sqlite3 command to dump
        import subprocess
        
        cmd_parts = ['sqlite3', db_path, '.dump']
        
        try:
            with open(output_file, 'w') as f:
                result = subprocess.run(
                    cmd_parts,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=True
                )
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ SQLite dump exported to {output_file}')
            )
            
        except subprocess.CalledProcessError as e:
            self.stdout.write(
                self.style.ERROR(f'sqlite3 dump failed: {e.stderr}')
            )
            
    def export_django_fixtures(self, output_file):
        """Export as Django fixtures (JSON format)"""
        try:
            # Get all models
            all_models = []
            for app_config in apps.get_app_configs():
                if app_config.label in ['api', 'auth', 'contenttypes', 'admin']:
                    for model in app_config.get_models():
                        all_models.append(f'{app_config.label}.{model._meta.model_name}')
            
            # Export fixtures
            with open(output_file.replace('.sql', '.json'), 'w') as f:
                call_command('dumpdata', *all_models, stdout=f, indent=2)
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ Django fixtures exported to {output_file.replace(".sql", ".json")}')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Fixture export failed: {str(e)}')
            )