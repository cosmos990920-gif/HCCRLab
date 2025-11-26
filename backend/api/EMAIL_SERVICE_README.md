# Email Service Documentation

## Overview

The email service provides authentication-related email functionality for the Cardiff University Robot Warehouse Management System. It handles email verification and password reset emails with secure token generation and validation.

## Features

- **Email Verification**: Send verification emails to new users
- **Password Reset**: Send secure password reset emails
- **Token Management**: Secure token generation, storage, and validation
- **Template Support**: HTML and plain text email templates
- **Fallback Storage**: Works with or without Redis cache
- **Security**: Secure token hashing and expiration

## Configuration

### Email Settings

Configure the following settings in your Django settings file:

```python
# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'Cardiff Robot Warehouse <noreply@cardiff.ac.uk>'

# Email verification settings
EMAIL_VERIFICATION_EXPIRE_HOURS = 48
PASSWORD_RESET_EXPIRE_HOURS = 24
EMAIL_TIMEOUT = 30
```

### Environment Variables

Set these in your `.env` file:

```bash
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Cardiff Robot Warehouse <noreply@cardiff.ac.uk>
```

## Usage

### Email Verification

```python
from api.email_service import send_verification_email, verify_user_email

# Send verification email
user = User.objects.get(email='user@example.com')
success = send_verification_email(user)

# Verify email with token
success, message = verify_user_email(token, user_id)
```

### Password Reset

```python
from api.email_service import send_password_reset_email, reset_user_password

# Send password reset email
user = User.objects.get(email='user@example.com')
success = send_password_reset_email(user)

# Reset password with token
success, message = reset_user_password(token, user_id, new_password)
```

### Testing Email Configuration

Use the management command to test email functionality:

```bash
# Test basic email configuration
python manage.py test_email --test-config

# Create a test user
python manage.py test_email --create-test-user

# Test email verification
python manage.py test_email --test-verification user@example.com

# Test password reset
python manage.py test_email --test-reset user@example.com
```

## API Integration

The email service is integrated with the existing authentication API:

### Password Reset Request
```
POST /api/auth/password-reset/
{
    "email": "user@example.com"
}
```

### Password Reset Confirm
```
POST /api/auth/password-reset/confirm/
{
    "token": "secure-token",
    "user_id": 123,
    "new_password": "newpassword123"
}
```

### Email Verification (Future Implementation)
```
POST /api/auth/verify-email/
{
    "token": "secure-token",
    "user_id": 123
}
```

## Email Templates

Templates are located in `backend/api/templates/emails/`:

- `email_verification.html` - HTML email verification template
- `email_verification.txt` - Plain text email verification template
- `password_reset.html` - HTML password reset template
- `password_reset.txt` - Plain text password reset template

### Template Context Variables

Both email verification and password reset templates have access to:

- `user` - User object with name, email, etc.
- `verification_url` or `reset_url` - The action URL
- `expiry_hours` - Token expiration time
- `site_name` - Site name for branding

## Security Features

### Token Security
- Cryptographically secure token generation using `secrets.token_urlsafe()`
- SHA-256 hashing for token storage
- Configurable expiration times
- One-time use tokens

### Rate Limiting
The email service works with Django's existing rate limiting:
- Password reset: 3 requests per hour per email
- Email verification: 5 requests per hour per user

### Storage Security
- Tokens are hashed before storage
- Automatic cleanup of expired tokens
- Fallback to memory storage when cache is unavailable

## Error Handling

The service provides comprehensive error handling:

```python
success, message = send_verification_email(user)
if not success:
    logger.error(f"Failed to send verification email: {message}")

success, message = verify_user_email(token, user_id)
if not success:
    return Response({'error': message}, status=400)
```

## Logging

All email operations are logged:

- Successful email sends
- Failed email attempts
- Token verification attempts
- Security events

## Development Mode

In development mode (`DEBUG=True`):
- Emails are printed to console instead of being sent
- More detailed error messages are provided
- Cache failures fall back to memory storage

## Production Considerations

For production deployment:

1. **Use a reliable SMTP service** (Gmail, SendGrid, AWS SES)
2. **Configure proper DNS records** (SPF, DKIM, DMARC)
3. **Set up Redis cache** for better token storage
4. **Monitor email delivery rates**
5. **Set up proper logging and alerting**

## Troubleshooting

### Common Issues

1. **Emails not sending**
   - Check SMTP credentials
   - Verify firewall settings
   - Test with management command

2. **Tokens not working**
   - Check cache configuration
   - Verify token expiration settings
   - Check for clock synchronization

3. **Template errors**
   - Verify template file paths
   - Check template syntax
   - Ensure context variables are available

### Debug Commands

```bash
# Test email configuration
python manage.py test_email --test-config

# Check Django settings
python manage.py diffsettings | grep EMAIL

# Test SMTP connection
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
```

## Future Enhancements

Planned improvements:

1. **Email Templates Management** - Admin interface for template editing
2. **Email Analytics** - Delivery and open rate tracking
3. **Multi-language Support** - Localized email templates
4. **Email Preferences** - User-configurable email settings
5. **Bulk Email Operations** - Mass email functionality for admins