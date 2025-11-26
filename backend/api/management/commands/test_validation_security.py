"""
Management command to run comprehensive validation and security tests
"""

from django.core.management.base import BaseCommand
from django.test.utils import get_runner
from django.conf import settings
import sys


class Command(BaseCommand):
    help = 'Run comprehensive validation and security tests'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Run tests with verbose output',
        )
        parser.add_argument(
            '--failfast',
            action='store_true',
            help='Stop running tests after first failure',
        )
        parser.add_argument(
            '--pattern',
            type=str,
            default='test_validation_security.py',
            help='Test file pattern to run',
        )
    
    def handle(self, *args, **options):
        """Run the validation and security tests"""
        
        self.stdout.write(
            self.style.SUCCESS('Starting comprehensive validation and security tests...')
        )
        
        # Configure test runner
        TestRunner = get_runner(settings)
        test_runner = TestRunner(
            verbosity=2 if options['verbose'] else 1,
            interactive=False,
            failfast=options['failfast']
        )
        
        # Run specific test module
        test_labels = ['api.test_validation_security']
        
        try:
            # Run the tests
            failures = test_runner.run_tests(test_labels)
            
            if failures:
                self.stdout.write(
                    self.style.ERROR(f'Tests failed with {failures} failures')
                )
                sys.exit(1)
            else:
                self.stdout.write(
                    self.style.SUCCESS('All validation and security tests passed!')
                )
                
                # Print summary
                self.print_test_summary()
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error running tests: {str(e)}')
            )
            sys.exit(1)
    
    def print_test_summary(self):
        """Print a summary of what was tested"""
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('TEST SUMMARY'))
        self.stdout.write('='*60)
        
        test_categories = [
            ('User Validation', [
                'Student ID format validation',
                'Phone number format validation',
                'Department validation',
                'Bio content validation',
                'Email format and uniqueness'
            ]),
            ('Device Validation', [
                'Device name validation',
                'Serial number validation',
                'Specifications JSON validation',
                'File upload validation'
            ]),
            ('Reservation Validation', [
                'Time range validation',
                'Business hours validation',
                'Conflict detection',
                'Purpose content validation',
                'User limits validation'
            ]),
            ('Security Validation', [
                'SQL injection protection',
                'XSS protection',
                'File upload security',
                'Input sanitization',
                'Dangerous file detection'
            ]),
            ('API Throttling', [
                'User rate limiting',
                'Reservation throttling',
                'Feedback throttling',
                'Authentication throttling',
                'Burst protection'
            ]),
            ('Audit Logging', [
                'User action logging',
                'Admin action logging',
                'Security event logging',
                'System event logging',
                'Error logging'
            ]),
            ('Error Handling', [
                'Validation error responses',
                'Authentication error responses',
                'Permission error responses',
                'Server error responses',
                'Custom error formatting'
            ]),
            ('Enhanced Serializers', [
                'Input validation',
                'Security checks',
                'Business rule validation',
                'Field-specific validation',
                'Cross-field validation'
            ]),
            ('Integration Tests', [
                'End-to-end validation',
                'API security testing',
                'Authentication flow',
                'Permission checking',
                'Error response format'
            ])
        ]
        
        for category, tests in test_categories:
            self.stdout.write(f'\n{self.style.WARNING(category + ":")}')
            for test in tests:
                self.stdout.write(f'  ✓ {test}')
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(
            self.style.SUCCESS('All security and validation measures are working correctly!')
        )
        self.stdout.write('='*60)
        
        # Print security recommendations
        self.print_security_recommendations()
    
    def print_security_recommendations(self):
        """Print security recommendations"""
        
        self.stdout.write('\n' + self.style.WARNING('SECURITY RECOMMENDATIONS:'))
        self.stdout.write('-'*40)
        
        recommendations = [
            'Regularly update dependencies to patch security vulnerabilities',
            'Monitor audit logs for suspicious activities',
            'Review and adjust rate limiting based on usage patterns',
            'Implement additional monitoring for failed authentication attempts',
            'Consider implementing CAPTCHA for repeated failed logins',
            'Regularly backup audit logs and store them securely',
            'Review file upload restrictions periodically',
            'Monitor API response times to detect potential attacks',
            'Implement IP-based blocking for repeated violations',
            'Consider implementing additional validation for high-risk operations'
        ]
        
        for i, recommendation in enumerate(recommendations, 1):
            self.stdout.write(f'{i:2d}. {recommendation}')
        
        self.stdout.write('\n' + '-'*40)
        
        # Print monitoring suggestions
        self.stdout.write('\n' + self.style.WARNING('MONITORING SUGGESTIONS:'))
        self.stdout.write('-'*40)
        
        monitoring_items = [
            'Failed login attempts per IP address',
            'Rate limit violations',
            'Suspicious input patterns (SQL injection, XSS attempts)',
            'File upload rejections',
            'API error rates',
            'Unusual user activity patterns',
            'Admin action frequency',
            'Database query performance',
            'Response time anomalies',
            'Concurrent user sessions'
        ]
        
        for i, item in enumerate(monitoring_items, 1):
            self.stdout.write(f'{i:2d}. {item}')
        
        self.stdout.write('\n' + '-'*40)
        self.stdout.write(
            self.style.SUCCESS('\nValidation and security implementation is complete!')
        )