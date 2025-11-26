"""
Health check endpoints for monitoring system status
"""

from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
from django.conf import settings
import redis
import psutil
import time
from datetime import datetime


def health_check(request):
    """
    Comprehensive health check endpoint
    Returns system status including database, cache, and system metrics
    """
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'checks': {}
    }
    
    overall_healthy = True
    
    # Database check
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        health_status['checks']['database'] = {
            'status': 'healthy',
            'message': 'Database connection successful'
        }
    except Exception as e:
        health_status['checks']['database'] = {
            'status': 'unhealthy',
            'message': f'Database connection failed: {str(e)}'
        }
        overall_healthy = False
    
    # Cache check
    try:
        cache_key = 'health_check_test'
        cache_value = f'test_{int(time.time())}'
        cache.set(cache_key, cache_value, 30)
        retrieved_value = cache.get(cache_key)
        
        if retrieved_value == cache_value:
            health_status['checks']['cache'] = {
                'status': 'healthy',
                'message': 'Cache is working properly'
            }
        else:
            health_status['checks']['cache'] = {
                'status': 'unhealthy',
                'message': 'Cache read/write test failed'
            }
            overall_healthy = False
    except Exception as e:
        health_status['checks']['cache'] = {
            'status': 'unhealthy',
            'message': f'Cache connection failed: {str(e)}'
        }
        overall_healthy = False
    
    # Redis check (if configured)
    if hasattr(settings, 'REDIS_URL'):
        try:
            redis_client = redis.from_url(settings.REDIS_URL)
            redis_client.ping()
            health_status['checks']['redis'] = {
                'status': 'healthy',
                'message': 'Redis connection successful'
            }
        except Exception as e:
            health_status['checks']['redis'] = {
                'status': 'unhealthy',
                'message': f'Redis connection failed: {str(e)}'
            }
            overall_healthy = False
    
    # System metrics
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        health_status['checks']['system'] = {
            'status': 'healthy',
            'metrics': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available_gb': round(memory.available / (1024**3), 2),
                'disk_percent': disk.percent,
                'disk_free_gb': round(disk.free / (1024**3), 2)
            }
        }
        
        # Mark as unhealthy if resources are critically low
        if cpu_percent > 90 or memory.percent > 90 or disk.percent > 90:
            health_status['checks']['system']['status'] = 'warning'
            health_status['checks']['system']['message'] = 'High resource usage detected'
            
    except Exception as e:
        health_status['checks']['system'] = {
            'status': 'unhealthy',
            'message': f'System metrics collection failed: {str(e)}'
        }
        overall_healthy = False
    
    # Set overall status
    if not overall_healthy:
        health_status['status'] = 'unhealthy'
    
    # Return appropriate HTTP status code
    status_code = 200 if overall_healthy else 503
    
    return JsonResponse(health_status, status=status_code)


def simple_health_check(request):
    """
    Simple health check endpoint for basic monitoring
    """
    try:
        # Quick database check
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        
        return JsonResponse({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }, status=503)


def readiness_check(request):
    """
    Readiness check for Kubernetes/Docker deployments
    """
    checks = []
    
    # Database readiness
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM django_migrations")
            cursor.fetchone()
        checks.append('database')
    except Exception:
        pass
    
    # Cache readiness
    try:
        cache.get('test_key')
        checks.append('cache')
    except Exception:
        pass
    
    if len(checks) >= 2:  # At least database and cache should be ready
        return JsonResponse({
            'status': 'ready',
            'checks': checks,
            'timestamp': datetime.now().isoformat()
        })
    else:
        return JsonResponse({
            'status': 'not_ready',
            'checks': checks,
            'timestamp': datetime.now().isoformat()
        }, status=503)


def liveness_check(request):
    """
    Liveness check for Kubernetes/Docker deployments
    """
    return JsonResponse({
        'status': 'alive',
        'timestamp': datetime.now().isoformat()
    })