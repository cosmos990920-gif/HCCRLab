"""
Management command to clean up expired and old notifications
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from api.notification_service import NotificationService
from api.models import Notification


class Command(BaseCommand):
    help = 'Clean up expired and old notifications'

    def add_arguments(self, parser):
        parser.add_argument(
            '--expired-only',
            action='store_true',
            help='Only clean up expired notifications',
        )
        parser.add_argument(
            '--days',
            type=int,
            default=90,
            help='Number of days to keep old read notifications (default: 90)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting notification cleanup...'))
        
        expired_count = 0
        old_count = 0
        
        # Clean up expired notifications
        expired_notifications = Notification.objects.filter(
            expires_at__isnull=False,
            expires_at__lte=timezone.now()
        )
        expired_count = expired_notifications.count()
        
        if expired_count > 0:
            if options['dry_run']:
                self.stdout.write(
                    f'Would delete {expired_count} expired notifications'
                )
            else:
                expired_notifications.delete()
                self.stdout.write(
                    self.style.SUCCESS(f'Deleted {expired_count} expired notifications')
                )
        else:
            self.stdout.write('No expired notifications found')
        
        # Clean up old read notifications (unless expired-only flag is set)
        if not options['expired_only']:
            cutoff_date = timezone.now() - timedelta(days=options['days'])
            old_notifications = Notification.objects.filter(
                is_read=True,
                read_at__lt=cutoff_date
            )
            old_count = old_notifications.count()
            
            if old_count > 0:
                if options['dry_run']:
                    self.stdout.write(
                        f'Would delete {old_count} old read notifications (older than {options["days"]} days)'
                    )
                else:
                    old_notifications.delete()
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Deleted {old_count} old read notifications (older than {options["days"]} days)'
                        )
                    )
            else:
                self.stdout.write(f'No old read notifications found (older than {options["days"]} days)')
        
        # Summary
        total_cleaned = expired_count + old_count
        if options['dry_run']:
            self.stdout.write(
                self.style.WARNING(f'DRY RUN: Would clean up {total_cleaned} notifications total')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Cleanup completed. Removed {total_cleaned} notifications total.')
            )