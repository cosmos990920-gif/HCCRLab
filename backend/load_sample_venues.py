#!/usr/bin/env python
"""
Sample data loader for enhanced reservation system
"""
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from api.models import Location, Venue, DeviceCategory, Device, User

def create_sample_data():
    """Create sample venues and related data"""
    
    # Get or create a sample location
    location, created = Location.objects.get_or_create(
        name="Robotics Lab",
        defaults={
            'building': 'Engineering Building',
            'room': 'Room 101',
            'floor': '1st Floor',
            'description': 'Main robotics laboratory with equipment and workstations',
            'floor_plan_description': 'Lab layout with 3 venue areas in the center for equipment usage'
        }
    )
    
    if created:
        print(f"✅ Created location: {location}")
    else:
        print(f"📍 Using existing location: {location}")
    
    # Create sample venues
    venues_data = [
        {'number': 1, 'name': 'Venue 1', 'description': 'Central workspace area 1'},
        {'number': 2, 'name': 'Venue 2', 'description': 'Central workspace area 2'},
        {'number': 3, 'name': 'Venue 3', 'description': 'Central workspace area 3'},
    ]
    
    created_venues = []
    for venue_data in venues_data:
        venue, created = Venue.objects.get_or_create(
            location=location,
            number=venue_data['number'],
            defaults={
                'name': venue_data['name'],
                'description': venue_data['description'],
                'is_active': True,
                'capacity': 1
            }
        )
        
        if created:
            print(f"✅ Created venue: {venue}")
            created_venues.append(venue)
        else:
            print(f"📍 Using existing venue: {venue}")
    
    # Get or create a device category
    category, created = DeviceCategory.objects.get_or_create(
        name="Robots",
        defaults={
            'description': 'Robotic equipment and devices',
            'icon': 'robot',
            'color': '#FF6B35'
        }
    )
    
    if created:
        print(f"✅ Created category: {category}")
    
    # Create a sample device that requires venue
    device, created = Device.objects.get_or_create(
        name="Sample Robot Arm",
        defaults={
            'description': 'A sample robotic arm for testing venue reservations',
            'category': category,
            'location': location,
            'status': 'available',
            'condition': 'excellent',
            'specifications': {
                'type': 'robotic_arm',
                'degrees_of_freedom': 6,
                'payload': '5kg',
                'reach': '850mm'
            },
            'requires_training': True,
            'max_reservation_hours': 4,
            'advance_booking_days': 7
        }
    )
    
    if created:
        print(f"✅ Created device: {device}")
    
    print(f"\n🎉 Sample data creation completed!")
    print(f"📊 Summary:")
    print(f"   - Location: {location}")
    print(f"   - Venues: {Venue.objects.filter(location=location).count()}")
    print(f"   - Devices: {Device.objects.filter(location=location).count()}")

if __name__ == '__main__':
    create_sample_data()