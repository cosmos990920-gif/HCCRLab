"""
Custom Django Admin Configuration
Hide unnecessary Django default sections and optimize management interface
"""

from django.contrib import admin
from django.contrib.auth.models import Group, User as DjangoUser
from django.contrib.sites.models import Site
from django.contrib.sessions.models import Session
from django.contrib.contenttypes.models import ContentType
from django.contrib.admin.models import LogEntry
from django.apps import apps

# Hide unnecessary Django default models
def hide_django_default_models():
    """Hide some unnecessary Django default models"""
    
    # List of models to hide
    models_to_hide = [
        # Django Sites framework
        (Site, 'sites'),
        
        # Django Sessions (usually not needed in admin)
        (Session, 'sessions'),
        
        # Django Content Types (internal system use)
        (ContentType, 'contenttypes'),
        
        # Django Admin logs (optional, if you don't need to view admin operation logs)
        # (LogEntry, 'admin'),
        
        # Authentication and Authorization - hide both Group and User models
        (Group, 'auth'),
        (DjangoUser, 'auth'),  # Hide Django's default User model
    ]
    
    # Also hide Token Blacklist models if they exist
    try:
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
        models_to_hide.extend([
            (BlacklistedToken, 'token_blacklist'),
            (OutstandingToken, 'token_blacklist'),
        ])
    except ImportError:
        pass  # Token blacklist not installed or not available
    
    for model, app_label in models_to_hide:
        try:
            if admin.site.is_registered(model):
                admin.site.unregister(model)
                print(f"✅ Hidden model: {app_label}.{model.__name__}")
        except Exception as e:
            print(f"⚠️  Unable to hide model {model.__name__}: {e}")

# Group management has been hidden as it's not needed for end users

# Custom Admin site configuration
class CustomAdminSite(admin.AdminSite):
    """Custom Admin site"""
    
    # Site title and header
    site_header = "Cardiff University Robot Warehouse Management"
    site_title = "Robot Warehouse Admin"
    index_title = "Welcome to Robot Warehouse Management System"
    
    # Custom homepage template
    index_template = 'admin/custom_index.html'
    
    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }
    
    def get_app_list(self, request):
        """Customize app list, control display order and content"""
        app_list = super().get_app_list(request)
        
        # Define app display order
        app_order = {
            'api': 1,           # Our main application only
        }
        
        # Filter and sort apps
        filtered_apps = []
        for app in app_list:
            app_label = app['app_label']
            
            # Skip unwanted apps - hide Authentication and Authorization, Sites, Token Blacklist
            if app_label in ['sites', 'sessions', 'contenttypes', 'auth', 'token_blacklist']:
                continue
                
            # Set app display names
            if app_label == 'api':
                app['name'] = 'Robot Warehouse Management System'
                app['app_url'] = None  # Remove "View site" link
            elif app_label == 'admin':
                app['name'] = 'System Logs'
            
            # Set English names and icons for each model
            for model in app['models']:
                model_name = model['object_name'].lower()
                
                # Set English names and icons
                if model_name == 'user':
                    model['name'] = 'User Management'
                    model['icon'] = 'fas fa-users'
                elif model_name == 'device':
                    model['name'] = 'Device Management'
                    model['icon'] = 'fas fa-robot'
                elif model_name == 'devicecategory':
                    model['name'] = 'Device Categories'
                    model['icon'] = 'fas fa-tags'
                elif model_name == 'location':
                    model['name'] = 'Location Management'
                    model['icon'] = 'fas fa-map-marker-alt'
                elif model_name == 'reservation':
                    model['name'] = 'Reservation Management'
                    model['icon'] = 'fas fa-calendar-alt'
                elif model_name == 'feedback':
                    model['name'] = 'Feedback Management'
                    model['icon'] = 'fas fa-comments'
                elif model_name == 'notification':
                    model['name'] = 'Notification Management'
                    model['icon'] = 'fas fa-bell'
                elif model_name == 'useractivity':
                    model['name'] = 'User Activities'
                    model['icon'] = 'fas fa-chart-line'
                elif model_name == 'logentry':
                    model['name'] = 'Operation Logs'
                    model['icon'] = 'fas fa-history'
            
            # Set app sorting weight
            app['order'] = app_order.get(app_label, 999)
            filtered_apps.append(app)
        
        # Sort by order
        filtered_apps.sort(key=lambda x: x['order'])
        
        return filtered_apps
    
    def each_context(self, request):
        """Add custom context variables"""
        context = super().each_context(request)
        
        # Add statistics information
        try:
            from .models import Device, Reservation, User, Feedback
            
            context.update({
                'total_devices': Device.objects.count(),
                'available_devices': Device.objects.filter(status='available').count(),
                'total_users': User.objects.filter(is_active=True).count(),
                'pending_reservations': Reservation.objects.filter(status='pending').count(),
                'unread_feedback': Feedback.objects.filter(response__isnull=True).count(),
            })
        except Exception as e:
            print(f"⚠️  Unable to load statistics: {e}")
        
        return context

# Create custom admin site instance
custom_admin_site = CustomAdminSite(name='custom_admin')

def setup_custom_admin():
    """Setup custom admin configuration"""
    
    # Delay hiding models to ensure all apps are loaded
    import django
    from django.apps import apps
    
    if apps.ready:
        # Hide unnecessary models
        hide_django_default_models()
    
    # Apply custom site configuration
    admin.site.site_header = "Cardiff University Robot Warehouse Management"
    admin.site.site_title = "Robot Warehouse Admin"
    admin.site.index_title = "Welcome to Robot Warehouse Management System"
    
    # Avoid non-ASCII emoji to prevent Windows GBK console encoding errors
    print("Custom Admin configuration applied")

# Auto-execute setup
setup_custom_admin()