# Governance Tables Documentation

## Overview

The system includes three governance tables that manage laboratory equipment access rules, exceptions, and global policies. While they don't directly participate in the reservation workflow, they play a crucial role in compliance management and policy enforcement.

## 1. BusinessTimeRule

**Purpose:** Define laboratory equipment opening hours, working time rules, holidays, and special time restrictions.

**Table Name:** `api_business_time_rule`

### Key Features

- **Rule Types:**
  - `working_hours`: Regular working hours
  - `holiday`: Holiday periods
  - `special_hours`: Special operating hours
  - `maintenance_window`: Maintenance periods
  - `blackout_period`: Periods when reservations are not allowed

- **Recurring Rules:** Support for weekly recurring rules (e.g., Monday-Friday 9:00-17:00)

- **Scope Control:**
  - Can apply to all devices or specific device categories/devices
  - Can apply to all venues or specific venues

- **Behavior Control:**
  - `allows_reservations`: Whether reservations are allowed during this time
  - `max_reservation_hours`: Maximum reservation duration during this period
  - `requires_approval`: Whether special approval is required

### Example Use Cases

1. **Regular Working Hours:**
   ```
   Name: Lab Working Hours
   Type: working_hours
   Recurring: Yes
   Weekdays: [0,1,2,3,4] (Monday-Friday)
   Time: 09:00 - 17:00
   Allows Reservations: Yes
   ```

2. **Holiday Closure:**
   ```
   Name: Christmas Holiday
   Type: holiday
   Start Date: 2024-12-24
   End Date: 2024-12-26
   Allows Reservations: No
   ```

3. **Maintenance Window:**
   ```
   Name: Weekly Maintenance
   Type: maintenance_window
   Recurring: Yes
   Weekdays: [6] (Sunday)
   Time: 00:00 - 06:00
   Allows Reservations: No
   ```

### Database Schema

```sql
CREATE TABLE api_business_time_rule (
    id UUID PRIMARY KEY,
    name VARCHAR(200),
    description TEXT,
    rule_type VARCHAR(20),
    priority INTEGER,
    start_date DATE,
    end_date DATE,
    start_time TIME,
    end_time TIME,
    is_recurring BOOLEAN,
    weekdays JSONB,
    applies_to_all_devices BOOLEAN,
    applies_to_all_venues BOOLEAN,
    allows_reservations BOOLEAN,
    max_reservation_hours INTEGER,
    requires_approval BOOLEAN,
    is_active BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    created_by_id UUID
);
```

### Key Methods

- `is_applicable_on_date(date)`: Check if rule applies on a specific date
- `is_applicable_at_time(time)`: Check if rule applies at a specific time
- `is_applicable_for_device(device)`: Check if rule applies to a device
- `is_applicable_for_venue(venue)`: Check if rule applies to a venue
- `get_effective_max_hours()`: Get maximum reservation hours

---

## 2. TimeRuleException

**Purpose:** Define temporary exceptions to business time rules for specific dates or situations.

**Table Name:** `api_time_rule_exception`

### Key Features

- **Exception Types:**
  - `override`: Override existing rule
  - `extend_hours`: Extend operating hours
  - `special_access`: Grant special access
  - `emergency`: Emergency access

- **Time-bound:** Each exception has specific start and end datetime

- **Rule Override:** Can override specific BusinessTimeRule

- **Approval Required:** Exceptions require approval from authorized users

### Example Use Cases

1. **Extended Hours for Event:**
   ```
   Name: Research Conference Extended Hours
   Type: extend_hours
   Start: 2024-11-20 08:00
   End: 2024-11-20 22:00
   Allows Reservations: Yes
   Max Hours: 4
   ```

2. **Emergency Access:**
   ```
   Name: Emergency Equipment Access
   Type: emergency
   Start: 2024-11-15 20:00
   End: 2024-11-16 02:00
   Allows Reservations: Yes
   Requires Approval: Yes
   ```

3. **Special Access for Research:**
   ```
   Name: PhD Research Special Access
   Type: special_access
   Start: 2024-12-01 00:00
   End: 2024-12-31 23:59
   Overrides Rule: Holiday Closure
   Allows Reservations: Yes
   ```

### Database Schema

```sql
CREATE TABLE api_time_rule_exception (
    id UUID PRIMARY KEY,
    name VARCHAR(200),
    description TEXT,
    exception_type VARCHAR(20),
    start_datetime TIMESTAMP,
    end_datetime TIMESTAMP,
    overrides_rule_id UUID REFERENCES api_business_time_rule(id),
    allows_reservations BOOLEAN,
    max_reservation_hours INTEGER,
    requires_approval BOOLEAN,
    approved_by_id UUID REFERENCES api_user(id),
    approved_at TIMESTAMP,
    is_active BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    created_by_id UUID REFERENCES api_user(id),
    CONSTRAINT exception_end_after_start CHECK (end_datetime > start_datetime)
);
```

### Key Methods

- `is_active_at_datetime(datetime)`: Check if exception is active at specific datetime
- `get_effective_max_hours()`: Get maximum reservation hours

---

## 3. SystemConfig

**Purpose:** Store system-wide configuration flags and global policies (singleton pattern).

**Table Name:** `api_system_config`

### Key Features

- **Singleton Pattern:** Only one configuration record exists in the system

- **Auto-Approval Policy:**
  - `auto_approve_enabled`: When enabled, new reservations are automatically approved
  - Bypasses manual approval workflow
  - Useful for trusted users or low-risk equipment

- **Auto-Return Policy:**
  - `auto_return_enabled`: When enabled, devices are automatically returned when reservations expire
  - `auto_return_grace_period`: Grace period in minutes (0-1440) before auto-return
  - Helps maintain accurate device availability status

### Configuration Options

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `auto_approve_enabled` | Boolean | False | Auto-approve new reservations |
| `auto_return_enabled` | Boolean | False | Auto-return expired reservations |
| `auto_return_grace_period` | Integer | 30 | Grace period in minutes (0-1440) |

### Database Schema

```sql
CREATE TABLE api_system_config (
    id SERIAL PRIMARY KEY,
    auto_approve_enabled BOOLEAN DEFAULT FALSE,
    auto_return_enabled BOOLEAN DEFAULT FALSE,
    auto_return_grace_period INTEGER DEFAULT 30,
    updated_at TIMESTAMP,
    CONSTRAINT grace_period_range CHECK (auto_return_grace_period >= 0 AND auto_return_grace_period <= 1440)
);
```

### Usage Example

```python
# Get system configuration (singleton)
config = SystemConfig.get_config()

# Check if auto-approval is enabled
if config.auto_approve_enabled:
    reservation.status = 'approved'
else:
    reservation.status = 'pending'

# Check if auto-return is enabled
if config.auto_return_enabled:
    grace_minutes = config.auto_return_grace_period
    # Process auto-return after grace period
```

---

## Integration with Reservation Workflow

### 1. Reservation Creation

When a user creates a reservation:

1. **Check BusinessTimeRule:**
   - Verify if reservation time falls within allowed hours
   - Check if device/venue is available during requested time
   - Apply maximum reservation hour limits

2. **Check TimeRuleException:**
   - Look for active exceptions that might override normal rules
   - Apply exception-specific policies

3. **Apply SystemConfig:**
   - If `auto_approve_enabled=True`, automatically approve
   - Otherwise, set status to 'pending' for manual approval

### 2. Reservation Expiration

When a reservation expires:

1. **Check SystemConfig:**
   - If `auto_return_enabled=True`, wait for grace period
   - After grace period, automatically mark as completed
   - Update device status to 'available'

### 3. Time Validation

Before allowing reservation:

```python
# Check if time is allowed
business_rules = BusinessTimeRule.objects.filter(
    is_active=True,
    applies_to_all_devices=True
)

for rule in business_rules:
    if rule.is_applicable_on_date(reservation_date):
        if rule.is_applicable_at_time(reservation_time):
            if not rule.allows_reservations:
                # Check for exceptions
                exceptions = TimeRuleException.objects.filter(
                    is_active=True,
                    start_datetime__lte=reservation_datetime,
                    end_datetime__gte=reservation_datetime
                )
                if not exceptions.exists():
                    raise ValidationError("Reservations not allowed at this time")
```

---

## Admin Management

All three governance tables can be managed through Django Admin:

- **Business Time Rules:** `/admin/api/businesstimerule/`
- **Time Rule Exceptions:** `/admin/api/timeruleexception/`
- **System Configuration:** `/admin/api/systemconfig/`

### Permissions

- **View:** All staff members
- **Add/Edit:** Administrators only
- **Delete:** Super administrators only

---

## Best Practices

### 1. Rule Priority

- Use priority levels (1-5) to handle conflicting rules
- Higher priority (1) rules override lower priority (5) rules

### 2. Exception Approval

- Always require approval for emergency and special access exceptions
- Document the reason for each exception

### 3. Grace Period

- Set appropriate grace period based on equipment type
- Longer grace period for critical equipment
- Shorter grace period for high-demand equipment

### 4. Regular Review

- Review and update business time rules quarterly
- Remove expired exceptions regularly
- Audit system configuration changes

### 5. Testing

- Test rule changes in development environment first
- Verify exception behavior before activation
- Monitor system logs after configuration changes

---

## Related Services

- **BusinessTimeRuleService:** `/backend/api/business_time_service.py`
- **AutoReturnService:** `/backend/api/auto_return_service.py`
- **TimeConflictDetector:** `/backend/api/time_conflict_service.py`

---

## Summary

These governance tables provide a flexible and powerful framework for managing laboratory equipment access policies:

- **BusinessTimeRule:** Defines when and how equipment can be reserved
- **TimeRuleException:** Handles special cases and temporary policy changes
- **SystemConfig:** Controls global system behavior and automation

Together, they ensure compliance with institutional policies while maintaining flexibility for special circumstances.
