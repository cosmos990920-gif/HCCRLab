from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    verbose_name = 'Device Management System'
    
    def ready(self):
        """Configuration executed when application starts"""
        # Import admin custom configuration
        try:
            from . import admin_customization
        except ImportError:
            pass
        
        # Start email queue for async email sending
        try:
            from .email_queue import start_email_queue
            start_email_queue()
        except ImportError:
            pass