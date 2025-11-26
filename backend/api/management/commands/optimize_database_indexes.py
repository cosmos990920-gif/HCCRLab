"""
Management command to optimize database indexes for enhanced reservation system
"""
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Optimize database indexes for enhanced reservation system performance'

    def handle(self, *args, **options):
        self.stdout.write('Optimizing database indexes...')
        
        with connection.cursor() as cursor:
            # Check existing indexes
            self.check_existing_indexes(cursor)
            
            # Create additional performance indexes if needed
            self.create_performance_indexes(cursor)
            
            # Analyze table statistics
            self.analyze_tables(cursor)
        
        self.stdout.write(self.style.SUCCESS('Database optimization completed'))

    def check_existing_indexes(self, cursor):
        """Check existing indexes on enhanced models"""
        self.stdout.write('Checking existing indexes...')
        
        # Check indexes on api_venue table
        cursor.execute("""
            SELECT indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename = 'api_venue'
            ORDER BY indexname;
        """)
        
        venue_indexes = cursor.fetchall()
        self.stdout.write(f'Found {len(venue_indexes)} indexes on api_venue table:')
        for index_name, index_def in venue_indexes:
            self.stdout.write(f'  - {index_name}')
        
        # Check indexes on api_enhanced_reservation table
        cursor.execute("""
            SELECT indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename = 'api_enhanced_reservation'
            ORDER BY indexname;
        """)
        
        enhanced_res_indexes = cursor.fetchall()
        self.stdout.write(f'Found {len(enhanced_res_indexes)} indexes on api_enhanced_reservation table:')
        for index_name, index_def in enhanced_res_indexes:
            self.stdout.write(f'  - {index_name}')
        
        # Check indexes on api_computer_rental table
        cursor.execute("""
            SELECT indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename = 'api_computer_rental'
            ORDER BY indexname;
        """)
        
        rental_indexes = cursor.fetchall()
        self.stdout.write(f'Found {len(rental_indexes)} indexes on api_computer_rental table:')
        for index_name, index_def in rental_indexes:
            self.stdout.write(f'  - {index_name}')

    def create_performance_indexes(self, cursor):
        """Create additional performance indexes"""
        self.stdout.write('Creating additional performance indexes...')
        
        # Additional indexes for venue availability queries
        performance_indexes = [
            # Venue availability queries
            {
                'name': 'idx_venue_availability_lookup',
                'table': 'api_venue',
                'columns': 'location_id, is_active, capacity',
                'description': 'Optimize venue availability lookups'
            },
            
            # Enhanced reservation workflow queries
            {
                'name': 'idx_enhanced_reservation_workflow_time',
                'table': 'api_enhanced_reservation',
                'columns': 'workflow_status, created_at, venue_id',
                'description': 'Optimize workflow status queries with time filtering'
            },
            
            # Computer rental availability queries
            {
                'name': 'idx_computer_rental_availability',
                'table': 'api_computer_rental',
                'columns': 'computer_type, status, start_date, end_date',
                'description': 'Optimize computer availability queries'
            },
            
            # Time-based reservation queries
            {
                'name': 'idx_reservation_time_range',
                'table': 'api_reservation',
                'columns': 'device_id, status, start_time, end_time',
                'description': 'Optimize time-based reservation conflict checks'
            },
            
            # User activity queries
            {
                'name': 'idx_enhanced_reservation_user_status',
                'table': 'api_enhanced_reservation',
                'columns': 'reservation_id, workflow_status',
                'description': 'Optimize user reservation status queries'
            },
        ]
        
        for index in performance_indexes:
            try:
                # Check if index already exists
                cursor.execute("""
                    SELECT 1 FROM pg_indexes 
                    WHERE indexname = %s
                """, [index['name']])
                
                if cursor.fetchone():
                    self.stdout.write(f'Index {index["name"]} already exists, skipping...')
                    continue
                
                # Create the index
                sql = f"""
                    CREATE INDEX CONCURRENTLY IF NOT EXISTS {index['name']} 
                    ON {index['table']} ({index['columns']})
                """
                
                cursor.execute(sql)
                self.stdout.write(f'Created index: {index["name"]} - {index["description"]}')
                
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(f'Failed to create index {index["name"]}: {str(e)}')
                )

    def analyze_tables(self, cursor):
        """Analyze tables to update statistics"""
        self.stdout.write('Analyzing table statistics...')
        
        tables_to_analyze = [
            'api_venue',
            'api_enhanced_reservation', 
            'api_computer_rental',
            'api_reservation',
            'api_device',
            'api_location'
        ]
        
        for table in tables_to_analyze:
            try:
                cursor.execute(f'ANALYZE {table}')
                self.stdout.write(f'Analyzed table: {table}')
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(f'Failed to analyze table {table}: {str(e)}')
                )

    def add_arguments(self, parser):
        parser.add_argument(
            '--show-stats',
            action='store_true',
            help='Show detailed table statistics',
        )
        
        if hasattr(parser, 'show_stats') and parser.show_stats:
            self.show_table_statistics()

    def show_table_statistics(self):
        """Show detailed table statistics"""
        self.stdout.write('Showing table statistics...')
        
        with connection.cursor() as cursor:
            # Get table sizes
            cursor.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    attname,
                    n_distinct,
                    correlation
                FROM pg_stats 
                WHERE schemaname = 'public' 
                AND tablename IN ('api_venue', 'api_enhanced_reservation', 'api_computer_rental')
                ORDER BY tablename, attname;
            """)
            
            stats = cursor.fetchall()
            
            current_table = None
            for schema, table, column, n_distinct, correlation in stats:
                if table != current_table:
                    self.stdout.write(f'\nTable: {table}')
                    current_table = table
                
                self.stdout.write(f'  {column}: distinct={n_distinct}, correlation={correlation}')