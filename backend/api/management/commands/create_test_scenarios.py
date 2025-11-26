"""
Django management command for creating specific test scenarios
Usage: python manage.py create_test_scenarios [options]
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import sys
import os

# Add fixtures to path
fixtures_path = os.path.join(settings.BASE_DIR, 'fixtures')
if fixtures_path not in sys.path:
    sys.path.append(fixtures_path)

from fixtures.test_scenarios import TestScenarios
from fixtures.user_roles import UserRoleFixtures

class Command(BaseCommand):
    help = 'Create specific test scenarios for Robot Warehouse Management System'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--scenario',
            choices=[
                'all',
                'reservation_conflicts',
                'device_maintenance', 
                'feedback_workflow',
                'user_activity_tracking',
                'notification_system',
                'audit_logging',
                'user_roles'
            ],
            default='all',
            help='Specific scenario to create (default: all)'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear existing data before creating scenarios'
        )
        
    def handle(self, *args, **options):
        scenario_type = options['scenario']
        
        self.stdout.write(
            self.style.SUCCESS(f'Creating test scenario: {scenario_type}')
        )
        
        try:
            if options['clear_existing']:
                self.stdout.write('Clearing existing data...')
                # Import and use data seeder to clear data
                from fixtures.data_seeder import DataSeeder
                seeder = DataSeeder()
                seeder.clear_all_data()
                
            if scenario_type == 'user_roles':
                # Create user roles scenario
                role_fixtures = UserRoleFixtures()
                result = role_fixtures.create_all_roles()
                role_fixtures.print_user_summary()
                
            else:
                # Create test scenarios
                scenarios = TestScenarios()
                
                if scenario_type == 'all':
                    result = scenarios.create_all_scenarios()
                    self.stdout.write(
                        self.style.SUCCESS('All test scenarios created successfully!')
                    )
                    
                elif scenario_type == 'reservation_conflicts':
                    result = scenarios.scenario_reservation_conflicts()
                    self.stdout.write(
                        self.style.SUCCESS('Reservation conflicts scenario created')
                    )
                    
                elif scenario_type == 'device_maintenance':
                    result = scenarios.scenario_device_maintenance()
                    self.stdout.write(
                        self.style.SUCCESS('Device maintenance scenario created')
                    )
                    
                elif scenario_type == 'feedback_workflow':
                    result = scenarios.scenario_feedback_workflow()
                    self.stdout.write(
                        self.style.SUCCESS('Feedback workflow scenario created')
                    )
                    
                elif scenario_type == 'user_activity_tracking':
                    result = scenarios.scenario_user_activity_tracking()
                    self.stdout.write(
                        self.style.SUCCESS('User activity tracking scenario created')
                    )
                    
                elif scenario_type == 'notification_system':
                    result = scenarios.scenario_notification_system()
                    self.stdout.write(
                        self.style.SUCCESS('Notification system scenario created')
                    )
                    
                elif scenario_type == 'audit_logging':
                    result = scenarios.scenario_audit_logging()
                    self.stdout.write(
                        self.style.SUCCESS('Audit logging scenario created')
                    )
                    
            # Print summary information
            self._print_scenario_summary(scenario_type)
            
        except Exception as e:
            raise CommandError(f'Test scenario creation failed: {str(e)}')
            
    def _print_scenario_summary(self, scenario_type):
        """Print summary of created scenarios"""
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('Test Scenario Summary'))
        self.stdout.write('='*50)
        
        if scenario_type == 'reservation_conflicts':
            self.stdout.write('• Created overlapping reservations for conflict testing')
            self.stdout.write('• Test reservation approval/rejection workflow')
            
        elif scenario_type == 'device_maintenance':
            self.stdout.write('• Set device to maintenance status')
            self.stdout.write('• Created maintenance notifications')
            self.stdout.write('• Test maintenance workflow')
            
        elif scenario_type == 'feedback_workflow':
            self.stdout.write('• Created feedback in different states (open, in_progress, resolved)')
            self.stdout.write('• Test admin response workflow')
            self.stdout.write('• Test feedback categorization')
            
        elif scenario_type == 'user_activity_tracking':
            self.stdout.write('• Created various user activity records')
            self.stdout.write('• Test activity logging and tracking')
            self.stdout.write('• Test user behavior analytics')
            
        elif scenario_type == 'notification_system':
            self.stdout.write('• Created notifications with different types and priorities')
            self.stdout.write('• Test notification delivery and read status')
            self.stdout.write('• Test notification filtering')
            
        elif scenario_type == 'audit_logging':
            self.stdout.write('• Created audit log entries for various actions')
            self.stdout.write('• Test system audit trail')
            self.stdout.write('• Test security monitoring')
            
        elif scenario_type == 'user_roles':
            self.stdout.write('• Created users with different permission levels')
            self.stdout.write('• Test role-based access control')
            self.stdout.write('• Test permission enforcement')
            
        elif scenario_type == 'all':
            self.stdout.write('• Created comprehensive test scenarios')
            self.stdout.write('• All major system workflows covered')
            self.stdout.write('• Ready for comprehensive testing')
            
        self.stdout.write('\n🌐 Access Information:')
        self.stdout.write('  • Admin Panel: http://localhost:8000/admin/')
        self.stdout.write('  • API Documentation: http://localhost:8000/api/docs/')
        self.stdout.write('  • API Root: http://localhost:8000/api/')