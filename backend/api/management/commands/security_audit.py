"""
Management command for security auditing and monitoring
"""

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Count, Q
from datetime import timedelta
import json

from api.models import Device, Reservation, Feedback, UserActivity
from api.audit_logging import AuditLog, get_security_events, cleanup_old_audit_logs
from api.security_config import SecurityConfig

User = get_user_model()


class Command(BaseCommand):
    help = 'Perform security audit and generate security reports'

    def add_arguments(self, parser):
        parser.add_argument(
            '--action',
            type=str,
            choices=['audit', 'cleanup', 'report', 'monitor'],
            default='audit',
            help='Action to perform: audit, cleanup, report, or monitor'
        )
        parser.add_argument(
            '--days',
            type=int,
            default=7,
            help='Number of days to analyze (default: 7)'
        )
        parser.add_argument(
            '--output',
            type=str,
            help='Output file for reports (JSON format)'
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose output'
        )

    def handle(self, *args, **options):
        action = options['action']
        days = options['days']
        output_file = options['output']
        verbose = options['verbose']

        if action == 'audit':
            self.perform_security_audit(days, verbose)
        elif action == 'cleanup':
            self.cleanup_old_logs(days, verbose)
        elif action == 'report':
            self.generate_security_report(days, output_file, verbose)
        elif action == 'monitor':
            self.monitor_security_events(days, verbose)

    def perform_security_audit(self, days, verbose):
        """Perform comprehensive security audit"""
        self.stdout.write(self.style.SUCCESS('Starting security audit...'))
        
        cutoff_date = timezone.now() - timedelta(days=days)
        
        # Check for suspicious activities
        suspicious_activities = self.check_suspicious_activities(cutoff_date, verbose)
        
        # Check for failed login attempts
        failed_logins = self.check_failed_logins(cutoff_date, verbose)
        
        # Check for permission violations
        permission_violations = self.check_permission_violations(cutoff_date, verbose)
        
        # Check for unusual patterns
        unusual_patterns = self.check_unusual_patterns(cutoff_date, verbose)
        
        # Check system security configuration
        config_issues = self.check_security_configuration(verbose)
        
        # Summary
        total_issues = (
            len(suspicious_activities) + len(failed_logins) + 
            len(permission_violations) + len(unusual_patterns) + len(config_issues)
        )
        
        if total_issues == 0:
            self.stdout.write(self.style.SUCCESS('✓ No security issues found'))
        else:
            self.stdout.write(
                self.style.WARNING(f'⚠ Found {total_issues} potential security issues')
            )
        
        self.stdout.write(self.style.SUCCESS('Security audit completed'))

    def check_suspicious_activities(self, cutoff_date, verbose):
        """Check for suspicious activities"""
        if verbose:
            self.stdout.write('Checking for suspicious activities...')
        
        suspicious_events = AuditLog.objects.filter(
            timestamp__gte=cutoff_date,
            action__startswith='security_',
            severity__in=['high', 'critical']
        )
        
        issues = []
        for event in suspicious_events:
            issues.append({
                'type': 'suspicious_activity',
                'timestamp': event.timestamp,
                'action': event.action,
                'user': str(event.user) if event.user else 'Anonymous',
                'ip_address': event.ip_address,
                'description': event.description
            })
            
            if verbose:
                self.stdout.write(
                    self.style.WARNING(
                        f'  - {event.timestamp}: {event.action} by {event.user or "Anonymous"} '
                        f'from {event.ip_address}'
                    )
                )
        
        return issues

    def check_failed_logins(self, cutoff_date, verbose):
        """Check for excessive failed login attempts"""
        if verbose:
            self.stdout.write('Checking for failed login attempts...')
        
        failed_logins = AuditLog.objects.filter(
            timestamp__gte=cutoff_date,
            action='security_failed_login',
            success=False
        ).values('ip_address').annotate(
            count=Count('id')
        ).filter(count__gte=5)  # 5 or more failed attempts
        
        issues = []
        for login_data in failed_logins:
            issues.append({
                'type': 'excessive_failed_logins',
                'ip_address': login_data['ip_address'],
                'count': login_data['count']
            })
            
            if verbose:
                self.stdout.write(
                    self.style.WARNING(
                        f'  - {login_data["count"]} failed login attempts from {login_data["ip_address"]}'
                    )
                )
        
        return issues

    def check_permission_violations(self, cutoff_date, verbose):
        """Check for permission violations"""
        if verbose:
            self.stdout.write('Checking for permission violations...')
        
        permission_violations = AuditLog.objects.filter(
            timestamp__gte=cutoff_date,
            action='security_permission_denied'
        )
        
        issues = []
        for violation in permission_violations:
            issues.append({
                'type': 'permission_violation',
                'timestamp': violation.timestamp,
                'user': str(violation.user) if violation.user else 'Anonymous',
                'ip_address': violation.ip_address,
                'description': violation.description
            })
            
            if verbose:
                self.stdout.write(
                    self.style.WARNING(
                        f'  - {violation.timestamp}: Permission denied for {violation.user or "Anonymous"} '
                        f'from {violation.ip_address}'
                    )
                )
        
        return issues

    def check_unusual_patterns(self, cutoff_date, verbose):
        """Check for unusual usage patterns"""
        if verbose:
            self.stdout.write('Checking for unusual patterns...')
        
        issues = []
        
        # Check for users with excessive API calls
        high_activity_users = UserActivity.objects.filter(
            timestamp__gte=cutoff_date
        ).values('user').annotate(
            count=Count('id')
        ).filter(count__gte=1000)  # More than 1000 API calls
        
        for user_data in high_activity_users:
            user = User.objects.get(id=user_data['user'])
            issues.append({
                'type': 'excessive_api_usage',
                'user': str(user),
                'count': user_data['count']
            })
            
            if verbose:
                self.stdout.write(
                    self.style.WARNING(
                        f'  - User {user} made {user_data["count"]} API calls'
                    )
                )
        
        # Check for unusual reservation patterns
        unusual_reservations = Reservation.objects.filter(
            created_at__gte=cutoff_date
        ).values('user').annotate(
            count=Count('id')
        ).filter(count__gte=20)  # More than 20 reservations
        
        for res_data in unusual_reservations:
            user = User.objects.get(id=res_data['user'])
            issues.append({
                'type': 'excessive_reservations',
                'user': str(user),
                'count': res_data['count']
            })
            
            if verbose:
                self.stdout.write(
                    self.style.WARNING(
                        f'  - User {user} made {res_data["count"]} reservations'
                    )
                )
        
        return issues

    def check_security_configuration(self, verbose):
        """Check security configuration"""
        if verbose:
            self.stdout.write('Checking security configuration...')
        
        issues = []
        
        # Check Django settings
        from django.conf import settings
        
        # Check DEBUG setting
        if settings.DEBUG:
            issues.append({
                'type': 'config_issue',
                'issue': 'DEBUG is enabled',
                'severity': 'high',
                'recommendation': 'Disable DEBUG in production'
            })
        
        # Check ALLOWED_HOSTS
        if '*' in settings.ALLOWED_HOSTS:
            issues.append({
                'type': 'config_issue',
                'issue': 'ALLOWED_HOSTS contains wildcard',
                'severity': 'high',
                'recommendation': 'Specify exact hostnames in ALLOWED_HOSTS'
            })
        
        # Check CORS settings
        if hasattr(settings, 'CORS_ALLOW_ALL_ORIGINS') and settings.CORS_ALLOW_ALL_ORIGINS:
            issues.append({
                'type': 'config_issue',
                'issue': 'CORS_ALLOW_ALL_ORIGINS is enabled',
                'severity': 'medium',
                'recommendation': 'Specify exact origins in CORS_ALLOWED_ORIGINS'
            })
        
        # Check SECRET_KEY
        if not settings.SECRET_KEY or len(settings.SECRET_KEY) < 50:
            issues.append({
                'type': 'config_issue',
                'issue': 'SECRET_KEY is weak or missing',
                'severity': 'critical',
                'recommendation': 'Use a strong, randomly generated SECRET_KEY'
            })
        
        for issue in issues:
            if verbose:
                severity_style = {
                    'critical': self.style.ERROR,
                    'high': self.style.WARNING,
                    'medium': self.style.NOTICE
                }.get(issue['severity'], self.style.NOTICE)
                
                self.stdout.write(
                    severity_style(f'  - {issue["issue"]}: {issue["recommendation"]}')
                )
        
        return issues

    def cleanup_old_logs(self, days, verbose):
        """Clean up old audit logs"""
        self.stdout.write(self.style.SUCCESS('Starting log cleanup...'))
        
        # Clean up audit logs older than specified days
        deleted_count = cleanup_old_audit_logs(days)
        
        if verbose:
            self.stdout.write(f'Deleted {deleted_count} old audit log entries')
        
        # Clean up old user activities
        cutoff_date = timezone.now() - timedelta(days=days)
        activity_deleted = UserActivity.objects.filter(
            timestamp__lt=cutoff_date
        ).delete()[0]
        
        if verbose:
            self.stdout.write(f'Deleted {activity_deleted} old user activity entries')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Cleanup completed: {deleted_count + activity_deleted} entries removed'
            )
        )

    def generate_security_report(self, days, output_file, verbose):
        """Generate comprehensive security report"""
        self.stdout.write(self.style.SUCCESS('Generating security report...'))
        
        cutoff_date = timezone.now() - timedelta(days=days)
        
        # Gather statistics
        report = {
            'report_date': timezone.now().isoformat(),
            'analysis_period_days': days,
            'statistics': {
                'total_users': User.objects.count(),
                'active_users': User.objects.filter(last_login__gte=cutoff_date).count(),
                'total_devices': Device.objects.count(),
                'total_reservations': Reservation.objects.filter(created_at__gte=cutoff_date).count(),
                'total_feedback': Feedback.objects.filter(created_at__gte=cutoff_date).count(),
                'audit_logs': AuditLog.objects.filter(timestamp__gte=cutoff_date).count(),
                'security_events': AuditLog.objects.filter(
                    timestamp__gte=cutoff_date,
                    action__startswith='security_'
                ).count(),
            },
            'security_events': [],
            'top_active_users': [],
            'failed_login_attempts': [],
            'recommendations': []
        }
        
        # Security events
        security_events = AuditLog.objects.filter(
            timestamp__gte=cutoff_date,
            action__startswith='security_'
        ).order_by('-timestamp')[:50]
        
        for event in security_events:
            report['security_events'].append({
                'timestamp': event.timestamp.isoformat(),
                'action': event.action,
                'user': str(event.user) if event.user else None,
                'ip_address': event.ip_address,
                'severity': event.severity,
                'success': event.success,
                'description': event.description
            })
        
        # Top active users
        top_users = UserActivity.objects.filter(
            timestamp__gte=cutoff_date
        ).values('user__username', 'user__email').annotate(
            activity_count=Count('id')
        ).order_by('-activity_count')[:10]
        
        for user_data in top_users:
            report['top_active_users'].append({
                'username': user_data['user__username'],
                'email': user_data['user__email'],
                'activity_count': user_data['activity_count']
            })
        
        # Failed login attempts by IP
        failed_logins = AuditLog.objects.filter(
            timestamp__gte=cutoff_date,
            action='security_failed_login'
        ).values('ip_address').annotate(
            count=Count('id')
        ).order_by('-count')[:20]
        
        for login_data in failed_logins:
            report['failed_login_attempts'].append({
                'ip_address': login_data['ip_address'],
                'count': login_data['count']
            })
        
        # Generate recommendations
        report['recommendations'] = self.generate_recommendations(report)
        
        # Output report
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            self.stdout.write(f'Report saved to {output_file}')
        else:
            self.stdout.write(json.dumps(report, indent=2, default=str))
        
        self.stdout.write(self.style.SUCCESS('Security report generated'))

    def generate_recommendations(self, report):
        """Generate security recommendations based on report data"""
        recommendations = []
        
        # Check for high number of security events
        if report['statistics']['security_events'] > 100:
            recommendations.append({
                'priority': 'high',
                'category': 'security_events',
                'message': 'High number of security events detected. Review and investigate.',
                'action': 'Review security event logs and implement additional monitoring'
            })
        
        # Check for failed login attempts
        high_failed_logins = [
            attempt for attempt in report['failed_login_attempts'] 
            if attempt['count'] > 10
        ]
        if high_failed_logins:
            recommendations.append({
                'priority': 'medium',
                'category': 'failed_logins',
                'message': f'{len(high_failed_logins)} IP addresses with excessive failed login attempts',
                'action': 'Consider implementing IP blocking or additional rate limiting'
            })
        
        # Check for inactive users
        inactive_ratio = 1 - (report['statistics']['active_users'] / max(report['statistics']['total_users'], 1))
        if inactive_ratio > 0.5:
            recommendations.append({
                'priority': 'low',
                'category': 'user_management',
                'message': f'{inactive_ratio:.1%} of users are inactive',
                'action': 'Review and clean up inactive user accounts'
            })
        
        return recommendations

    def monitor_security_events(self, days, verbose):
        """Monitor recent security events"""
        self.stdout.write(self.style.SUCCESS('Monitoring security events...'))
        
        # Get recent security events
        recent_events = get_security_events(hours=24, severity='high')
        
        if not recent_events:
            self.stdout.write(self.style.SUCCESS('✓ No recent high-severity security events'))
            return
        
        self.stdout.write(
            self.style.WARNING(f'⚠ Found {recent_events.count()} recent security events:')
        )
        
        for event in recent_events[:10]:  # Show last 10 events
            self.stdout.write(
                f'  - {event.timestamp.strftime("%Y-%m-%d %H:%M:%S")}: '
                f'{event.get_action_display()} '
                f'({event.user or "Anonymous"} from {event.ip_address})'
            )
        
        # Check for patterns
        ip_counts = {}
        for event in recent_events:
            if event.ip_address:
                ip_counts[event.ip_address] = ip_counts.get(event.ip_address, 0) + 1
        
        # Alert on IPs with multiple events
        for ip, count in ip_counts.items():
            if count >= 3:
                self.stdout.write(
                    self.style.ERROR(
                        f'🚨 ALERT: IP {ip} has {count} security events in the last 24 hours'
                    )
                )