"""
Django管理命令：测试邮件发送功能
使用方法：python manage.py test_email
"""
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime


class Command(BaseCommand):
    help = '测试Django邮件发送功能'

    def add_arguments(self, parser):
        parser.add_argument(
            '--to',
            type=str,
            default='791423@qq.com',
            help='收件人邮箱地址'
        )

    def handle(self, *args, **options):
        to_email = options['to']
        
        self.stdout.write("=" * 70)
        self.stdout.write(self.style.SUCCESS('Django邮件发送测试'))
        self.stdout.write("=" * 70)
        self.stdout.write("")
        
        # 显示当前配置
        self.stdout.write(self.style.WARNING('当前邮件配置：'))
        self.stdout.write(f"  EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
        self.stdout.write(f"  EMAIL_HOST: {settings.EMAIL_HOST}")
        self.stdout.write(f"  EMAIL_PORT: {settings.EMAIL_PORT}")
        self.stdout.write(f"  EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
        self.stdout.write(f"  EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
        self.stdout.write(f"  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        self.stdout.write(f"  EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'Not Set'}")
        self.stdout.write(f"  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
        self.stdout.write("")
        
        # 检查配置
        if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
            self.stdout.write(self.style.ERROR('⚠️  警告：当前使用控制台后端，邮件不会真正发送！'))
            self.stdout.write(self.style.WARNING('   邮件内容将打印到控制台。'))
            self.stdout.write("")
            self.stdout.write(self.style.WARNING('   如需真正发送邮件，请在.env文件中设置：'))
            self.stdout.write('   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend')
            self.stdout.write("")
        
        # 准备邮件内容
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        subject = '【测试邮件】Cardiff University 机器人仓库管理系统'
        
        message = f"""
Cardiff University 机器人仓库管理系统 - Django测试邮件

你好！

这是一封来自Django项目的测试邮件。

发送时间：{current_time}
发件人：{settings.EMAIL_HOST_USER}
收件人：{to_email}
邮件后端：{settings.EMAIL_BACKEND}

如果你收到这封邮件，说明Django邮件服务配置成功！

---
Cardiff University Robot Warehouse Management System
Powered by Django {settings.DJANGO_VERSION if hasattr(settings, 'DJANGO_VERSION') else 'Unknown'}
        """
        
        html_message = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            text-align: center;
        }}
        .content {{
            background: #f9f9f9;
            padding: 30px;
            border-radius: 0 0 10px 10px;
        }}
        .info-box {{
            background: white;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin: 20px 0;
        }}
        .success {{
            color: #28a745;
            font-size: 24px;
            text-align: center;
            margin: 20px 0;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 Cardiff University</h1>
        <h2>机器人仓库管理系统</h2>
    </div>
    <div class="content">
        <div class="success">✓ Django邮件测试成功！</div>
        
        <p>你好！</p>
        
        <p>这是一封来自 <strong>Django项目</strong> 的测试邮件。</p>
        
        <div class="info-box">
            <strong>📋 邮件信息</strong><br>
            发送时间：{current_time}<br>
            发件人：{settings.EMAIL_HOST_USER}<br>
            收件人：{to_email}<br>
            邮件后端：{settings.EMAIL_BACKEND}<br>
            服务器：{settings.EMAIL_HOST}:{settings.EMAIL_PORT}
        </div>
        
        <p>如果你收到这封邮件，说明：</p>
        <ul>
            <li>✓ Django邮件配置正确</li>
            <li>✓ SMTP连接成功</li>
            <li>✓ 认证信息有效</li>
            <li>✓ 系统可以发送通知邮件</li>
        </ul>
        
        <div class="footer">
            Cardiff University Robot Warehouse Management System<br>
            Powered by Django & Gmail SMTP
        </div>
    </div>
</body>
</html>
        """
        
        # 发送邮件
        try:
            self.stdout.write(self.style.WARNING(f'正在发送测试邮件到：{to_email}'))
            self.stdout.write("")
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                html_message=html_message,
                fail_silently=False,
            )
            
            self.stdout.write("")
            self.stdout.write(self.style.SUCCESS('✓ 邮件发送成功！'))
            self.stdout.write("")
            
            if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                self.stdout.write(self.style.WARNING('注意：邮件已打印到上方控制台，未真正发送。'))
            else:
                self.stdout.write(self.style.SUCCESS(f'请检查收件箱：{to_email}'))
                self.stdout.write(self.style.WARNING('提示：如果没有收到，请检查垃圾邮件文件夹'))
            
        except Exception as e:
            self.stdout.write("")
            self.stdout.write(self.style.ERROR('✗ 邮件发送失败！'))
            self.stdout.write(self.style.ERROR(f'错误信息：{str(e)}'))
            self.stdout.write("")
            self.stdout.write(self.style.WARNING('常见问题排查：'))
            self.stdout.write('  1. 检查.env文件中的EMAIL_BACKEND配置')
            self.stdout.write('  2. 确认Gmail应用专用密码正确')
            self.stdout.write('  3. 检查网络连接')
            self.stdout.write('  4. 确认Gmail账户已启用两步验证')
            
        self.stdout.write("")
        self.stdout.write("=" * 70)
