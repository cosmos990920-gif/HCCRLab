"""
Management command to check migration status for enhanced reservation system
"""
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


class Command(BaseCommand):
    help = 'Check migration status for enhanced reservation system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--show-unapplied',
            action='store_true',
            help='Show only unapplied migrations',
        )
        
        parser.add_argument(
            '--app',
            type=str,
            default='api',
            help='App name to check migrations for (default: api)',
        )

    def handle(self, *args, **options):
        app_name = options['app']
        show_unapplied = options['show_unapplied']
        
        self.stdout.write(f'Checking migration status for app: {app_name}')
        
        # Check migration status
        self.check_migration_status(app_name, show_unapplied)
        
        # Check specific enhanced reservation migrations
        self.check_enhanced_migrations()
        
        # Verify database state
        self.verify_database_state()

    def check_migration_status(self, app_name, show_unapplied_only=False):
        """Check overall migration status"""
        self.stdout.write('Checking migration status...')
        
        executor = MigrationExecutor(connection)
        
        # Get migration plan
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if plan:
            self.stdout.write(self.style.WARNING(f'Found {len(plan)} unapplied migrations:'))
            for migration, backwards in plan:
                if migration.app_label == app_name or not show_unapplied_only:
                    direction = 'REVERSE' if backwards else 'APPLY'
                    self.stdout.write(f'  {direction}: {migration.app_label}.{migration.name}')
        else:
            self.stdout.write(self.style.SUCCESS('All migrations are applied'))
        
        # Show applied migrations for the app
        if not show_unapplied_only:
            self.show_applied_migrations(app_name)

    def show_applied_migrations(self, app_name):
        """Show applied migrations for the specified app"""
        self.stdout.write(f'\nApplied migrations for {app_name}:')
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT app, name, applied 
                FROM django_migrations 
                WHERE app = %s 
                ORDER BY applied DESC
            """, [app_name])
            
            migrations = cursor.fetchall()
            
            if migrations:
                for app, name, applied in migrations:
                    self.stdout.write(f'  ✓ {name} (applied: {applied})')
            else:
                self.stdout.write(f'  No migrations found for app: {app_name}')

    def check_enhanced_migrations(self):
        """Check specific enhanced reservation system migrations"""
        self.stdout.write('\nChecking enhanced reservation system migrations...')
        
        required_migrations = [
            '0007_add_enhanced_reservation_models',
        ]
        
        with connection.cursor() as cursor:
            for migration_name in required_migrations:
                cursor.execute("""
                    SELECT 1 FROM django_migrations 
                    WHERE app = 'api' AND name = %s
                """, [migration_name])
                
                if cursor.fetchone():
                    self.stdout.write(f'  ✓ {migration_name} - Applied')
                else:
                    self.stdout.write(
                        self.style.ERROR(f'  ✗ {migration_name} - NOT Applied')
                    )

    def verify_database_state(self):
        """Verify database state matches expected schema"""
        self.stdout.write('\nVerifying database state...')
        
        with connection.cursor() as cursor:
            # Check if enhanced tables exist
            enhanced_tables = [
                'api_venue',
                'api_enhanced_reservation', 
                'api_computer_rental'
            ]
            
            for table_name in enhanced_tables:
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_schema = 'public' 
                        AND table_name = %s
                    )
                """, [table_name])
                
                exists = cursor.fetchone()[0]
                
                if exists:
                    # Get row count
                    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
                    count = cursor.fetchone()[0]
                    self.stdout.write(f'  ✓ {table_name} exists ({count} rows)')
                else:
                    self.stdout.write(
                        self.style.ERROR(f'  ✗ {table_name} does not exist')
                    )
            
            # Check for required indexes
            self.check_required_indexes(cursor)
            
            # Check for foreign key constraints
            self.check_foreign_keys(cursor)

    def check_required_indexes(self, cursor):
        """Check if required indexes exist"""
        self.stdout.write('\nChecking required indexes...')
        
        required_indexes = [
            ('api_venue', 'api_venue_pkey'),
            ('api_venue', 'api_venue_locatio_71fa6e_idx'),
            ('api_venue', 'api_venue_number_3185ec_idx'),
            ('api_enhanced_reservation', 'api_enhanced_reservation_pkey'),
            ('api_enhanced_reservation', 'api_enhance_workflo_c49588_idx'),
            ('api_computer_rental', 'api_computer_rental_pkey'),
            ('api_computer_rental', 'api_compute_user_id_4efef1_idx'),
        ]
        
        for table_name, index_name in required_indexes:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM pg_indexes 
                    WHERE tablename = %s AND indexname = %s
                )
            """, [table_name, index_name])
            
            exists = cursor.fetchone()[0]
            
            if exists:
                self.stdout.write(f'  ✓ Index {index_name} exists')
            else:
                self.stdout.write(
                    self.style.WARNING(f'  ⚠ Index {index_name} missing')
                )

    def check_foreign_keys(self, cursor):
        """Check if foreign key constraints exist"""
        self.stdout.write('\nChecking foreign key constraints...')
        
        # Check foreign keys for enhanced tables
        cursor.execute("""
            SELECT 
                tc.table_name,
                tc.constraint_name,
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_name IN ('api_venue', 'api_enhanced_reservation', 'api_computer_rental')
            ORDER BY tc.table_name, tc.constraint_name;
        """)
        
        foreign_keys = cursor.fetchall()
        
        if foreign_keys:
            for table, constraint, column, foreign_table, foreign_column in foreign_keys:
                self.stdout.write(
                    f'  ✓ {table}.{column} → {foreign_table}.{foreign_column}'
                )
        else:
            self.stdout.write('  No foreign key constraints found')

    def add_arguments(self, parser):
        super().add_arguments(parser)
        
        parser.add_argument(
            '--fix-missing',
            action='store_true',
            help='Attempt to fix missing migrations by running migrate command',
        )

    def handle(self, *args, **options):
        app_name = options['app']
        show_unapplied = options['show_unapplied']
        fix_missing = options.get('fix_missing', False)
        
        self.stdout.write(f'Checking migration status for app: {app_name}')
        
        # Check migration status
        self.check_migration_status(app_name, show_unapplied)
        
        # Check specific enhanced reservation migrations
        self.check_enhanced_migrations()
        
        # Verify database state
        self.verify_database_state()
        
        # Suggest fixes if needed
        if fix_missing:
            self.suggest_fixes()

    def suggest_fixes(self):
        """Suggest fixes for common migration issues"""
        self.stdout.write('\nSuggested fixes:')
        
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if plan:
            self.stdout.write('To apply missing migrations, run:')
            self.stdout.write('  python manage.py migrate')
        
        # Check if makemigrations is needed
        from django.core.management import call_command
        from io import StringIO
        
        try:
            output = StringIO()
            call_command('makemigrations', '--dry-run', stdout=output)
            output_str = output.getvalue()
            
            if 'No changes detected' not in output_str:
                self.stdout.write('\nModel changes detected. Run:')
                self.stdout.write('  python manage.py makemigrations')
                self.stdout.write('  python manage.py migrate')
        except Exception as e:
            self.stdout.write(f'Could not check for model changes: {e}')
        
        self.stdout.write('\nTo load sample data, run:')
        self.stdout.write('  python manage.py load_enhanced_sample_data')
        
        self.stdout.write('\nTo validate the system, run:')
        self.stdout.write('  python manage.py validate_enhanced_models --verbose')