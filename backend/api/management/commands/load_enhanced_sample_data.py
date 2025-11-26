"""
Management command to load sample data for enhanced reservation system
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import random

from api.models import (
    Location, DeviceCategory, Device, Venue, 
    Reservation, EnhancedReservation, ComputerRental
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Load sample data for enhanced reservation system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing enhanced data before loading new data',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing enhanced data...')
            ComputerRental.objects.all().delete()
            EnhancedReservation.objects.all().delete()
            Venue.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Cleared existing enhanced data'))

        self.stdout.write('Loading enhanced sample data...')
        
        # Create sample venues
        self.create_sample_venues()
        
        # Create sample enhanced reservations
        self.create_sample_enhanced_reservations()
        
        # Create sample computer rentals
        self.create_sample_computer_rentals()
        
        self.stdout.write(self.style.SUCCESS('Successfully loaded enhanced sample data'))

    def create_sample_venues(self):
        """Create sample venues for testing"""
        self.stdout.write('Creating sample venues...')
        
        # Get or create a location
        location, created = Location.objects.get_or_create(
            name='Robotics Lab Center',
            defaults={
                'building': 'Engineering Building',
                'room': 'Room 101',
                'floor': '1st Floor',
                'description': 'Main robotics laboratory with multiple venue spaces',
                'contact_person': 'Dr. Smith',
                'contact_email': 'dr.smith@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 4000',
                'floor_plan_description': 'Open lab space with 3 designated venue areas for equipment testing'
            }
        )
        
        if created:
            self.stdout.write(f'Created location: {location.name}')
        
        # Create venues
        venues_data = [
            {
                'name': 'Venue 1',
                'number': 1,
                'description': 'Primary testing area with power outlets and network access',
                'capacity': 2,
            },
            {
                'name': 'Venue 2', 
                'number': 2,
                'description': 'Secondary testing area with specialized equipment mounts',
                'capacity': 1,
            },
            {
                'name': 'Venue 3',
                'number': 3,
                'description': 'Collaborative workspace for team projects',
                'capacity': 3,
            }
        ]
        
        for venue_data in venues_data:
            venue, created = Venue.objects.get_or_create(
                location=location,
                number=venue_data['number'],
                defaults={
                    'name': venue_data['name'],
                    'description': venue_data['description'],
                    'capacity': venue_data['capacity'],
                    'is_active': True,
                }
            )
            
            if created:
                self.stdout.write(f'Created venue: {venue.name}')
        
        self.stdout.write(f'Created {Venue.objects.count()} venues')

    def create_sample_enhanced_reservations(self):
        """Create sample enhanced reservations"""
        self.stdout.write('Creating sample enhanced reservations...')
        
        # Get sample users and devices
        users = list(User.objects.filter(is_active=True)[:5])
        devices = list(Device.objects.filter(is_active=True)[:3])
        venues = list(Venue.objects.all())
        
        if not users:
            self.stdout.write(self.style.WARNING('No users found. Creating sample user...'))
            user = User.objects.create_user(
                username='testuser',
                email='testuser@cardiff.ac.uk',
                first_name='Test',
                last_name='User',
                user_type='student'
            )
            users = [user]
        
        if not devices:
            self.stdout.write(self.style.WARNING('No devices found. Please run load_sample_data first.'))
            return
        
        if not venues:
            self.stdout.write(self.style.WARNING('No venues found. Cannot create enhanced reservations.'))
            return
        
        # Create sample enhanced reservations
        enhanced_reservations_data = [
            {
                'workflow_status': 'approved',
                'start_hours_from_now': 2,
                'duration_hours': 3,
                'purpose': 'Testing robotic arm calibration procedures',
            },
            {
                'workflow_status': 'pending_approval',
                'start_hours_from_now': 6,
                'duration_hours': 2,
                'purpose': 'Sensor integration testing for autonomous navigation',
            },
            {
                'workflow_status': 'venue_selected',
                'start_hours_from_now': 12,
                'duration_hours': 4,
                'purpose': 'Machine learning model training with hardware acceleration',
            },
            {
                'workflow_status': 'completed',
                'start_hours_from_now': -24,
                'duration_hours': 2,
                'purpose': 'Computer vision algorithm testing (completed)',
            },
        ]
        
        for i, res_data in enumerate(enhanced_reservations_data):
            user = random.choice(users)
            device = random.choice(devices)
            venue = random.choice(venues) if res_data['workflow_status'] in ['venue_selected', 'approved', 'completed'] else None
            
            start_time = timezone.now() + timedelta(hours=res_data['start_hours_from_now'])
            end_time = start_time + timedelta(hours=res_data['duration_hours'])
            
            # Create basic reservation first
            reservation = Reservation.objects.create(
                device=device,
                user=user,
                start_time=start_time,
                end_time=end_time,
                purpose=res_data['purpose'],
                status='approved' if res_data['workflow_status'] in ['approved', 'completed'] else 'pending',
                priority='normal'
            )
            
            # Create enhanced reservation
            enhanced_reservation = EnhancedReservation.objects.create(
                reservation=reservation,
                venue=venue,
                workflow_status=res_data['workflow_status'],
                created_within_24h=res_data['start_hours_from_now'] <= 24,
                approval_notes=f'Sample enhanced reservation {i+1}' if res_data['workflow_status'] == 'approved' else '',
                approved_at=timezone.now() if res_data['workflow_status'] in ['approved', 'completed'] else None,
            )
            
            self.stdout.write(f'Created enhanced reservation: {enhanced_reservation}')
        
        self.stdout.write(f'Created {EnhancedReservation.objects.count()} enhanced reservations')

    def create_sample_computer_rentals(self):
        """Create sample computer rentals"""
        self.stdout.write('Creating sample computer rentals...')
        
        # Get sample users
        users = list(User.objects.filter(is_active=True)[:3])
        
        if not users:
            self.stdout.write(self.style.WARNING('No users found for computer rentals'))
            return
        
        # Sample computer rental data
        rentals_data = [
            {
                'computer_type': 'laptop_advanced',
                'specifications': {
                    'ram': '16GB',
                    'cpu': 'Intel i7-12700H',
                    'gpu': 'NVIDIA RTX 3060',
                    'storage': '512GB SSD',
                    'screen': '15.6" 1920x1080'
                },
                'start_days_from_now': 1,
                'duration_days': 7,
                'purpose': 'Machine learning research project requiring GPU acceleration',
                'delivery_method': 'pickup',
                'daily_rate': Decimal('25.00'),
                'deposit': Decimal('200.00'),
                'status': 'approved',
            },
            {
                'computer_type': 'desktop_workstation',
                'specifications': {
                    'ram': '32GB',
                    'cpu': 'AMD Ryzen 9 5900X',
                    'gpu': 'NVIDIA RTX 4070',
                    'storage': '1TB NVMe SSD',
                    'additional': 'Dual monitor setup'
                },
                'start_days_from_now': 3,
                'duration_days': 14,
                'purpose': 'CAD modeling and simulation for robotics design',
                'delivery_method': 'delivery',
                'delivery_address': 'Cardiff University, Engineering Building, Room 205',
                'daily_rate': Decimal('35.00'),
                'deposit': Decimal('300.00'),
                'status': 'pending',
            },
            {
                'computer_type': 'laptop_basic',
                'specifications': {
                    'ram': '8GB',
                    'cpu': 'Intel i5-11400H',
                    'storage': '256GB SSD',
                    'screen': '14" 1920x1080'
                },
                'start_days_from_now': -5,
                'duration_days': 10,
                'purpose': 'Data analysis and report writing',
                'delivery_method': 'pickup',
                'daily_rate': Decimal('15.00'),
                'deposit': Decimal('100.00'),
                'status': 'active',
            },
            {
                'computer_type': 'tablet',
                'specifications': {
                    'ram': '8GB',
                    'storage': '128GB',
                    'screen': '11" 2388x1668',
                    'additional': 'Includes stylus and keyboard'
                },
                'start_days_from_now': -15,
                'duration_days': 7,
                'purpose': 'Field data collection and mobile computing',
                'delivery_method': 'pickup',
                'daily_rate': Decimal('12.00'),
                'deposit': Decimal('150.00'),
                'status': 'returned',
            },
        ]
        
        for i, rental_data in enumerate(rentals_data):
            user = users[i % len(users)]
            
            start_date = timezone.now() + timedelta(days=rental_data['start_days_from_now'])
            end_date = start_date + timedelta(days=rental_data['duration_days'])
            
            rental = ComputerRental.objects.create(
                user=user,
                computer_type=rental_data['computer_type'],
                specifications=rental_data['specifications'],
                start_date=start_date,
                end_date=end_date,
                purpose=rental_data['purpose'],
                delivery_method=rental_data['delivery_method'],
                delivery_address=rental_data.get('delivery_address', ''),
                daily_rate=rental_data['daily_rate'],
                deposit=rental_data['deposit'],
                status=rental_data['status'],
                user_notes=f'Sample rental {i+1} for testing purposes',
                approved_at=timezone.now() if rental_data['status'] in ['approved', 'active', 'returned'] else None,
            )
            
            # Set actual return date for returned rentals
            if rental_data['status'] == 'returned':
                rental.actual_return_date = rental.end_date - timedelta(hours=2)
                rental.save()
            
            self.stdout.write(f'Created computer rental: {rental}')
        
        self.stdout.write(f'Created {ComputerRental.objects.count()} computer rentals')