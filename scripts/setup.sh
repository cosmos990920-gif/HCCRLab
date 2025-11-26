#!/bin/bash
# 项目初始化脚本

echo "=========================================="
echo "Cardiff University Equipment Portal Setup"
echo "=========================================="

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "错误: Docker 未运行，请先启动 Docker"
    exit 1
fi

# 停止并删除现有容器
echo ""
echo "1. 清理现有容器..."
docker-compose down -v

# 构建镜像
echo ""
echo "2. 构建 Docker 镜像..."
docker-compose build

# 启动服务
echo ""
echo "3. 启动服务..."
docker-compose up -d

# 等待服务启动
echo ""
echo "4. 等待服务启动..."
sleep 10

# 运行数据库迁移
echo ""
echo "5. 运行数据库迁移..."
docker-compose exec backend python manage.py migrate

# 创建缓存表
echo ""
echo "6. 创建缓存表..."
docker-compose exec backend python manage.py createcachetable cache_table || echo "缓存表已存在"

# 初始化管理员账号
echo ""
echo "7. 初始化管理员账号..."
docker cp scripts/init_admin.py robot-backend-1:/app/init_admin.py
docker-compose exec backend python /app/init_admin.py

# 收集静态文件
echo ""
echo "8. 收集静态文件..."
docker-compose exec backend python manage.py collectstatic --noinput

echo ""
echo "=========================================="
echo "设置完成！"
echo "=========================================="
echo ""
echo "访问地址："
echo "  前端: http://localhost:3000"
echo "  后端 API: http://localhost:8000/api/"
echo "  管理后台: http://localhost:8000/admin/"
echo ""
echo "管理员登录信息："
echo "  用户名: admin"
echo "  密码: admin123"
echo ""
echo "查看日志："
echo "  docker-compose logs -f"
echo ""
echo "停止服务："
echo "  docker-compose down"
echo ""
echo "=========================================="
