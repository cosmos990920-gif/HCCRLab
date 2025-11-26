# Quick Start Guide

## Prerequisites

Before you begin, ensure you have the following installed:

- **Docker Desktop** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git**

## Step 1: Clone the Repository

```bash
git clone https://github.com/cosmos990920-gif/HCCRlab-management-system.git
cd robot
```

## Step 2: Start Docker Containers

```bash
docker-compose up -d
```

This will start all services:
- PostgreSQL database (port 5433)
- Redis cache (port 6380)
- Django backend (port 8000)
- Vue.js frontend (port 3001)

**Note:** First-time build may take 5-10 minutes.

## Step 3: Wait for Services to Start

Check if all containers are running:

```bash
docker-compose ps
```

You should see all services with status "Up" or "healthy".

## Step 4: Initialize Database

Run database migrations:

```bash
docker-compose exec backend python manage.py migrate
```

## Step 5: Create Admin User

Create a superuser account:

```bash
docker-compose exec backend python manage.py createsuperuser
```

Follow the prompts to set username, email, and password.

**Quick Option:** Create admin user with default credentials (username: `admin`, password: `admin123`):

```bash
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123', first_name='Admin', last_name='User')"
```

## Step 6: Create Cache Table

```bash
docker-compose exec backend python manage.py createcachetable
```

## Step 7: (Optional) Load Test Data

If you want to populate the system with test data:

```bash
docker-compose exec backend python manage.py seed_data --type development
```

This will create:
- Test users (students, staff)
- Device categories
- Devices and equipment
- Locations and venues
- Sample reservations

## Step 8: Access the Application

### Frontend Application
Open your browser and navigate to:
```
http://localhost:3001
```

**Note:** Frontend compilation may take 1-2 minutes on first start. Wait until you see "App running at" in the logs.

### Backend Admin Panel
```
http://localhost:8000/admin
```

**Default Credentials:**
- Username: `admin`
- Password: `admin123` (or the password you set in Step 5)

### Backend API
```
http://localhost:8000/api
```

API Documentation (Swagger):
```
http://localhost:8000/api/docs/
```

## Verification

### Check Container Status

```bash
docker-compose ps
```

All containers should show "Up" status.

### Check Backend Logs

```bash
docker logs robot-backend-1 --tail 50
```

You should see: `Starting development server at http://0.0.0.0:8000/`

### Check Frontend Logs

```bash
docker logs robot-frontend-1 --tail 50
```

You should see: `App running at: - Local: http://localhost:8080/`

## Common Issues and Solutions

### Issue 1: Port Already in Use

**Error:** `Bind for 0.0.0.0:5432 failed: port is already allocated`

**Solution:** Another service is using the port. The project is configured to use:
- PostgreSQL: 5433 (instead of default 5432)
- Frontend: 3001 (instead of default 3000)
- Backend: 8000
- Redis: 6380 (instead of default 6379)

If you still have conflicts, modify the ports in `docker-compose.yml`.

### Issue 2: Database Connection Error

**Error:** `relation "api_user" does not exist`

**Solution:** Run migrations:
```bash
docker-compose exec backend python manage.py migrate
```

### Issue 3: Frontend Not Loading

**Symptom:** Blank page or "Cannot GET /" error

**Solution:** Frontend is still compiling. Wait 1-2 minutes and refresh. Check logs:
```bash
docker logs robot-frontend-1 -f
```

### Issue 4: Permission Denied

**Error:** `Permission denied` when accessing files

**Solution:** On Linux/Mac, fix permissions:
```bash
sudo chown -R $USER:$USER .
```

### Issue 5: UnicodeDecodeError

**Error:** `UnicodeDecodeError: 'utf-8' codec can't decode byte`

**Solution:** Ensure all environment variables use ASCII characters only (no Chinese, emoji, or special Unicode characters). See `DEPLOYMENT_GUIDE.md` for details.

## Stopping the Application

Stop all containers:
```bash
docker-compose down
```

Stop and remove all data (including database):
```bash
docker-compose down -v
```

## Restarting the Application

```bash
docker-compose restart
```

Or restart a specific service:
```bash
docker-compose restart backend
docker-compose restart frontend
```

## Updating the Application

Pull latest changes:
```bash
git pull origin master
```

Rebuild containers:
```bash
docker-compose down
docker-compose up -d --build
```

Run migrations if there are database changes:
```bash
docker-compose exec backend python manage.py migrate
```

## Development Workflow

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Execute Commands in Container

```bash
# Django shell
docker-compose exec backend python manage.py shell

# Database shell
docker-compose exec db psql -U devuser -d devdb

# Install Python packages
docker-compose exec backend pip install package-name

# Install Node packages
docker-compose exec frontend npm install package-name
```

### Run Tests

```bash
# Backend tests
docker-compose exec backend python manage.py test

# Frontend tests
docker-compose exec frontend npm run test
```

## Default Test Accounts

After loading test data, you can use these accounts:

### Admin Account
- Username: `admin`
- Password: `admin123`
- Role: Administrator

### Student Account
- Username: `student1`
- Password: `student123`
- Student ID: `S12345678`
- Role: Student

### Staff Account
- Username: `staff1`
- Password: `staff123`
- Role: Lab Staff

## Project Structure

```
robot/
├── backend/              # Django backend
│   ├── api/             # Main API application
│   ├── robot_warehouse/ # Django settings
│   └── requirements.txt # Python dependencies
├── frontend/            # Vue.js frontend
│   ├── src/            # Source code
│   └── package.json    # Node dependencies
├── scripts/            # Utility scripts
├── docker-compose.yml  # Docker configuration
├── Dockerfile.backend  # Backend Docker image
└── Dockerfile.frontend # Frontend Docker image
```

## Next Steps

1. **Explore the Admin Panel**: http://localhost:8000/admin
   - Manage users, devices, reservations
   - Configure system settings
   - View activity logs

2. **Try the Frontend**: http://localhost:3001
   - Browse available devices
   - Make a reservation
   - View your reservations

3. **Read the Documentation**:
   - `DEPLOYMENT_GUIDE.md` - Detailed deployment instructions
   - `GOVERNANCE_TABLES.md` - System configuration and rules
   - `README.md` - Project overview

4. **Configure Email** (Optional):
   - Edit `docker-compose.yml`
   - Set `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`
   - Restart backend: `docker-compose restart backend`

## Getting Help

- Check logs: `docker-compose logs -f`
- View documentation: See `DEPLOYMENT_GUIDE.md`
- Report issues: https://github.com/sunersky/robot/issues

## Clean Installation

If you encounter persistent issues, perform a clean installation:

```bash
# Stop all containers
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Remove all volumes
docker volume prune -f

# Rebuild from scratch
docker-compose up -d --build

# Re-initialize database
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py createcachetable
```

## Production Deployment

For production deployment, see `DEPLOYMENT_GUIDE.md` for:
- Security configurations
- Environment variables
- SSL/TLS setup
- Performance optimization
- Backup strategies

---

**Congratulations!** 🎉 Your Robot Warehouse Management System is now running!

Access the application at http://localhost:3001 and start managing your laboratory equipment.
