# 邮件队列系统

## 概述

邮件队列系统用于解决 Gmail SMTP 速率限制问题。通过将邮件加入队列并控制发送速率，避免触发 Gmail 的连接限制（错误 111）。

## 功能特性

- **自动速率控制**: 邮件之间自动延迟 2 秒，避免触发速率限制
- **优先级队列**: 支持设置邮件优先级（1-10，数字越小优先级越高）
- **自动重试**: 发送失败时自动重试，支持指数退避
- **后台处理**: 使用独立线程处理邮件发送，不阻塞主程序
- **自动启动**: Django 应用启动时自动启动邮件队列

## 使用方法

### 1. 异步发送邮件（推荐）

```python
from api.email_queue import send_email_async

# 发送普通邮件
send_email_async(
    subject="测试邮件",
    message="这是纯文本内容",
    recipient_email="user@example.com",
    html_message="<h1>这是 HTML 内容</h1>",
    priority=5  # 可选，默认为 5
)
```

### 2. 在 EmailService 中使用

`EmailService` 已经集成了邮件队列，默认使用异步发送：

```python
from api.email_service import EmailVerificationService

# 发送验证邮件（自动使用队列）
EmailVerificationService.send_verification_email(user)

# 发送密码重置邮件（自动使用队列）
PasswordResetService.send_password_reset_email(user)
```

如果需要同步发送（不推荐），可以设置 `use_queue=False`：

```python
EmailService.send_email(
    subject="紧急邮件",
    template_name="urgent_notification",
    context=context,
    recipient_email="admin@example.com",
    use_queue=False  # 同步发送
)
```

### 3. 直接使用队列对象

```python
from api.email_queue import get_email_queue

# 获取队列实例
email_queue = get_email_queue()

# 检查队列状态
queue_size = email_queue.get_queue_size()
is_empty = email_queue.is_empty()
is_running = email_queue.is_running

# 手动启动/停止（通常不需要）
email_queue.start()
email_queue.stop()
```

## 优先级说明

邮件优先级范围：1-10

- **1-3**: 高优先级（紧急通知、安全警告）
- **4-6**: 普通优先级（验证邮件、密码重置）
- **7-10**: 低优先级（营销邮件、定期报告）

示例：

```python
# 高优先级：安全警告
send_email_async(
    subject="安全警告",
    message="检测到异常登录",
    recipient_email="user@example.com",
    priority=1
)

# 普通优先级：邮箱验证
send_email_async(
    subject="验证您的邮箱",
    message="点击链接验证",
    recipient_email="user@example.com",
    priority=5
)

# 低优先级：营销邮件
send_email_async(
    subject="本周特惠",
    message="查看最新优惠",
    recipient_email="user@example.com",
    priority=8
)
```

## 监控和测试

### 监控队列状态

使用 Django 管理命令监控队列：

```bash
# 持续监控（每 5 秒刷新）
python manage.py monitor_email_queue

# 自定义刷新间隔
python manage.py monitor_email_queue --interval 10

# 只显示一次状态
python manage.py monitor_email_queue --once
```

### 测试邮件队列

运行测试脚本：

```bash
# 完整测试（基本功能、优先级、错误处理）
python test_email_queue.py
```

测试内容：
- 发送多封邮件验证速率控制
- 测试优先级队列
- 测试错误处理和重试机制

## 配置参数

在 `email_queue.py` 中可以调整以下参数：

```python
class EmailQueue:
    def __init__(self, delay_between_emails=2):
        # 邮件之间的延迟（秒）
        self.delay_between_emails = delay_between_emails
```

重试配置：

```python
def _send_email(self, email_data):
    max_retries = 3          # 最大重试次数
    retry_delay = 5          # 初始重试延迟（秒）
    # 使用指数退避：5s, 10s, 20s
```

## 工作原理

1. **邮件入队**: 调用 `send_email_async()` 时，邮件被加入优先级队列
2. **后台处理**: 独立的工作线程从队列中取出邮件
3. **速率控制**: 每封邮件发送后延迟 2 秒（可配置）
4. **自动重试**: 如果发送失败，自动重试最多 3 次
5. **错误处理**: 记录详细日志，便于排查问题

## 常见问题

### Q: 邮件会丢失吗？

A: 不会。邮件在队列中会一直保留直到发送成功或达到最大重试次数。但如果应用崩溃，队列中未发送的邮件会丢失（因为使用内存队列）。

### Q: 如何处理大量邮件？

A: 邮件队列会自动处理，但建议：
- 使用合适的优先级
- 避免短时间内发送大量邮件
- 考虑使用专业的邮件服务（如 SendGrid、Mailgun）

### Q: 为什么还是收到错误 111？

A: 可能原因：
1. 延迟时间不够：增加 `delay_between_emails`
2. Gmail 账户被临时限制：等待一段时间后重试
3. 网络问题：检查网络连接

### Q: 如何查看发送日志？

A: 检查 Django 日志：

```bash
# 查看最近的日志
tail -f logs/django.log

# 搜索邮件相关日志
grep "Email" logs/django.log
```

## 性能考虑

- **内存使用**: 队列使用内存存储，大量邮件会占用内存
- **发送速度**: 默认每 2 秒一封，每小时最多 1800 封
- **线程安全**: 使用线程锁保证并发安全

## 未来改进

- [ ] 持久化队列（使用 Redis 或数据库）
- [ ] 支持批量发送
- [ ] 更详细的统计信息
- [ ] Web 界面监控
- [ ] 邮件发送历史记录

## 相关文件

- `backend/api/email_queue.py` - 邮件队列实现
- `backend/api/email_service.py` - 邮件服务（已集成队列）
- `backend/api/apps.py` - 应用启动配置
- `backend/test_email_queue.py` - 测试脚本
- `backend/api/management/commands/monitor_email_queue.py` - 监控命令
