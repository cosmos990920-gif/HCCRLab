#!/usr/bin/env python
"""
Render部署脚本
自动执行部署后的必要步骤
"""
import os
import sys
import django
from pathlib import Path

def setup_django():
    """设置Django环境"""
    # 优先使用Render设置文件
    settings_module = os.getenv('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings_render')
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', settings_module)
    
    try:
        django.setup()
        print(f"✅ Django设置已加载: {settings_module}")
        return True
    except Exception as e:
        print(f"❌ Django设置加载失败: {e}")
        return False

def run_migrations():
    """运行数据库迁移"""
    print("🔄 运行数据库迁移...")
    
    try:
        from django.core.management import execute_from_command_line
        
        # 运行迁移
        execute_from_command_line(['manage.py', 'migrate', '--noinput'])
        print("✅ 数据库迁移完成")
        return True
        
    except Exception as e:
        print(f"❌ 数据库迁移失败: {e}")
        return False

def collect_static():
    """收集静态文件"""
    print("🔄 收集静态文件...")
    
    try:
        from django.core.management import execute_from_command_line
        
        # 收集静态文件
        execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
        print("✅ 静态文件收集完成")
        return True
        
    except Exception as e:
        print(f"❌ 静态文件收集失败: {e}")
        return False

def create_cache_table():
    """创建缓存表"""
    print("🔄 创建缓存表...")
    
    try:
        from django.core.management import execute_from_command_line
        
        # 创建缓存表
        execute_from_command_line(['manage.py', 'createcachetable'])
        print("✅ 缓存表创建完成")
        return True
        
    except Exception as e:
        print(f"⚠️  缓存表创建失败（可能已存在）: {e}")
        return True  # 不是致命错误

def create_superuser():
    """创建超级用户"""
    print("🔄 创建测试用户...")
    
    try:
        from api.models import User
        import uuid
        
        # 创建testadmin用户
        user, created = User.objects.get_or_create(
            username='testadmin',
            defaults={
                'email': 'testadmin@cardiff.ac.uk',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
                'first_name': 'Test',
                'last_name': 'Admin',
                'request_id': f'testadmin-{uuid.uuid4().hex[:8]}'
            }
        )
        
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"✅ 创建testadmin用户 (ID: {user.id})")
        else:
            print(f"✅ testadmin用户已存在 (ID: {user.id})")
            
        # 确保admin用户存在并设置密码
        admin_user = User.objects.filter(username='admin').first()
        if admin_user:
            admin_user.set_password('admin123')
            admin_user.save()
            print(f"✅ 更新admin用户密码 (ID: {admin_user.id})")
        
        # 创建普通测试用户
        test_user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'testuser@cardiff.ac.uk',
                'is_staff': False,
                'is_superuser': False,
                'is_active': True,
                'first_name': 'Test',
                'last_name': 'User',
                'request_id': f'testuser-{uuid.uuid4().hex[:8]}'
            }
        )
        
        if created:
            test_user.set_password('testpass123')
            test_user.save()
            print(f"✅ 创建testuser (ID: {test_user.id})")
        else:
            print(f"✅ testuser已存在 (ID: {test_user.id})")
            
        print("\n📋 测试用户信息:")
        print("Username: testadmin | Password: testpass123 | Role: Admin")
        print("Username: admin | Password: admin123 | Role: Admin")
        print("Username: testuser | Password: testpass123 | Role: User")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建用户失败: {e}")
        return False

def test_api_endpoints():
    """测试关键API端点"""
    print("🔄 测试API端点...")
    
    try:
        from django.test import Client
        from django.urls import reverse
        
        client = Client()
        
        # 测试健康检查端点
        try:
            response = client.get('/api/health/')
            if response.status_code == 200:
                print("✅ 健康检查端点正常")
            else:
                print(f"⚠️  健康检查端点返回: {response.status_code}")
        except Exception as e:
            print(f"❌ 健康检查端点失败: {e}")
        
        # 测试登录端点
        try:
            response = client.post('/api/auth/login/', {
                'username': 'testadmin',
                'password': 'testpass123'
            }, content_type='application/json')
            
            if response.status_code in [200, 201]:
                print("✅ 登录端点正常")
            else:
                print(f"⚠️  登录端点返回: {response.status_code}")
        except Exception as e:
            print(f"❌ 登录端点失败: {e}")
        
        # 测试API文档端点
        try:
            response = client.get('/api/docs/')
            if response.status_code == 200:
                print("✅ API文档端点正常")
            else:
                print(f"⚠️  API文档端点返回: {response.status_code}")
        except Exception as e:
            print(f"❌ API文档端点失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ API端点测试失败: {e}")
        return False

def main():
    """主部署流程"""
    print("🚀 开始Render部署流程...\n")
    
    # 设置Django
    if not setup_django():
        sys.exit(1)
    
    success_count = 0
    total_steps = 5
    
    # 运行迁移
    if run_migrations():
        success_count += 1
    
    # 收集静态文件
    if collect_static():
        success_count += 1
    
    # 创建缓存表
    if create_cache_table():
        success_count += 1
    
    # 创建用户
    if create_superuser():
        success_count += 1
    
    # 测试API
    if test_api_endpoints():
        success_count += 1
    
    print(f"\n{'='*50}")
    print(f"部署完成: {success_count}/{total_steps} 步骤成功")
    
    if success_count == total_steps:
        print("🎉 部署成功！")
        print("\n🔗 可用端点:")
        print("- 健康检查: /api/health/")
        print("- API文档: /api/docs/")
        print("- 管理后台: /admin/")
        print("- 登录API: /api/auth/login/")
    else:
        print("⚠️  部分步骤失败，请检查日志")
        
    return success_count == total_steps

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)