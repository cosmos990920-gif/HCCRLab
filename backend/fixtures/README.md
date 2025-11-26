# Test Data Fixtures and Management System

This directory contains a comprehensive test data management system for the Robot Warehouse Management System. It provides tools for creating, managing, and restoring test data for different environments and testing scenarios.

## 📁 Directory Structure

```
fixtures/
├── __init__.py                 # Package initialization
├── base_fixtures.py           # Base fixtures for foundational data
├── test_scenarios.py          # Specific test scenarios
├── user_roles.py              # User roles and permissions
├── data_seeder.py             # Main data seeding orchestrator
├── backup_restore.py          # Backup and restore functionality
├── backups/                   # Directory for data backups
└── README.md                  # This documentation
```

## 🚀 Quick Start

### Using Django Management Commands (Recommended)

```bash
# Seed development data
python manage.py seed_data --type development --clear

# Create a backup
python manage.py backup_data backup --name my_backup --include-media

# Restore from backup
python manage.py backup_data restore my_backup

# Create specific test scenarios
python manage.py create_test_scenarios --scenario all

# Quick restore to predefined state
python manage.py backup_data quick development
```

### Using Direct Python Scripts

```bash
# Enhanced sample data creation
python create_sample_data.py --type development --clear --backup

# Direct data seeding
python fixtures/data_seeder.py --type testing --clear

# Backup and restore operations
python fixtures/backup_restore.py backup --name test_backup
python fixtures/backup_restore.py restore test_backup
```

## 📊 Data Types

### 1. Minimal Data
- Basic users (admin, student)
- Essential categories and locations
- Few sample devices
- **Use case**: Quick setup, basic functionality testing

```bash
python manage.py seed_data --type minimal
```

### 2. Development Data
- Comprehensive user roles
- Full device catalog
- Sample reservations and feedback
- Test scenarios included
- **Use case**: Full-featured development environment

```bash
python manage.py seed_data --type development
```

### 3. Testing Data
- All test scenarios
- Edge cases and boundary conditions
- Permission testing data
- **Use case**: Automated testing, QA validation

```bash
python manage.py seed_data --type testing
```

### 4. Production Demo Data
- Realistic, production-like data
- Professional device descriptions
- Clean, presentable content
- **Use case**: Demos, staging environments

```bash
python manage.py seed_data --type production_demo
```

## 🎭 Test Scenarios

### Available Scenarios

1. **Reservation Conflicts**: Overlapping reservations for testing conflict detection
2. **Device Maintenance**: Devices in maintenance status with notifications
3. **Feedback Workflow**: Feedback in different states (open, in_progress, resolved)
4. **User Activity Tracking**: Various user activities for analytics testing
5. **Notification System**: Different notification types and priorities
6. **Audit Logging**: System audit trail entries
7. **User Roles**: Users with different permission levels

### Creating Specific Scenarios

```bash
# Create all scenarios
python manage.py create_test_scenarios --scenario all

# Create specific scenario
python manage.py create_test_scenarios --scenario reservation_conflicts

# Clear existing data first
python manage.py create_test_scenarios --scenario feedback_workflow --clear-existing
```

## 👥 User Roles and Permissions

The system creates users with different roles and permission levels:

### System Administrators
- **Username**: `sysadmin`
- **Password**: `sysadmin123`
- **Permissions**: Full system access

### Lab Managers
- **Username**: `labmanager1`, `labmanager2`
- **Password**: `manager123`
- **Permissions**: Equipment and reservation management

### Lab Technicians
- **Username**: `technician1`, `technician2`
- **Password**: `tech123`
- **Permissions**: Equipment maintenance, view-only access

### Teaching Staff
- **Username**: `professor1`, `lecturer1`
- **Password**: `prof123`, `lect123`
- **Permissions**: Course-related equipment access

### Graduate Students
- **Username**: `gradstudent1`, `gradstudent2`
- **Password**: `grad123`
- **Permissions**: Extended research access

### Undergraduate Students
- **Username**: `undergrad1`, `undergrad2`, `undergrad3`
- **Password**: `student123`
- **Permissions**: Basic coursework access

## 💾 Backup and Restore System

### Creating Backups

```bash
# Create timestamped backup
python manage.py backup_data backup

# Create named backup with media files
python manage.py backup_data backup --name my_backup --include-media

# Create predefined snapshots
python manage.py backup_data snapshots
```

### Restoring Backups

```bash
# List available backups
python manage.py backup_data list

# Restore specific backup
python manage.py backup_data restore my_backup

# Restore without clearing existing data
python manage.py backup_data restore my_backup --no-clear

# Quick restore to predefined state
python manage.py backup_data quick development
```

### Backup Contents

Each backup includes:
- **Database dump**: Complete data export
- **Individual model dumps**: Granular restoration options
- **Media files**: User uploads and device images (optional)
- **Metadata**: Backup information and statistics

## 🔧 Advanced Usage

### Custom Data Seeding

```python
from fixtures.data_seeder import DataSeeder

seeder = DataSeeder()
result = seeder.seed_with_options(
    seed_type='development',
    clear_data=True,
    run_migrations=True,
    collect_static=False
)
```

### Creating Custom Scenarios

```python
from fixtures.test_scenarios import TestScenarios

scenarios = TestScenarios()
# Create your custom scenario
custom_data = scenarios.scenario_reservation_conflicts()
```

### Backup Management

```python
from fixtures.backup_restore import BackupRestoreManager

manager = BackupRestoreManager()

# Create backup
backup_path = manager.create_backup('my_backup', include_media=True)

# List backups
backups = manager.list_backups()

# Restore backup
manager.restore_backup('my_backup', clear_existing=True)
```

## 📈 Data Statistics

After seeding development data, you'll have approximately:

- **Users**: 12+ (various roles)
- **Device Categories**: 5
- **Locations**: 4
- **Devices**: 25+
- **Reservations**: 10+
- **Feedback**: 8+
- **Notifications**: 15+
- **User Activities**: 20+
- **Audit Logs**: 10+

## 🛠️ Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure Django environment is set up
   export DJANGO_SETTINGS_MODULE=robot_warehouse.settings
   ```

2. **Permission Errors**
   ```bash
   # Run migrations first
   python manage.py migrate
   ```

3. **Database Connection Issues**
   ```bash
   # Check database settings
   python manage.py check --database default
   ```

### Debugging

Enable verbose output:
```bash
python manage.py seed_data --type development --verbosity 2
```

Check data integrity:
```bash
python manage.py check
python manage.py validate_templates
```

## 🔄 Integration with CI/CD

### GitHub Actions Example

```yaml
- name: Setup Test Data
  run: |
    python manage.py migrate
    python manage.py seed_data --type testing --clear
    
- name: Run Tests
  run: |
    python manage.py test
    
- name: Backup Test Results
  run: |
    python manage.py backup_data backup --name ci_test_results
```

### Docker Integration

```dockerfile
# In your Dockerfile
COPY fixtures/ /app/fixtures/
RUN python manage.py seed_data --type production_demo
```

## 📚 API Documentation

After seeding data, access:

- **Swagger UI**: http://localhost:8000/api/docs/
- **API Root**: http://localhost:8000/api/
- **Admin Panel**: http://localhost:8000/admin/
- **Health Check**: http://localhost:8000/api/health/

## 🤝 Contributing

When adding new fixtures:

1. Follow the existing patterns in `base_fixtures.py`
2. Add new scenarios to `test_scenarios.py`
3. Update user roles in `user_roles.py` if needed
4. Add management commands for new functionality
5. Update this README with new features

## 📝 Best Practices

1. **Always backup** before major data changes
2. **Use appropriate data types** for different environments
3. **Test scenarios thoroughly** before committing
4. **Document new fixtures** and their purposes
5. **Keep realistic data** for better testing
6. **Use version control** for fixture changes

## 🔗 Related Files

- `../create_sample_data.py` - Enhanced sample data script
- `../api/management/commands/` - Django management commands
- `../api/models.py` - Data models
- `../../docker-compose.yml` - Docker configuration

---

For more information, see the main project README or contact the development team.