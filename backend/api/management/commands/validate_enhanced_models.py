"""
Management command to validate enhanced reservation system models and data integrity
"""
from django.core.management.base import BaseCommand
from django.db import connection, models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta

from api.models import (
    Venue, EnhancedReservation, ComputerRental, 
    Reservation, Device, Location, User
)


class Command(BaseCommand):
    help = 'Validate enhanced reservation system models and data integrity'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fix-issues',
            action='store_true',
            help='Attempt to fix data integrity issues',
        )
        
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed validation results',
        )

    def handle(self, *args, **options):
        self.verbose = options['verbose']
        self.fix_issues = options['fix_issues']
        
        self.stdout.write('Validating enhanced reservation system...')
        
        # Validate database schema
        self.validate_database_schema()
        
        # Validate model relationships
        self.validate_model_relationships()
        
        # Validate business logic constraints
        self.validate_business_constraints()
        
        # Validate data integrity
        self.validate_data_integrity()
        
        self.stdout.write(self.style.SUCCESS('Validation completed'))

    def validate_database_schema(self):
        """Validate database schema matches model definitions"""
        self.stdout.write('Validating database schema...')
        
        with connection.cursor() as cursor:
            # Check if all required tables exist
            required_tables = [
                'api_venue',
                'api_enhanced_reservation',
                'api_computer_rental'
            ]
            
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN %s
            """, [tuple(required_tables)])
            
            existing_tables = [row[0] for row in cursor.fetchall()]
            missing_tables = set(required_tables) - set(existing_tables)
            
            if missing_tables:
                self.stdout.write(
                    self.style.ERROR(f'Missing tables: {", ".join(missing_tables)}')
                )
                self.stdout.write('Please run migrations: python manage.py migrate')
                return False
            else:
                self.stdout.write(self.style.SUCCESS('All required tables exist'))
            
            # Check required columns for each table
            self.validate_table_columns(cursor)
            
            # Check indexes
            self.validate_indexes(cursor)
        
        return True

    def validate_table_columns(self, cursor):
        """Validate required columns exist in tables"""
        table_columns = {
            'api_venue': [
                'id', 'name', 'number', 'description', 'location_id',
                'is_active', 'capacity', 'created_at', 'updated_at'
            ],
            'api_enhanced_reservation': [
                'id', 'reservation_id', 'venue_id', 'workflow_status',
                'created_within_24h', 'approval_notes', 'approved_at',
                'approved_by_id', 'created_at', 'updated_at'
            ],
            'api_computer_rental': [
                'id', 'user_id', 'computer_type', 'specifications',
                'start_date', 'end_date', 'purpose', 'delivery_method',
                'daily_rate', 'total_cost', 'deposit', 'status',
                'created_at', 'updated_at'
            ]
        }
        
        for table_name, required_columns in table_columns.items():
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = %s
            """, [table_name])
            
            existing_columns = [row[0] for row in cursor.fetchall()]
            missing_columns = set(required_columns) - set(existing_columns)
            
            if missing_columns:
                self.stdout.write(
                    self.style.ERROR(
                        f'Table {table_name} missing columns: {", ".join(missing_columns)}'
                    )
                )
            elif self.verbose:
                self.stdout.write(f'Table {table_name}: All required columns present')

    def validate_indexes(self, cursor):
        """Validate required indexes exist"""
        required_indexes = [
            ('api_venue', 'api_venue_locatio_71fa6e_idx'),
            ('api_venue', 'api_venue_number_3185ec_idx'),
            ('api_enhanced_reservation', 'api_enhance_workflo_c49588_idx'),
            ('api_enhanced_reservation', 'api_enhance_venue_i_1ef820_idx'),
            ('api_computer_rental', 'api_compute_user_id_4efef1_idx'),
            ('api_computer_rental', 'api_compute_status_1fa51d_idx'),
        ]
        
        for table_name, index_name in required_indexes:
            cursor.execute("""
                SELECT 1 FROM pg_indexes 
                WHERE tablename = %s AND indexname = %s
            """, [table_name, index_name])
            
            if not cursor.fetchone():
                self.stdout.write(
                    self.style.WARNING(f'Missing index: {index_name} on {table_name}')
                )
            elif self.verbose:
                self.stdout.write(f'Index {index_name} exists')

    def validate_model_relationships(self):
        """Validate model relationships and foreign keys"""
        self.stdout.write('Validating model relationships...')
        
        issues_found = 0
        
        # Validate Venue -> Location relationship
        venues_without_location = Venue.objects.filter(location__isnull=True).count()
        if venues_without_location > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {venues_without_location} venues without location')
            )
            issues_found += venues_without_location
        
        # Validate EnhancedReservation -> Reservation relationship
        enhanced_without_reservation = EnhancedReservation.objects.filter(
            reservation__isnull=True
        ).count()
        if enhanced_without_reservation > 0:
            self.stdout.write(
                self.style.ERROR(
                    f'Found {enhanced_without_reservation} enhanced reservations without base reservation'
                )
            )
            issues_found += enhanced_without_reservation
        
        # Validate EnhancedReservation -> Venue relationship (optional)
        enhanced_with_venue = EnhancedReservation.objects.filter(
            venue__isnull=False
        ).count()
        if self.verbose:
            self.stdout.write(f'{enhanced_with_venue} enhanced reservations have venue assigned')
        
        # Validate ComputerRental -> User relationship
        rentals_without_user = ComputerRental.objects.filter(user__isnull=True).count()
        if rentals_without_user > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {rentals_without_user} computer rentals without user')
            )
            issues_found += rentals_without_user
        
        if issues_found == 0:
            self.stdout.write(self.style.SUCCESS('All model relationships are valid'))
        else:
            self.stdout.write(
                self.style.ERROR(f'Found {issues_found} relationship issues')
            )

    def validate_business_constraints(self):
        """Validate business logic constraints"""
        self.stdout.write('Validating business constraints...')
        
        issues_found = 0
        
        # Validate venue capacity constraints
        venues_with_invalid_capacity = Venue.objects.filter(capacity__lt=1).count()
        if venues_with_invalid_capacity > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {venues_with_invalid_capacity} venues with invalid capacity')
            )
            issues_found += venues_with_invalid_capacity
        
        # Validate 24-hour reservation constraint
        now = timezone.now()
        max_advance_time = now + timedelta(hours=24)
        
        future_reservations = EnhancedReservation.objects.filter(
            reservation__start_time__gt=max_advance_time,
            created_within_24h=True
        ).count()
        
        if future_reservations > 0:
            self.stdout.write(
                self.style.WARNING(
                    f'Found {future_reservations} reservations marked as within 24h but scheduled beyond limit'
                )
            )
            if self.fix_issues:
                EnhancedReservation.objects.filter(
                    reservation__start_time__gt=max_advance_time,
                    created_within_24h=True
                ).update(created_within_24h=False)
                self.stdout.write('Fixed 24-hour constraint violations')
        
        # Validate computer rental date constraints
        invalid_rental_dates = ComputerRental.objects.filter(
            end_date__lte=models.F('start_date')
        ).count()
        
        if invalid_rental_dates > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {invalid_rental_dates} computer rentals with invalid date ranges')
            )
            issues_found += invalid_rental_dates
        
        # Validate workflow status transitions
        invalid_workflow_statuses = EnhancedReservation.objects.exclude(
            workflow_status__in=[choice[0] for choice in EnhancedReservation.WORKFLOW_STATUS_CHOICES]
        ).count()
        
        if invalid_workflow_statuses > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {invalid_workflow_statuses} enhanced reservations with invalid workflow status')
            )
            issues_found += invalid_workflow_statuses
        
        if issues_found == 0:
            self.stdout.write(self.style.SUCCESS('All business constraints are valid'))
        else:
            self.stdout.write(
                self.style.ERROR(f'Found {issues_found} business constraint violations')
            )

    def validate_data_integrity(self):
        """Validate data integrity and consistency"""
        self.stdout.write('Validating data integrity...')
        
        # Check for orphaned enhanced reservations
        orphaned_enhanced = EnhancedReservation.objects.filter(
            reservation__isnull=True
        ).count()
        
        if orphaned_enhanced > 0:
            self.stdout.write(
                self.style.ERROR(f'Found {orphaned_enhanced} orphaned enhanced reservations')
            )
            if self.fix_issues:
                EnhancedReservation.objects.filter(reservation__isnull=True).delete()
                self.stdout.write('Deleted orphaned enhanced reservations')
        
        # Check for duplicate venue numbers within same location
        duplicate_venues = Venue.objects.values('location', 'number').annotate(
            count=models.Count('id')
        ).filter(count__gt=1)
        
        if duplicate_venues.exists():
            self.stdout.write(
                self.style.ERROR(f'Found duplicate venue numbers: {list(duplicate_venues)}')
            )
        
        # Check for computer rentals with missing cost calculation
        rentals_with_zero_cost = ComputerRental.objects.filter(
            total_cost=0,
            daily_rate__gt=0
        ).count()
        
        if rentals_with_zero_cost > 0:
            self.stdout.write(
                self.style.WARNING(f'Found {rentals_with_zero_cost} rentals with zero total cost')
            )
            if self.fix_issues:
                for rental in ComputerRental.objects.filter(total_cost=0, daily_rate__gt=0):
                    rental.save()  # This will trigger cost recalculation
                self.stdout.write('Recalculated rental costs')
        
        # Validate JSON field integrity
        self.validate_json_fields()
        
        self.stdout.write(self.style.SUCCESS('Data integrity validation completed'))

    def validate_json_fields(self):
        """Validate JSON field data integrity"""
        if self.verbose:
            self.stdout.write('Validating JSON fields...')
        
        # Check computer rental specifications
        invalid_specs = 0
        for rental in ComputerRental.objects.all():
            try:
                if not isinstance(rental.specifications, dict):
                    invalid_specs += 1
                    if self.fix_issues:
                        rental.specifications = {}
                        rental.save()
            except (TypeError, ValueError):
                invalid_specs += 1
                if self.fix_issues:
                    rental.specifications = {}
                    rental.save()
        
        if invalid_specs > 0:
            self.stdout.write(
                self.style.WARNING(f'Found {invalid_specs} rentals with invalid specifications JSON')
            )
            if self.fix_issues:
                self.stdout.write('Fixed invalid JSON specifications')
        elif self.verbose:
            self.stdout.write('All JSON fields are valid')