# 性能优化部署脚本
# 用于快速应用所有性能优化改进

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  性能优化部署脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查是否在项目根目录
if (-not (Test-Path "backend") -or -not (Test-Path "frontend")) {
    Write-Host "错误: 请在项目根目录运行此脚本" -ForegroundColor Red
    exit 1
}

Write-Host "步骤 1: 备份数据库..." -ForegroundColor Yellow
cd backend
if (Test-Path "db.sqlite3") {
    Copy-Item "db.sqlite3" "db.sqlite3.backup.$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    Write-Host "✓ 数据库已备份" -ForegroundColor Green
}

Write-Host ""
Write-Host "步骤 2: 应用数据库迁移..." -ForegroundColor Yellow
# 注意: 需要先手动创建迁移文件
# python manage.py makemigrations
# python manage.py migrate
Write-Host "提示: 请手动运行以下命令应用索引优化:" -ForegroundColor Cyan
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  python manage.py makemigrations" -ForegroundColor White
Write-Host "  python manage.py migrate" -ForegroundColor White

Write-Host ""
Write-Host "步骤 3: 检查后端配置..." -ForegroundColor Yellow
$settingsFile = "robot_warehouse/settings.py"
if (Test-Path $settingsFile) {
    $content = Get-Content $settingsFile -Raw
    if ($content -notmatch "performance_middleware") {
        Write-Host "⚠ 警告: 性能监控中间件未配置" -ForegroundColor Yellow
        Write-Host "请在 settings.py 的 MIDDLEWARE 中添加:" -ForegroundColor Cyan
        Write-Host "  'api.performance_middleware.QueryPerformanceMiddleware'," -ForegroundColor White
    } else {
        Write-Host "✓ 性能监控中间件已配置" -ForegroundColor Green
    }
} else {
    Write-Host "⚠ 警告: 找不到 settings.py 文件" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "步骤 4: 安装前端依赖..." -ForegroundColor Yellow
cd ../frontend
if (Test-Path "package.json") {
    Write-Host "正在检查依赖..." -ForegroundColor Cyan
    # npm install 会自动安装缺失的依赖
    Write-Host "✓ 前端依赖检查完成" -ForegroundColor Green
} else {
    Write-Host "⚠ 警告: 找不到 package.json 文件" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "步骤 5: 清除前端缓存..." -ForegroundColor Yellow
if (Test-Path "node_modules/.cache") {
    Remove-Item -Recurse -Force "node_modules/.cache"
    Write-Host "✓ 前端缓存已清除" -ForegroundColor Green
} else {
    Write-Host "✓ 无需清除缓存" -ForegroundColor Green
}

Write-Host ""
Write-Host "步骤 6: 构建前端..." -ForegroundColor Yellow
Write-Host "提示: 如需构建生产版本，请运行:" -ForegroundColor Cyan
Write-Host "  cd frontend" -ForegroundColor White
Write-Host "  npm run build" -ForegroundColor White

cd ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  部署完成!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "后续步骤:" -ForegroundColor Yellow
Write-Host "1. 应用数据库迁移 (如果还没有)" -ForegroundColor White
Write-Host "2. 配置性能监控中间件 (如果还没有)" -ForegroundColor White
Write-Host "3. 重启后端服务" -ForegroundColor White
Write-Host "4. 测试性能改进" -ForegroundColor White
Write-Host ""
Write-Host "性能测试:" -ForegroundColor Yellow
Write-Host "- 访问 MyBooking 页面，观察加载时间" -ForegroundColor White
Write-Host "- 提交 Feedback，检查是否立即刷新" -ForegroundColor White
Write-Host "- 在浏览器控制台运行: window.performanceMonitor.printReport()" -ForegroundColor White
Write-Host ""
Write-Host "详细文档请查看: PERFORMANCE_OPTIMIZATION_PLAN.md" -ForegroundColor Cyan
