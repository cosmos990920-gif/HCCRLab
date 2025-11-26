"""
Django management command to create test users for the system
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test users: one admin and one lab user'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete existing test users before creating new ones',
        )

    def handle(self, *args, **options):
        """Create test users"""
        
        # Test user data
        test_users = [
            {
                'username': 'admin',
                'email': 'admin@cardiff.ac.uk',
                'password': 'admin123',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'user_type': 'admin',
                'department': 'IT Services',
                'student_id': None,
                'phone_number': '+44 29 2087 4000',
                'bio': 'System administrator for the Robot Warehouse Management System',
                'request_id': 'ADMIN_001'
            },
            {
                'username': 'labuser',
                'email': 'labuser@cardiff.ac.uk',
                'password': 'labuser123',
                'first_name': 'Lab',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
                'user_type': 'student',
                'department': 'Computer Science',
                'student_id': 'C1234567',
                'phone_number': '+44 29 2087 5000',
                'year_of_study': 3,
                'supervisor_email': 'supervisor@cardiff.ac.uk',
                'bio': 'Computer Science student using the lab equipment for research projects',
                'request_id': 'LAB_001'
            }
        ]

        if options['reset']:
            self.stdout.write('Deleting existing test users...')
            User.objects.filter(username__in=['admin', 'labuser']).delete()
            self.stdout.write(self.style.SUCCESS('✓ Existing test users deleted'))

        with transaction.atomic():
            created_users = []
            
            for user_data in test_users:
                username = user_data['username']
                
                # Check if user already exists
                if User.objects.filter(username=username).exists():
                    self.stdout.write(
                        self.style.WARNING(f'⚠ User "{username}" already exists, skipping...')
                    )
                    continue
                
                # Create user
                password = user_data.pop('password')
                user = User.objects.create_user(**user_data)
                user.set_password(password)
                
                # Set additional fields
                user.email_verified = True
                user.access_granted_until = timezone.now() + timezone.timedelta(days=365)
                user.access_reason = 'Test user for system development and testing'
                user.email_notifications = True
                user.sms_notifications = False
                
                user.save()
                created_users.append(user)
                
                # Display user info
                role = 'Administrator' if user.is_staff else 'Lab User'
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created {role}: {username}')
                )
                self.stdout.write(f'  Email: {user.email}')
                self.stdout.write(f'  Password: {password}')
                self.stdout.write(f'  Department: {user.department}')
                if user.student_id:
                    self.stdout.write(f'  Student ID: {user.student_id}')
                self.stdout.write('')

        if created_users:
            self.stdout.write(
                self.style.SUCCESS(f'Successfully created {len(created_users)} test users!')
            )
            self.stdout.write('')
            self.stdout.write('Login credentials:')
            self.stdout.write('=' * 50)
            self.stdout.write('Administrator:')
            self.stdout.write('  Username: admin')
            self.stdout.write('  Password: admin123')
            self.stdout.write('  Access: Full system administration')
            self.stdout.write('')
            self.stdout.write('Lab User:')
            self.stdout.write('  Username: labuser')
            self.stdout.write('  Password: labuser123')
            self.stdout.write('  Access: Equipment browsing and reservations')
            self.stdout.write('=' * 50)
        else:
            self.stdout.write(
                self.style.WARNING('No new users were created (users may already exist)')
            )
            self.stdout.write('Use --reset flag to recreate existing users')