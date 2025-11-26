#!/usr/bin/env python
"""
Comprehensive database setup script for enhanced reservation system
This script handles all aspects of task 1.5: 创建和应用数据库迁移

Usage:
    python setup_enhanced_database.py [--reset] [--sample-data] [--validate]
"""

import os
import sys
import django
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from django.core.management import call_command
from django.db import connection
from django.utils import timezone
import argparse


class EnhancedDatabaseSetup:
    """Enhanced database setup manager"""
    
    def __init__(self, verbose=True):
        self.verbose = verbose
        
    def log(self, message, style='INFO'):
        """Log message with timestamp"""
        if self.verbose:
            timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            styles = {
                'INFO': '\033[94m',      # Blue
                'SUCCESS': '\033[92m',   # Green  
                'WARNING': '\033[93m',   # Yellow
                'ERROR': '\033[91m',     # Red
                'ENDC': '\033[0m'        # End color
            }
            
            color = styles.get(style, styles['INFO'])
            print(f"{color}[{timestamp}] {message}{styles['ENDC']}")
    
    def check_database_connection(self):
        """Check if database connection is working"""
        self.log("Checking database connection...")
        
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                if result[0] == 1:
                    self.log("Database connection successful", 'SUCCESS')
                    return True
        except Exception as e:
            self.log(f"Database connection failed: {e}", 'ERROR')
            return False
    
    def check_existing_migrations(self):
        """Check what migrations are already applied"""
        self.log("Checking existing migrations...")
        
        try:
            call_command('check_migration_status', verbosity=0)
            return True
        except Exception as e:
            self.log(f"Error checking migrations: {e}", 'WARNING')
            return False
    
    def apply_migrations(self):
        """Apply all pending migrations"""
        self.log("Applying database migrations...")
        
        try:
            # First, check if there are any pending migrations
            call_command('showmigrations', verbosity=0)
            
            # Apply migrations
            call_command('migrate', verbosity=1 if self.verbose else 0)
            
            self.log("Migrations applied successfully", 'SUCCESS')
            return True
            
        except Exception as e:
            self.log(f"Error applying migrations: {e}", 'ERROR')
            return False
    
    def create_database_indexes(self):
        """Create optimized database indexes"""
        self.log("Creating database indexes...")
        
        try:
            call_command('optimize_database_indexes', verbosity=1 if self.verbose else 0)
            self.log("Database indexes created successfully", 'SUCCESS')
            return True
            
        except Exception as e:
            self.log(f"Error creating indexes: {e}", 'WARNING')
            return False
    
    def validate_database_structure(self):
        """Validate database structure and integrity"""
        self.log("Validating database structure...")
        
        try:
            call_command('validate_enhanced_models', 
                        verbose=self.verbose, 
                        fix_issues=True,
                        verbosity=1 if self.verbose else 0)
            
            self.log("Database validation completed", 'SUCCESS')
            return True
            
        except Exception as e:
            self.log(f"Error during validation: {e}", 'WARNING')
            return False
    
    def load_sample_data(self):
        """Load sample data for development and testing"""
        self.log("Loading sample data...")
        
        try:
            # Load basic sample data first (if not already loaded)
            try:
                call_command('load_sample_data', verbosity=0)
            except:
                pass  # May already exist
            
            # Load enhanced sample data
            call_command('load_enhanced_sample_data', 
                        clear=False,
                        verbosity=1 if self.verbose else 0)
            
            self.log("Sample data loaded successfully", 'SUCCESS')
            return True
            
        except Exception as e:
            self.log(f"Error loading sample data: {e}", 'WARNING')
            return False
    
    def reset_database(self):
        """Reset database (WARNING: This will delete all data)"""
        self.log("RESETTING DATABASE - ALL DATA WILL BE LOST!", 'WARNING')
        
        response = input("Are you sure you want to reset the database? (yes/no): ")
        if response.lower() != 'yes':
            self.log("Database reset cancelled", 'INFO')
            return False
        
        try:
            # Reset migrations
            call_command('migrate', 'api', 'zero', verbosity=0)
            
            # Apply all migrations again
            call_command('migrate', verbosity=0)
            
            self.log("Database reset completed", 'SUCCESS')
            return True
            
        except Exception as e:
            self.log(f"Error resetting database: {e}", 'ERROR')
            return False
    
    def show_database_status(self):
        """Show current database status"""
        self.log("Database Status Summary:")
        self.log("=" * 50)
        
        try:
            with connection.cursor() as cursor:
                # Count records in enhanced tables
                tables = [
                    ('api_venue', 'Venues'),
                    ('api_enhanced_reservation', 'Enhanced Reservations'),
                    ('api_computer_rental', 'Computer Rentals'),
                    ('api_reservation', 'Basic Reservations'),
                    ('api_device', 'Devices'),
                    ('api_user', 'Users'),
                ]
                
                for table_name, display_name in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        count = cursor.fetchone()[0]
                        self.log(f"{display_name}: {count} records")
                    except Exception:
                        self.log(f"{display_name}: Table not found", 'WARNING')
                
        except Exception as e:
            self.log(f"Error getting database status: {e}", 'ERROR')
    
    def run_full_setup(self, reset=False, sample_data=True, validate=True):
        """Run complete database setup process"""
        self.log("Starting Enhanced Database Setup", 'SUCCESS')
        self.log("=" * 60)
        
        # Step 1: Check database connection
        if not self.check_database_connection():
            self.log("Setup failed: Cannot connect to database", 'ERROR')
            return False
        
        # Step 2: Reset database if requested
        if reset:
            if not self.reset_database():
                self.log("Setup failed: Database reset failed", 'ERROR')
                return False
        
        # Step 3: Check existing migrations
        self.check_existing_migrations()
        
        # Step 4: Apply migrations
        if not self.apply_migrations():
            self.log("Setup failed: Migration application failed", 'ERROR')
            return False
        
        # Step 5: Create database indexes
        self.create_database_indexes()
        
        # Step 6: Validate database structure
        if validate:
            self.validate_database_structure()
        
        # Step 7: Load sample data
        if sample_data:
            self.load_sample_data()
        
        # Step 8: Show final status
        self.show_database_status()
        
        self.log("Enhanced Database Setup Completed Successfully!", 'SUCCESS')
        self.log("=" * 60)
        
        # Show next steps
        self.log("Next Steps:")
        self.log("1. Start the development server: python manage.py runserver")
        self.log("2. Access admin panel: http://localhost:8000/admin/")
        self.log("3. Test API endpoints: http://localhost:8000/api/")
        self.log("4. Run tests: python manage.py test")
        
        return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Enhanced Database Setup for Robot Warehouse Manager'
    )
    
    parser.add_argument(
        '--reset',
        action='store_true',
        help='Reset database (WARNING: Deletes all data)'
    )
    
    parser.add_argument(
        '--no-sample-data',
        action='store_true',
        help='Skip loading sample data'
    )
    
    parser.add_argument(
        '--no-validate',
        action='store_true',
        help='Skip database validation'
    )
    
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Reduce output verbosity'
    )
    
    args = parser.parse_args()
    
    # Create setup manager
    setup = EnhancedDatabaseSetup(verbose=not args.quiet)
    
    # Run setup
    success = setup.run_full_setup(
        reset=args.reset,
        sample_data=not args.no_sample_data,
        validate=not args.no_validate
    )
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()