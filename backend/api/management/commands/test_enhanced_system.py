"""
Management command to test enhanced reservation system functionality
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from api.models import (
    Location, DeviceCategory, Device, Venue, 
    Reservation, EnhancedReservation, ComputerRental
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Test enhanced reservation system functionality'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-test-data',
            action='store_true',
            help='Create test data for enhanced system',
        )
        
        parser.add_argument(
            '--test-workflows',
            action='store_true',
            help='Test workflow transitions',
        )
        
        parser.add_argument(
            '--test-validations',
            action='store_true',
            help='Test validation logic',
        )

    def handle(self, *args, **options):
        self.stdout.write('Testing Enhanced Reservation System...')
        
        if options['create_test_data']:
            self.create_test_data()
        
        if options['test_workflows']:
            self.test_workflows()
        
        if options['test_validations']:
            self.test_validations()
        
        # Run basic functionality tests
        self.test_basic_functionality()
        
        self.stdout.write(self.style.SUCCESS('Enhanced system testing completed'))

    def create_test_data(self):
        """Create comprehensive test data"""
        self.stdout.write('Creating test data...')
        
        # Create test user
        user, created = User.objects.get_or_create(
            username='test_enhanced_user',
            defaults={
                'email': 'test@cardiff.ac.uk',
                'first_name': 'Test',
                'last_name': 'User',
                'user_type': 'student'
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
        
        # Create location
        location, created = Location.objects.get_or_create(
            name='Test Lab',
            defaults={
                'building': 'Test Building',
                'room': 'Room 101',
                'description': 'Test laboratory for enhanced reservation system'
            }
        )
        
        # Create venues
        for i in range(1, 4):
            venue, created = Venue.objects.get_or_create(
                location=location,
                number=i,
                defaults={
                    'name': f'Test Venue {i}',
                    'description': f'Test venue {i} for enhanced reservations',
                    'capacity': 2 if i == 1 else 1,
                    'is_active': True
                }
            )
            if created:
                self.stdout.write(f'Created venue: {venue.name}')
        
        # Create device category and device
        category, created = DeviceCategory.objects.get_or_create(
            name='Test Robots',
            defaults={'description': 'Test robotic devices'}
        )
        
        device, created = Device.objects.get_or_create(
            name='Test Robot ARM',
            defaults={
                'description': 'Test robotic arm for enhanced reservations',
                'category': category,
                'location': location,
                'status': 'available',
                'condition': 'good',
                'is_active': True
            }
        )
        
        self.stdout.write('Test data creation completed')

    def test_basic_functionality(self):
        """Test basic model functionality"""
        self.stdout.write('Testing basic functionality...')
        
        # Test Venue model
        venues = Venue.objects.all()
        self.stdout.write(f'Found {venues.count()} venues')
        
        for venue in venues[:3]:  # Test first 3 venues
            self.stdout.write(f'Venue: {venue.name}')
            self.stdout.write(f'  - Usage: {venue.get_usage_percentage()}%')
            self.stdout.write(f'  - Available: {venue.is_available_at_time(timezone.now(), timezone.now() + timedelta(hours=1))}')
        
        # Test EnhancedReservation model
        enhanced_reservations = EnhancedReservation.objects.all()
        self.stdout.write(f'Found {enhanced_reservations.count()} enhanced reservations')
        
        for enhanced_res in enhanced_reservations[:3]:  # Test first 3
            self.stdout.write(f'Enhanced Reservation: {enhanced_res.id}')
            self.stdout.write(f'  - Workflow Status: {enhanced_res.workflow_status}')
            self.stdout.write(f'  - Progress: {enhanced_res.get_workflow_progress()}%')
            self.stdout.write(f'  - Can Select Venue: {enhanced_res.can_select_venue()}')
        
        # Test ComputerRental model
        rentals = ComputerRental.objects.all()
        self.stdout.write(f'Found {rentals.count()} computer rentals')
        
        for rental in rentals[:3]:  # Test first 3
            self.stdout.write(f'Computer Rental: {rental.id}')
            self.stdout.write(f'  - Type: {rental.get_computer_type_display()}')
            self.stdout.write(f'  - Duration: {rental.get_rental_duration_days()} days')
            self.stdout.write(f'  - Is Overdue: {rental.is_overdue()}')
            self.stdout.write(f'  - Can Return: {rental.can_be_returned()}')

    def test_workflows(self):
        """Test workflow transitions"""
        self.stdout.write('Testing workflow transitions...')
        
        # Get or create test data
        user = User.objects.filter(username='test_enhanced_user').first()
        if not user:
            self.stdout.write('No test user found, creating...')
            self.create_test_data()
            user = User.objects.get(username='test_enhanced_user')
        
        device = Device.objects.filter(is_active=True).first()
        venue = Venue.objects.filter(is_active=True).first()
        
        if not device or not venue:
            self.stdout.write('Missing test data, creating...')
            self.create_test_data()
            device = Device.objects.filter(is_active=True).first()
            venue = Venue.objects.filter(is_active=True).first()
        
        # Create test reservation
        start_time = timezone.now() + timedelta(hours=2)
        end_time = start_time + timedelta(hours=2)
        
        reservation = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time,
            end_time=end_time,
            purpose='Test workflow transitions',
            status='pending'
        )
        
        # Create enhanced reservation
        enhanced_reservation = EnhancedReservation.objects.create(
            reservation=reservation,
            workflow_status='device_selected'
        )
        
        self.stdout.write(f'Created test enhanced reservation: {enhanced_reservation.id}')
        
        # Test workflow transitions
        transitions = [
            'info_filled',
            'venue_selected',
            'location_confirmed',
            'pending_approval',
            'approved'
        ]
        
        for new_status in transitions:
            success = enhanced_reservation.advance_workflow(new_status)
            if success:
                self.stdout.write(f'  ✓ Transitioned to: {new_status}')
            else:
                self.stdout.write(f'  ✗ Failed to transition to: {new_status}')
        
        # Test venue assignment
        if enhanced_reservation.workflow_status in ['venue_selected', 'location_confirmed']:
            enhanced_reservation.venue = venue
            enhanced_reservation.save()
            self.stdout.write(f'  ✓ Assigned venue: {venue.name}')

    def test_validations(self):
        """Test validation logic"""
        self.stdout.write('Testing validation logic...')
        
        # Test 24-hour limit validation
        user = User.objects.filter(username='test_enhanced_user').first()
        device = Device.objects.filter(is_active=True).first()
        
        if not user or not device:
            self.stdout.write('Missing test data for validation tests')
            return
        
        # Test reservation within 24 hours
        start_time_within = timezone.now() + timedelta(hours=12)
        end_time_within = start_time_within + timedelta(hours=2)
        
        reservation_within = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time_within,
            end_time=end_time_within,
            purpose='Test 24-hour validation - within limit',
            status='pending'
        )
        
        enhanced_within = EnhancedReservation.objects.create(
            reservation=reservation_within
        )
        
        self.stdout.write(f'  ✓ Within 24h: {enhanced_within.created_within_24h}')
        
        # Test reservation beyond 24 hours
        start_time_beyond = timezone.now() + timedelta(hours=30)
        end_time_beyond = start_time_beyond + timedelta(hours=2)
        
        reservation_beyond = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time_beyond,
            end_time=end_time_beyond,
            purpose='Test 24-hour validation - beyond limit',
            status='pending'
        )
        
        enhanced_beyond = EnhancedReservation.objects.create(
            reservation=reservation_beyond
        )
        
        self.stdout.write(f'  ✓ Beyond 24h: {not enhanced_beyond.created_within_24h}')
        
        # Test computer rental validations
        rental_data = {
            'user': user,
            'computer_type': 'laptop_advanced',
            'start_date': timezone.now() + timedelta(days=1),
            'end_date': timezone.now() + timedelta(days=5),
            'purpose': 'Test rental validation',
            'delivery_method': 'pickup',
            'daily_rate': Decimal('25.00'),
            'deposit': Decimal('200.00')
        }
        
        rental = ComputerRental.objects.create(**rental_data)
        
        self.stdout.write(f'  ✓ Rental duration: {rental.get_rental_duration_days()} days')
        self.stdout.write(f'  ✓ Total cost: ${rental.total_cost}')
        self.stdout.write(f'  ✓ Can be cancelled: {rental.can_be_cancelled()}')
        
        # Test venue capacity validation
        venue = Venue.objects.filter(is_active=True).first()
        if venue:
            current_usage = venue.get_current_reservations().count()
            usage_percentage = venue.get_usage_percentage()
            
            self.stdout.write(f'  ✓ Venue capacity: {venue.capacity}')
            self.stdout.write(f'  ✓ Current usage: {current_usage}')
            self.stdout.write(f'  ✓ Usage percentage: {usage_percentage}%')

    def cleanup_test_data(self):
        """Clean up test data"""
        self.stdout.write('Cleaning up test data...')
        
        # Delete test enhanced reservations
        EnhancedReservation.objects.filter(
            reservation__purpose__icontains='test'
        ).delete()
        
        # Delete test reservations
        Reservation.objects.filter(purpose__icontains='test').delete()
        
        # Delete test computer rentals
        ComputerRental.objects.filter(purpose__icontains='test').delete()
        
        self.stdout.write('Test data cleanup completed')