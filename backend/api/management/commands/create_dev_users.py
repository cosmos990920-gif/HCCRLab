# api/management/commands/create_dev_users.py

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Creates standard users for the development environment.'

    def handle(self, *args, **options):
        if User.objects.filter(username='devuser').exists() or User.objects.filter(username='devadmin').exists():
            self.stdout.write(self.style.WARNING('Development users already exist. Skipping creation.'))
            return

        self.stdout.write('Creating development users...')

        # Create a regular user
        User.objects.create_user(
            username='devuser',
            email='devuser@example.com',
            password='password',
            first_name='Dev',
            last_name='User'
        )

        # Create an admin/staff user
        User.objects.create_superuser(
            username='devadmin',
            email='devadmin@example.com',
            password='password',
            first_name='Dev',
            last_name='Admin'
        )

        self.stdout.write(self.style.SUCCESS('Successfully created devuser and devadmin.'))
