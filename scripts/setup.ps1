# 项目初始化脚本 (PowerShell)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Cardiff University Equipment Portal Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# 检查 Docker 是否运行
try {
    docker info | Out-Null
} catch {
    Write-Host "错误: Docker 未运行，请先启动 Docker" -ForegroundColor Red
    exit 1
}

# 停止并删除现有容器
Write-Host ""
Write-Host "1. 清理现有容器..." -ForegroundColor Yellow
docker-compose down -v

# 构建镜像
Write-Host ""
Write-Host "2. 构建 Docker 镜像..." -ForegroundColor Yellow
docker-compose build

# 启动服务
Write-Host ""
Write-Host "3. 启动服务..." -ForegroundColor Yellow
docker-compose up -d

# 等待服务启动
Write-Host ""
Write-Host "4. 等待服务启动..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# 运行数据库迁移
Write-Host ""
Write-Host "5. 运行数据库迁移..." -ForegroundColor Yellow
docker-compose exec backend python manage.py migrate

# 创建缓存表
Write-Host ""
Write-Host "6. 创建缓存表..." -ForegroundColor Yellow
docker-compose exec backend python manage.py createcachetable cache_table

# 初始化管理员账号
Write-Host ""
Write-Host "7. 初始化管理员账号..." -ForegroundColor Yellow
docker cp scripts/init_admin.py robot-backend-1:/app/init_admin.py
docker-compose exec backend python /app/init_admin.py

# 收集静态文件
Write-Host ""
Write-Host "8. 收集静态文件..." -ForegroundColor Yellow
docker-compose exec backend python manage.py collectstatic --noinput

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "设置完成！" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "访问地址：" -ForegroundColor Cyan
Write-Host "  前端: http://localhost:3000" -ForegroundColor White
Write-Host "  后端 API: http://localhost:8000/api/" -ForegroundColor White
Write-Host "  管理后台: http://localhost:8000/admin/" -ForegroundColor White
Write-Host ""
Write-Host "管理员登录信息：" -ForegroundColor Cyan
Write-Host "  用户名: admin" -ForegroundColor White
Write-Host "  密码: admin123" -ForegroundColor White
Write-Host ""
Write-Host "查看日志：" -ForegroundColor Cyan
Write-Host "  docker-compose logs -f" -ForegroundColor White
Write-Host ""
Write-Host "停止服务：" -ForegroundColor Cyan
Write-Host "  docker-compose down" -ForegroundColor White
Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
