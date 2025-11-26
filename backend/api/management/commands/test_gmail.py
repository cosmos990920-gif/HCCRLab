"""
测试Gmail邮件服务的Django管理命令
"""
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime


class Command(BaseCommand):
    help = '测试Gmail邮件服务配置'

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
        self.stdout.write(self.style.SUCCESS("Cardiff University 机器人仓库管理系统 - Gmail邮件测试"))
        self.stdout.write("=" * 70)
        self.stdout.write("")
        
        # 显示当前配置
        self.stdout.write(self.style.WARNING("当前邮件配置："))
        self.stdout.write(f"  EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
        self.stdout.write(f"  EMAIL_HOST: {settings.EMAIL_HOST}")
        self.stdout.write(f"  EMAIL_PORT: {settings.EMAIL_PORT}")
        self.stdout.write(f"  EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
        self.stdout.write(f"  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        self.stdout.write(f"  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
        self.stdout.write("")
        
        # 准备邮件内容
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        subject = "【Django测试】Cardiff University 机器人仓库管理系统"
        
        text_content = f"""
Cardiff University 机器人仓库管理系统 - Django邮件测试

你好！

这是一封通过Django邮件系统发送的测试邮件。

发送时间：{current_time}
发件人：{settings.EMAIL_HOST_USER}
收件人：{to_email}
邮件服务：Gmail SMTP

如果你收到这封邮件，说明Django的Gmail邮件服务配置成功！

系统现在可以发送：
- 用户邮箱验证邮件
- 密码重置邮件
- 预约通知邮件
- 系统通知邮件

---
Cardiff University Robot Warehouse Management System
Powered by Django & Gmail
"""
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 0;
            font-size: 14px;
            opacity: 0.9;
        }}
        .content {{
            padding: 30px;
        }}
        .success-badge {{
            background: #28a745;
            color: white;
            display: inline-block;
            padding: 10px 20px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: bold;
            margin-bottom: 20px;
        }}
        .info-box {{
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 15px 20px;
            margin: 20px 0;
            border-radius: 4px;
        }}
        .info-box strong {{
            color: #667eea;
            display: block;
            margin-bottom: 10px;
        }}
        .info-item {{
            margin: 5px 0;
            font-size: 14px;
        }}
        .features {{
            margin: 20px 0;
        }}
        .features h3 {{
            color: #667eea;
            margin-bottom: 15px;
        }}
        .feature-list {{
            list-style: none;
            padding: 0;
        }}
        .feature-list li {{
            padding: 8px 0 8px 30px;
            position: relative;
        }}
        .feature-list li:before {{
            content: "✓";
            position: absolute;
            left: 0;
            color: #28a745;
            font-weight: bold;
            font-size: 18px;
        }}
        .footer {{
            background: #f8f9fa;
            text-align: center;
            padding: 20px;
            font-size: 12px;
            color: #666;
            border-top: 1px solid #e9ecef;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 8px;
            background: #667eea;
            color: white;
            border-radius: 4px;
            font-size: 11px;
            margin-left: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Cardiff University</h1>
            <p>机器人仓库管理系统 Robot Warehouse Management System</p>
        </div>
        
        <div class="content">
            <div class="success-badge">✓ Django邮件服务测试成功</div>
            
            <p>你好！</p>
            
            <p>这是一封通过 <strong>Django邮件系统</strong> 发送的测试邮件。</p>
            
            <div class="info-box">
                <strong>📋 邮件信息</strong>
                <div class="info-item">⏰ 发送时间：{current_time}</div>
                <div class="info-item">📧 发件人：{settings.EMAIL_HOST_USER}</div>
                <div class="info-item">📬 收件人：{to_email}</div>
                <div class="info-item">🚀 邮件服务：Gmail SMTP <span class="badge">smtp.gmail.com:587</span></div>
                <div class="info-item">🔒 加密方式：TLS</div>
            </div>
            
            <div class="features">
                <h3>🎉 配置成功！系统现在可以发送：</h3>
                <ul class="feature-list">
                    <li>用户邮箱验证邮件</li>
                    <li>密码重置邮件</li>
                    <li>预约确认通知</li>
                    <li>预约状态变更通知</li>
                    <li>系统重要通知</li>
                    <li>管理员提醒邮件</li>
                </ul>
            </div>
            
            <div class="info-box">
                <strong>💡 技术信息</strong>
                <div class="info-item">框架：Django 4.2+</div>
                <div class="info-item">邮件后端：django.core.mail.backends.smtp.EmailBackend</div>
                <div class="info-item">SMTP服务器：Gmail (smtp.gmail.com)</div>
                <div class="info-item">认证方式：应用专用密码</div>
            </div>
        </div>
        
        <div class="footer">
            <strong>Cardiff University Robot Warehouse Management System</strong><br>
            Powered by Django & Gmail SMTP<br>
            © 2025 Cardiff University
        </div>
    </div>
</body>
</html>
"""
        
        try:
            self.stdout.write(self.style.WARNING("正在发送测试邮件..."))
            
            # 发送邮件
            send_mail(
                subject=subject,
                message=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                html_message=html_content,
                fail_silently=False
            )
            
            self.stdout.write("")
            self.stdout.write(self.style.SUCCESS("✓ 邮件发送成功！"))
            self.stdout.write("")
            self.stdout.write(f"  发件人: {settings.EMAIL_HOST_USER}")
            self.stdout.write(f"  收件人: {to_email}")
            self.stdout.write(f"  主题: {subject}")
            self.stdout.write("")
            self.stdout.write("=" * 70)
            self.stdout.write(self.style.SUCCESS("🎉 测试完成！请检查收件箱"))
            self.stdout.write(self.style.WARNING("提示：如果没有收到邮件，请检查垃圾邮件文件夹"))
            self.stdout.write("=" * 70)
            
        except Exception as e:
            self.stdout.write("")
            self.stdout.write(self.style.ERROR(f"✗ 邮件发送失败: {str(e)}"))
            self.stdout.write("")
            self.stdout.write(self.style.WARNING("请检查以下配置："))
            self.stdout.write("  1. EMAIL_HOST_USER 是否正确")
            self.stdout.write("  2. EMAIL_HOST_PASSWORD 是否是Gmail应用专用密码")
            self.stdout.write("  3. 网络连接是否正常")
            self.stdout.write("  4. Gmail账户是否启用了两步验证")
            self.stdout.write("")
            self.stdout.write("=" * 70)

