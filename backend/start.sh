#!/usr/bin/env bash
# Render启动脚本

set -o errexit

echo "🚀 启动应用..."

# 1. 运行数据库迁移
echo "🗄️  运行数据库迁移..."
python manage.py migrate --noinput

# 2. 创建缓存表
echo "💾 创建缓存表..."
python manage.py createcachetable || echo "⚠️  缓存表可能已存在"

# 3. 创建测试用户
echo "👤 创建测试用户..."
python create_test_user.py || echo "⚠️  用户创建失败，但继续启动"

# 4. 启动Gunicorn
echo "🌐 启动Gunicorn服务器..."
exec gunicorn robot_warehouse.wsgi:application \
    --bind 0.0.0.0:$PORT \
    --workers 2 \
    --threads 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    --log-level info
