# 性能测试脚本
# 用于测试优化后的性能改进

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  性能测试脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 配置
$API_BASE_URL = "http://localhost:8000"
$FRONTEND_URL = "http://localhost:8080"

# 检查后端是否运行
Write-Host "检查后端服务..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$API_BASE_URL/api/health/" -Method GET -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✓ 后端服务正常运行" -ForegroundColor Green
} catch {
    Write-Host "✗ 后端服务未运行或无法访问" -ForegroundColor Red
    Write-Host "请先启动后端服务: cd backend && python manage.py runserver" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试 1: MyBooking API 性能" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 获取访问令牌（需要先登录）
Write-Host ""
Write-Host "提示: 此测试需要有效的访问令牌" -ForegroundColor Yellow
Write-Host "请确保已登录系统并获取了 access_token" -ForegroundColor Yellow
Write-Host ""

$token = Read-Host "请输入访问令牌 (access_token)"

if ([string]::IsNullOrWhiteSpace($token)) {
    Write-Host "未提供访问令牌，跳过 API 测试" -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "测试 Enhanced Reservations API..." -ForegroundColor Cyan
    
    $headers = @{
        "Authorization" = "Bearer $token"
        "Content-Type" = "application/json"
    }
    
    # 测试 3 次取平均值
    $times = @()
    for ($i = 1; $i -le 3; $i++) {
        Write-Host "  第 $i 次请求..." -ForegroundColor Gray
        $startTime = Get-Date
        try {
            $response = Invoke-WebRequest -Uri "$API_BASE_URL/api/enhanced-reservations/?user=current&page_size=50&ordering=-created_at" -Headers $headers -Method GET -TimeoutSec 30 -ErrorAction Stop
            $endTime = Get-Date
            $duration = ($endTime - $startTime).TotalMilliseconds
            $times += $duration
            
            # 检查响应头中的性能信息
            $queryCount = $response.Headers['X-Query-Count']
            $queryTime = $response.Headers['X-Query-Time']
            
            Write-Host "    响应时间: $([math]::Round($duration, 2)) ms" -ForegroundColor White
            if ($queryCount) {
                Write-Host "    数据库查询数: $queryCount" -ForegroundColor White
            }
            if ($queryTime) {
                Write-Host "    查询总时间: $queryTime s" -ForegroundColor White
            }
        } catch {
            Write-Host "    请求失败: $($_.Exception.Message)" -ForegroundColor Red
        }
        Start-Sleep -Milliseconds 500
    }
    
    if ($times.Count -gt 0) {
        $avgTime = ($times | Measure-Object -Average).Average
        $minTime = ($times | Measure-Object -Minimum).Minimum
        $maxTime = ($times | Measure-Object -Maximum).Maximum
        
        Write-Host ""
        Write-Host "性能统计:" -ForegroundColor Green
        Write-Host "  平均响应时间: $([math]::Round($avgTime, 2)) ms" -ForegroundColor White
        Write-Host "  最快响应时间: $([math]::Round($minTime, 2)) ms" -ForegroundColor White
        Write-Host "  最慢响应时间: $([math]::Round($maxTime, 2)) ms" -ForegroundColor White
        
        # 性能评估
        Write-Host ""
        if ($avgTime -lt 1000) {
            Write-Host "✓ 性能优秀 (< 1秒)" -ForegroundColor Green
        } elseif ($avgTime -lt 2000) {
            Write-Host "✓ 性能良好 (1-2秒)" -ForegroundColor Green
        } elseif ($avgTime -lt 5000) {
            Write-Host "⚠ 性能一般 (2-5秒)" -ForegroundColor Yellow
        } else {
            Write-Host "✗ 性能较差 (> 5秒)" -ForegroundColor Red
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试 2: Feedback API 性能" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

if (-not [string]::IsNullOrWhiteSpace($token)) {
    Write-Host ""
    Write-Host "测试 Feedback API..." -ForegroundColor Cyan
    
    $times = @()
    for ($i = 1; $i -le 3; $i++) {
        Write-Host "  第 $i 次请求..." -ForegroundColor Gray
        $startTime = Get-Date
        try {
            $response = Invoke-WebRequest -Uri "$API_BASE_URL/api/feedback/?ordering=-created_at" -Headers $headers -Method GET -TimeoutSec 30 -ErrorAction Stop
            $endTime = Get-Date
            $duration = ($endTime - $startTime).TotalMilliseconds
            $times += $duration
            
            $queryCount = $response.Headers['X-Query-Count']
            $queryTime = $response.Headers['X-Query-Time']
            
            Write-Host "    响应时间: $([math]::Round($duration, 2)) ms" -ForegroundColor White
            if ($queryCount) {
                Write-Host "    数据库查询数: $queryCount" -ForegroundColor White
            }
            if ($queryTime) {
                Write-Host "    查询总时间: $queryTime s" -ForegroundColor White
            }
        } catch {
            Write-Host "    请求失败: $($_.Exception.Message)" -ForegroundColor Red
        }
        Start-Sleep -Milliseconds 500
    }
    
    if ($times.Count -gt 0) {
        $avgTime = ($times | Measure-Object -Average).Average
        $minTime = ($times | Measure-Object -Minimum).Minimum
        $maxTime = ($times | Measure-Object -Maximum).Maximum
        
        Write-Host ""
        Write-Host "性能统计:" -ForegroundColor Green
        Write-Host "  平均响应时间: $([math]::Round($avgTime, 2)) ms" -ForegroundColor White
        Write-Host "  最快响应时间: $([math]::Round($minTime, 2)) ms" -ForegroundColor White
        Write-Host "  最慢响应时间: $([math]::Round($maxTime, 2)) ms" -ForegroundColor White
        
        Write-Host ""
        if ($avgTime -lt 500) {
            Write-Host "✓ 性能优秀 (< 0.5秒)" -ForegroundColor Green
        } elseif ($avgTime -lt 1000) {
            Write-Host "✓ 性能良好 (0.5-1秒)" -ForegroundColor Green
        } elseif ($avgTime -lt 2000) {
            Write-Host "⚠ 性能一般 (1-2秒)" -ForegroundColor Yellow
        } else {
            Write-Host "✗ 性能较差 (> 2秒)" -ForegroundColor Red
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  前端性能测试说明" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "请在浏览器中执行以下步骤:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. 打开浏览器开发者工具 (F12)" -ForegroundColor White
Write-Host "2. 切换到 Console 标签页" -ForegroundColor White
Write-Host "3. 访问 MyBooking 页面" -ForegroundColor White
Write-Host "4. 在控制台运行: window.performanceMonitor.printReport()" -ForegroundColor White
Write-Host "5. 查看性能报告" -ForegroundColor White
Write-Host ""
Write-Host "测试 Feedback 提交刷新:" -ForegroundColor Yellow
Write-Host "1. 访问 Report Issue 页面" -ForegroundColor White
Write-Host "2. 提交一个新的 feedback" -ForegroundColor White
Write-Host "3. 观察列表是否立即显示新记录" -ForegroundColor White
Write-Host "4. 预期: 应在 0.5 秒内显示" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试完成" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "详细优化方案请查看: PERFORMANCE_OPTIMIZATION_PLAN.md" -ForegroundColor Cyan
