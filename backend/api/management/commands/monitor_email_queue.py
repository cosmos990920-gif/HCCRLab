"""
Django 管理命令：监控邮件队列状态
"""
from django.core.management.base import BaseCommand
from api.email_queue import get_email_queue
import time


class Command(BaseCommand):
    help = '监控邮件队列状态'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=5,
            help='刷新间隔（秒）'
        )
        parser.add_argument(
            '--once',
            action='store_true',
            help='只显示一次状态后退出'
        )

    def handle(self, *args, **options):
        interval = options['interval']
        once = options['once']
        
        self.stdout.write(self.style.SUCCESS('邮件队列监控'))
        self.stdout.write('=' * 60)
        
        try:
            email_queue = get_email_queue()
            
            while True:
                queue_size = email_queue.get_queue_size()
                is_running = email_queue.is_running
                is_empty = email_queue.is_empty()
                
                status = "运行中" if is_running else "已停止"
                status_style = self.style.SUCCESS if is_running else self.style.ERROR
                
                self.stdout.write(f"\n状态: {status_style(status)}")
                self.stdout.write(f"队列大小: {queue_size}")
                self.stdout.write(f"队列状态: {'空' if is_empty else '有待发送邮件'}")
                self.stdout.write(f"邮件间隔: {email_queue.delay_between_emails}秒")
                
                if once:
                    break
                
                self.stdout.write(f"\n刷新间隔: {interval}秒 (Ctrl+C 退出)")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n\n监控已停止'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n错误: {str(e)}'))
