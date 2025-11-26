#!/usr/bin/env python
"""
紧急修复脚本 - 用于快速解决Render 500错误
"""
import os
import sys
import traceback

def test_django_import():
    """测试Django基本导入"""
    print("🔍 测试Django导入...")
    try:
        import django
        print(f"✅ Django版本: {django.get_version()}")
        return True
    except ImportError as e:
        print(f"❌ Django导入失败: {e}")
        return False

def test_settings_import():
    """测试设置文件导入"""
    print("🔍 测试设置文件导入...")
    
    # 尝试不同的设置文件
    settings_modules = [
        'robot_warehouse.settings_minimal',
        'robot_warehouse.settings_render', 
        'robot_warehouse.settings'
    ]
    
    for settings_module in settings_modules:
        try:
            print(f"   尝试: {settings_module}")
            os.environ['DJANGO_SETTINGS_MODULE'] = settings_module
            
            import django
            django.setup()
            
            from django.conf import settings
            print(f"✅ 成功加载: {settings_module}")
            print(f"   DEBUG: {settings.DEBUG}")
            print(f"   ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
            return settings_module
            
        except Exception as e:
            print(f"❌ 失败: {settings_module} - {e}")
            continue
    
    return None

def test_database_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
        print("✅ 数据库连接正常")
        return True
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_url_patterns():
    """测试URL配置"""
    print("🔍 测试URL配置...")
    try:
        from django.urls import get_resolver
        resolver = get_resolver()
        print("✅ URL配置正常")
        return True
    except Exception as e:
        print(f"❌ URL配置失败: {e}")
        return False

def test_api_app():
    """测试API应用"""
    print("🔍 测试API应用...")
    try:
        from api.models import User
        print("✅ API模型导入正常")
        
        # 测试用户模型
        user_count = User.objects.count()
        print(f"✅ 用户数量: {user_count}")
        return True
    except Exception as e:
        print(f"❌ API应用测试失败: {e}")
        return False

def test_wsgi_application():
    """测试WSGI应用创建"""
    print("🔧 测试WSGI应用...")
    try:
        from django.core.wsgi import get_wsgi_application
        application = get_wsgi_application()
        print("✅ WSGI应用创建成功")
        return True
    except Exception as e:
        print(f"❌ WSGI应用创建失败: {e}")
        return False

def test_basic_views():
    """测试基本视图功能"""
    print("🔍 测试基本视图...")
    try:
        from django.http import JsonResponse
        print("✅ Django HTTP响应模块正常")
        return True
    except Exception as e:
        print(f"❌ 基本视图测试失败: {e}")
        return False

def main():
    """主修复流程"""
    print("🚨 开始紧急修复流程...\n")
    
    # 测试基本导入
    if not test_django_import():
        print("❌ Django导入失败，无法继续")
        return False
    
    # 测试设置文件
    working_settings = test_settings_import()
    if not working_settings:
        print("❌ 所有设置文件都无法加载")
        return False
    
    print(f"\n✅ 使用设置文件: {working_settings}")
    
    # 测试数据库
    db_ok = test_database_connection()
    
    # 测试URL配置
    url_ok = test_url_patterns()
    
    # 测试API应用
    api_ok = test_api_app()
    
    # 测试WSGI应用
    wsgi_ok = test_wsgi_application()
    
    # 测试基本视图
    views_ok = test_basic_views()
    
    print(f"\n{'='*50}")
    print("🔧 紧急修复建议:")
    
    if working_settings == 'robot_warehouse.settings_minimal':
        print("1. 使用最小化设置文件:")
        print("   export DJANGO_SETTINGS_MODULE=robot_warehouse.settings_minimal")
    
    if not db_ok:
        print("2. 数据库问题 - 尝试:")
        print("   python manage.py migrate --run-syncdb")
    
    if not url_ok:
        print("3. URL配置问题 - 检查urls.py文件")
    
    if not api_ok:
        print("4. API应用问题 - 检查models.py和apps.py")
    
    print("\n🚀 快速启动命令:")
    print("DJANGO_SETTINGS_MODULE=robot_warehouse.settings_minimal python manage.py runserver")
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ 紧急修复脚本失败: {e}")
        print(f"详细错误: {traceback.format_exc()}")
        sys.exit(1)