# Minimal URL configuration for debugging
from django.contrib import admin
from django.urls import path
from django.http import JsonResponse

def health_check(request):
    """Simple health check"""
    return JsonResponse({'status': 'ok', 'message': 'Minimal backend is running'})

def api_test(request):
    """Simple API test"""
    return JsonResponse({'message': 'API is working', 'method': request.method})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health'),
    path('api/test/', api_test, name='api_test'),
    path('', health_check, name='home'),
]