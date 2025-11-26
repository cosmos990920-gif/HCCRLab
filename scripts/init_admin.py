#!/usr/bin/env python
"""
初始化管理员账号脚本
只创建一个管理员账号：admin / admin123
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def init_admin():
    """创建管理员账号"""
    print("=" * 60)
    print("初始化管理员账号")
    print("=" * 60)
    
    # 检查是否已存在管理员账号
    if User.objects.filter(username='admin').exists():
        print("✓ 管理员账号已存在")
        admin = User.objects.get(username='admin')
        print(f"  用户名: {admin.username}")
        print(f"  邮箱: {admin.email}")
        print(f"  是否为管理员: {admin.is_staff}")
        print(f"  是否为超级用户: {admin.is_superuser}")
        return
    
    # 创建管理员账号
    try:
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@cardiff.ac.uk',
            password='admin123',
            first_name='Admin',
            last_name='User',
            email_verified=True
        )
        print("✓ 管理员账号创建成功")
        print(f"  用户名: admin")
        print(f"  密码: admin123")
        print(f"  邮箱: {admin.email}")
        print(f"  是否为管理员: {admin.is_staff}")
        print(f"  是否为超级用户: {admin.is_superuser}")
    except Exception as e:
        print(f"✗ 创建管理员账号失败: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("初始化完成")
    print("=" * 60)
    print("\n登录信息：")
    print("  管理后台: http://localhost:8000/admin/")
    print("  用户名: admin")
    print("  密码: admin123")
    print("\n" + "=" * 60)

if __name__ == '__main__':
    init_admin()
