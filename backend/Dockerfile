FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements-render.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements-render.txt

# 复制项目文件
COPY . .

# 收集静态文件
RUN python manage.py collectstatic --noinput || true

# 暴露端口
EXPOSE 8000

# 启动脚本
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py createcachetable && python create_test_user.py || true && gunicorn robot_warehouse.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120"]
