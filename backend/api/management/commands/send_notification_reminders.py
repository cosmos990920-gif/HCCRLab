"""
Management command to send reservation reminders and check for overdue reservations
"""
from django.core.management.base import BaseCommand
from api.notification_service import NotificationScheduler


class Command(BaseCommand):
    help = 'Send reservation reminders and check for overdue reservations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reminders-only',
            action='store_true',
            help='Only send reservation reminders',
        )
        parser.add_argument(
            '--overdue-only',
            action='store_true',
            help='Only check for overdue reservations',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting notification reminder process...'))
        
        reminders_sent = 0
        overdue_count = 0
        
        # Send reservation reminders
        if not options['overdue_only']:
            self.stdout.write('Checking for upcoming reservations...')
            reminders_sent = NotificationScheduler.schedule_reservation_reminders()
            
            if reminders_sent > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'Sent {reminders_sent} reservation reminders')
                )
            else:
                self.stdout.write('No reservation reminders needed')
        
        # Check for overdue reservations
        if not options['reminders_only']:
            self.stdout.write('Checking for overdue reservations...')
            overdue_count = NotificationScheduler.check_overdue_reservations()
            
            if overdue_count > 0:
                self.stdout.write(
                    self.style.WARNING(f'Found {overdue_count} overdue reservations - staff notified')
                )
            else:
                self.stdout.write('No overdue reservations found')
        
        # Summary
        self.stdout.write(
            self.style.SUCCESS(
                f'Reminder process completed. Sent {reminders_sent} reminders, '
                f'found {overdue_count} overdue reservations.'
            )
        )