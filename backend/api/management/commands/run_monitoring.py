"""
Django management command to run the monitoring system
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import sys
import os

# Add the scripts directory to the path
sys.path.append(os.path.join(settings.BASE_DIR.parent, 'scripts'))

from monitoring import SystemMonitor


class Command(BaseCommand):
    help = 'Run the system monitoring service'

    def add_arguments(self, parser):
        parser.add_argument(
            '--once',
            action='store_true',
            help='Run monitoring once and exit',
        )
        parser.add_argument(
            '--interval',
            type=int,
            default=60,
            help='Monitoring interval in seconds (default: 60)',
        )
        parser.add_argument(
            '--config',
            type=str,
            help='Path to monitoring configuration file',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting Enhanced Reservation System Monitoring...')
        )

        monitor = SystemMonitor()
        
        if options['once']:
            # Run once and exit
            self.stdout.write('Running single monitoring cycle...')
            metrics, alerts = monitor.run_monitoring_cycle()
            
            if metrics:
                self.stdout.write(
                    self.style.SUCCESS(f'Monitoring completed successfully')
                )
                if alerts:
                    self.stdout.write(
                        self.style.WARNING(f'Generated {len(alerts)} alerts')
                    )
                    for alert in alerts:
                        self.stdout.write(f'  - {alert["severity"].upper()}: {alert["message"]}')
            else:
                self.stdout.write(
                    self.style.ERROR('Monitoring cycle failed')
                )
        else:
            # Run continuous monitoring
            try:
                self.stdout.write(f'Starting continuous monitoring (interval: {options["interval"]}s)')
                self.stdout.write('Press Ctrl+C to stop...')
                monitor.run_continuous_monitoring()
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.SUCCESS('\nMonitoring stopped by user')
                )