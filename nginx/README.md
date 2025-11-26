# NGINX Configuration

这个目录包含了项目的 NGINX 配置文件。

## 文件说明

### `nginx.conf`
主要的 NGINX 配置文件，包含：
- 基本的 NGINX 设置
- Gzip 压缩配置
- 安全头设置
- 速率限制配置
- 日志配置

### `default.conf`
虚拟主机配置文件，包含：
- 上游服务器定义（backend 和 frontend）
- HTTP 服务器配置
- API 路由和代理设置
- 静态文件服务
- 安全配置
- HTTPS 配置模板（生产环境使用）

## 使用方法

### 开发环境
配置文件已经为开发环境优化，可以直接使用：
```bash
docker-compose -f docker-compose.prod.yml up
```

### 生产环境
1. 取消注释 HTTPS 服务器配置
2. 配置 SSL 证书路径
3. 修改 `server_name` 为实际域名
4. 将 SSL 证书文件放在 `ssl/` 目录下

## 配置特性

### 安全特性
- 速率限制（API: 10req/s, 登录: 5req/m）
- 安全头设置
- 敏感文件访问阻止
- CORS 配置

### 性能优化
- Gzip 压缩
- 静态文件缓存
- Keep-alive 连接
- 多进程处理

### 监控
- 健康检查端点 `/health`
- 访问日志和错误日志
- 详细的日志格式

## 自定义配置

如需修改配置，请编辑相应的配置文件并重启 NGINX 容器：
```bash
docker-compose -f docker-compose.prod.yml restart nginx