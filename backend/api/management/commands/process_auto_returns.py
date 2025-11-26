"""
处理自动归还的管理命令
可以通过cron job定期执行
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from api.auto_return_service import AutoReturnService


class Command(BaseCommand):
    help = 'Process automatic device returns for expired reservations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be processed without actually doing it',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed output',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        verbose = options['verbose']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting auto-return processing at {timezone.now()}')
        )
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made'))
        
        # 检查自动归还是否启用
        if not AutoReturnService.is_auto_return_enabled():
            self.stdout.write(
                self.style.WARNING('Auto-return is disabled in system configuration')
            )
            return
        
        # 获取状态信息
        status = AutoReturnService.get_auto_return_status()
        
        if verbose:
            self.stdout.write(f'Auto-return enabled: {status["enabled"]}')
            self.stdout.write(f'Grace period: {status["grace_period_minutes"]} minutes')
            self.stdout.write(f'Pending returns: {status["pending_returns"]}')
        
        if status['pending_returns'] == 0:
            self.stdout.write(self.style.SUCCESS('No expired reservations found'))
            return
        
        if dry_run:
            # 只显示会被处理的预约
            expired_reservations = AutoReturnService.get_expired_reservations()
            self.stdout.write(f'Would process {expired_reservations.count()} reservations:')
            
            for reservation in expired_reservations:
                self.stdout.write(
                    f'  - {reservation.device.name} (User: {reservation.user.username}, '
                    f'Expired: {reservation.end_time})'
                )
        else:
            # 实际处理自动归还
            results = AutoReturnService.process_auto_returns()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Processed {results["processed"]} reservations: '
                    f'{results["success"]} successful, {results["failed"]} failed'
                )
            )
            
            if verbose and results['details']:
                for detail in results['details']:
                    status_style = self.style.SUCCESS if detail['status'] == 'success' else self.style.ERROR
                    message = f'  - {detail["device_name"]} (User: {detail["user"]}) - {detail["status"]}'
                    if detail['status'] == 'error':
                        message += f': {detail.get("error", "Unknown error")}'
                    self.stdout.write(status_style(message))
        
        self.stdout.write(
            self.style.SUCCESS(f'Auto-return processing completed at {timezone.now()}')
        )