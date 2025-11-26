# Deployment Guide

## Common Issues and Solutions

### UnicodeDecodeError when connecting to PostgreSQL

**Error Message:**
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xd6 in position 83: invalid continuation byte
```

**Cause:**
This error occurs when there are non-UTF-8 characters in the database connection string or environment variables.

**Solutions:**

#### 1. Clean PostgreSQL Data Volume

If you have existing PostgreSQL data with encoding issues:

```bash
# Stop all containers
docker-compose down

# Remove PostgreSQL volume
docker volume rm robot_postgres_data

# Start fresh
docker-compose up -d
```

#### 2. Ensure All Environment Variables are ASCII

Check your `.env` file and `docker-compose.yml` for:
- ❌ Chinese characters (中文)
- ❌ Emoji (😀)
- ❌ Special Unicode characters
- ✅ Only use ASCII characters (A-Z, a-z, 0-9, basic punctuation)

**Example of SAFE configuration:**
```env
DB_NAME=devdb
DB_USER=devuser
DB_PASSWORD=devpass123
EMAIL_HOST_USER=user@example.com
```

**Example of UNSAFE configuration:**
```env
DB_NAME=开发数据库  # ❌ Chinese characters
DB_USER=用户  # ❌ Chinese characters
DB_PASSWORD=密码😀  # ❌ Emoji
```

#### 3. Use Environment Variables Instead of Direct Values

In `docker-compose.yml`, use environment variables:

```yaml
backend:
  environment:
    - POSTGRES_DB=${DB_NAME:-devdb}
    - POSTGRES_USER=${DB_USER:-devuser}
    - POSTGRES_PASSWORD=${DB_PASSWORD:-devpass}
```

#### 4. Set PostgreSQL Encoding Explicitly

Ensure PostgreSQL is initialized with UTF-8:

```yaml
db:
  environment:
    - POSTGRES_INITDB_ARGS=--encoding=UTF-8 --lc-collate=C --lc-ctype=C
```

#### 5. Check Django Settings

In `settings.py`, ensure database configuration uses UTF-8:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'devdb'),
        'USER': os.getenv('DB_USER', 'devuser'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'devpass'),
        'HOST': os.getenv('DB_HOST', 'db'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'OPTIONS': {
            'client_encoding': 'UTF8',
        }
    }
}
```

## Deployment Steps

### 1. Clone Repository

```bash
git clone https://github.com/sunersky/robot.git
cd robot
```

### 2. Create Environment File

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and set your values (ASCII only!).

### 3. Build and Start Containers

```bash
docker-compose up -d
```

### 4. Check Logs

```bash
# Check backend logs
docker-compose logs backend

# Check database logs
docker-compose logs db
```

### 5. Create Superuser

```bash
docker-compose exec backend python manage.py createsuperuser
```

### 6. Access Application

- Frontend: http://localhost:3001
- Backend API: http://localhost:8000
- Admin Panel: http://localhost:8000/admin

## Troubleshooting

### Container won't start

```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs [service-name]

# Restart specific service
docker-compose restart [service-name]
```

### Database connection issues

```bash
# Check if database is ready
docker-compose exec db pg_isready -U devuser -d devdb

# Connect to database
docker-compose exec db psql -U devuser -d devdb
```

### Reset everything

```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Start fresh
docker-compose up -d --build
```

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in environment variables
2. Use strong, random `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Use environment-specific database credentials
5. Set up proper SSL/TLS certificates
6. Configure reverse proxy (nginx)
7. Use production-grade WSGI server (gunicorn)
8. Set up monitoring and logging
9. Configure automated backups
10. Use secrets management (not plain text passwords)

## Security Checklist

- [ ] Change default passwords
- [ ] Use strong SECRET_KEY
- [ ] Set DEBUG=False in production
- [ ] Configure ALLOWED_HOSTS properly
- [ ] Use HTTPS in production
- [ ] Keep dependencies updated
- [ ] Regular security audits
- [ ] Backup database regularly
- [ ] Use environment variables for secrets
- [ ] Enable CSRF protection
- [ ] Configure CORS properly
