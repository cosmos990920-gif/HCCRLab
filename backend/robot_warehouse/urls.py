"""
URL configuration for robot_warehouse project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from api.admin_site import admin_site
from api.views_admin import device_return_view, confirm_device_return, process_auto_returns_now, batch_return_all

def health_check(request):
    """Health check endpoint for Render"""
    return JsonResponse({'status': 'healthy', 'service': 'robot-warehouse-backend'})

from django.views.generic import RedirectView

urlpatterns = [
    # Redirect old device-returns URL to Django Admin DueReservation page
    path('admin/device-returns/', RedirectView.as_view(pattern_name='admin:api_duereservation_changelist', permanent=True)),
    # Keep these endpoints for backward compatibility (if needed)
    path('admin/device-returns/confirm/<str:item_type>/<str:item_id>/', confirm_device_return, name='confirm_device_return'),
    path('admin/device-returns/process-auto-returns/', process_auto_returns_now, name='process_auto_returns_now'),
    path('admin/device-returns/batch-return-all/', batch_return_all, name='batch_return_all'),
    path('admin/', admin_site.urls),  # Use custom admin with dashboard
    path('api/', include('api.urls')),
    path('health', health_check, name='health_check'),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Static/Media serving helpers
if settings.DEBUG:
    # In development, serve static and media files via Django
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
