# Background Task Processing for Heavy Operations
# Implements asynchronous task processing using threading and queue management

import threading
import queue
import time
import logging
from datetime import datetime, timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from functools import wraps
import json

logger = logging.getLogger(__name__)


class TaskQueue:
    """
    Simple task queue implementation using threading
    """
    
    def __init__(self, max_workers=4):
        self.task_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.workers = []
        self.max_workers = max_workers
        self.running = False
        self._lock = threading.Lock()
        self.task_stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'pending_tasks': 0,
        }
    
    def start(self):
        """Start the task queue workers"""
        with self._lock:
            if self.running:
                return
            
            self.running = True
            for i in range(self.max_workers):
                worker = threading.Thread(
                    target=self._worker,
                    name=f'TaskWorker-{i}',
                    daemon=True
                )
                worker.start()
                self.workers.append(worker)
            
            logger.info(f"Started {self.max_workers} task queue workers")
    
    def stop(self):
        """Stop the task queue workers"""
        with self._lock:
            if not self.running:
                return
            
            self.running = False
            
            # Add stop signals for all workers
            for _ in range(self.max_workers):
                self.task_queue.put(None)
            
            # Wait for workers to finish
            for worker in self.workers:
                worker.join(timeout=5)
            
            self.workers.clear()
            logger.info("Stopped all task queue workers")
    
    def _worker(self):
        """Worker thread function"""
        while self.running:
            try:
                task = self.task_queue.get(timeout=1)
                
                if task is None:  # Stop signal
                    break
                
                self._execute_task(task)
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Worker error: {e}")
    
    def _execute_task(self, task):
        """Execute a single task"""
        task_id = task.get('id')
        task_type = task.get('type')
        task_func = task.get('function')
        task_args = task.get('args', [])
        task_kwargs = task.get('kwargs', {})
        
        start_time = time.time()
        
        try:
            logger.debug(f"Executing task {task_id}: {task_type}")
            
            # Execute the task function
            result = task_func(*task_args, **task_kwargs)
            
            execution_time = time.time() - start_time
            
            # Store result
            self.result_queue.put({
                'id': task_id,
                'status': 'completed',
                'result': result,
                'execution_time': execution_time,
                'completed_at': timezone.now().isoformat()
            })
            
            self.task_stats['completed_tasks'] += 1
            logger.info(f"Task {task_id} completed in {execution_time:.2f}s")
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            # Store error result
            self.result_queue.put({
                'id': task_id,
                'status': 'failed',
                'error': str(e),
                'execution_time': execution_time,
                'failed_at': timezone.now().isoformat()
            })
            
            self.task_stats['failed_tasks'] += 1
            logger.error(f"Task {task_id} failed after {execution_time:.2f}s: {e}")
        
        finally:
            self.task_queue.task_done()
    
    def add_task(self, task_type, task_function, *args, **kwargs):
        """Add a task to the queue"""
        task_id = f"{task_type}_{int(time.time() * 1000)}"
        
        task = {
            'id': task_id,
            'type': task_type,
            'function': task_function,
            'args': args,
            'kwargs': kwargs,
            'created_at': timezone.now().isoformat()
        }
        
        self.task_queue.put(task)
        self.task_stats['total_tasks'] += 1
        self.task_stats['pending_tasks'] = self.task_queue.qsize()
        
        logger.debug(f"Added task {task_id} to queue")
        return task_id
    
    def get_stats(self):
        """Get task queue statistics"""
        stats = self.task_stats.copy()
        stats['pending_tasks'] = self.task_queue.qsize()
        stats['workers_count'] = len(self.workers)
        stats['is_running'] = self.running
        return stats


# Global task queue instance
task_queue = TaskQueue(max_workers=4)


def background_task(task_type=None):
    """
    Decorator to mark functions as background tasks
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # If task queue is not running, execute synchronously
            if not task_queue.running:
                logger.warning(f"Task queue not running, executing {func.__name__} synchronously")
                return func(*args, **kwargs)
            
            # Add to background queue
            task_id = task_queue.add_task(
                task_type or func.__name__,
                func,
                *args,
                **kwargs
            )
            
            return {'task_id': task_id, 'status': 'queued'}
        
        # Add synchronous execution method
        wrapper.sync = func
        return wrapper
    
    return decorator


class NotificationTasks:
    """
    Background tasks for notification processing
    """
    
    @staticmethod
    @background_task('send_email_notification')
    def send_email_notification(user_email, subject, message, html_message=None):
        """
        Send email notification in background
        """
        try:
            # 优先使用邮件队列
            try:
                from api.email_queue import send_email_async
                send_email_async(
                    subject=subject,
                    message=message,
                    recipient_email=user_email,
                    html_message=html_message,
                    priority=5
                )
                logger.info(f"Email queued for {user_email}: {subject}")
                return {'status': 'queued', 'recipient': user_email}
            except ImportError:
                # 降级到同步发送
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user_email],
                    html_message=html_message,
                    fail_silently=False
                )
                logger.info(f"Email sent to {user_email}: {subject}")
                return {'status': 'sent', 'recipient': user_email}
            
        except Exception as e:
            logger.error(f"Failed to send email to {user_email}: {e}")
            raise
    
    @staticmethod
    @background_task('send_bulk_notifications')
    def send_bulk_notifications(notification_data_list):
        """
        Send multiple notifications in background
        """
        from .models import Notification
        
        sent_count = 0
        failed_count = 0
        
        for notification_data in notification_data_list:
            try:
                # Create notification in database
                notification = Notification.objects.create(**notification_data)
                
                # Send email if user has email notifications enabled
                if notification.user.email_notifications and notification.user.email:
                    NotificationTasks.send_email_notification.sync(
                        user_email=notification.user.email,
                        subject=notification.title,
                        message=notification.message
                    )
                
                sent_count += 1
                
            except Exception as e:
                logger.error(f"Failed to send notification: {e}")
                failed_count += 1
        
        logger.info(f"Bulk notifications: {sent_count} sent, {failed_count} failed")
        return {'sent': sent_count, 'failed': failed_count}
    
    @staticmethod
    @background_task('cleanup_old_notifications')
    def cleanup_old_notifications(days_old=30):
        """
        Clean up old notifications in background
        """
        from .models import Notification
        
        cutoff_date = timezone.now() - timedelta(days=days_old)
        
        with transaction.atomic():
            deleted_count, _ = Notification.objects.filter(
                created_at__lt=cutoff_date,
                is_read=True
            ).delete()
        
        logger.info(f"Cleaned up {deleted_count} old notifications")
        return {'deleted_count': deleted_count}


class ReservationTasks:
    """
    Background tasks for reservation processing
    """
    
    @staticmethod
    @background_task('process_reservation_reminders')
    def process_reservation_reminders():
        """
        Process reservation reminders in background
        """
        from .models import Reservation, Notification
        
        # Get reservations starting in the next 24 hours
        tomorrow = timezone.now() + timedelta(hours=24)
        upcoming_reservations = Reservation.objects.filter(
            status='approved',
            start_time__lte=tomorrow,
            start_time__gt=timezone.now()
        ).select_related('user', 'device')
        
        reminder_count = 0
        
        for reservation in upcoming_reservations:
            # Check if reminder already sent
            existing_reminder = Notification.objects.filter(
                user=reservation.user,
                related_reservation=reservation,
                notification_type='reservation_reminder'
            ).exists()
            
            if not existing_reminder:
                # Create reminder notification
                Notification.objects.create(
                    user=reservation.user,
                    notification_type='reservation_reminder',
                    title='Reservation Reminder',
                    message=f'Your reservation for {reservation.device.name} starts at {reservation.start_time.strftime("%Y-%m-%d %H:%M")}',
                    related_reservation=reservation,
                    related_device=reservation.device
                )
                
                # Send email reminder
                if reservation.user.email_notifications and reservation.user.email:
                    NotificationTasks.send_email_notification.sync(
                        user_email=reservation.user.email,
                        subject='Reservation Reminder',
                        message=f'Your reservation for {reservation.device.name} starts at {reservation.start_time.strftime("%Y-%m-%d %H:%M")}'
                    )
                
                reminder_count += 1
        
        logger.info(f"Processed {reminder_count} reservation reminders")
        return {'reminders_sent': reminder_count}
    
    @staticmethod
    @background_task('check_overdue_reservations')
    def check_overdue_reservations():
        """
        Check for overdue reservations and update status
        """
        from .models import Reservation, Notification
        
        # Get reservations that should have ended
        overdue_reservations = Reservation.objects.filter(
            status='approved',
            end_time__lt=timezone.now()
        ).select_related('user', 'device')
        
        overdue_count = 0
        
        for reservation in overdue_reservations:
            # Update reservation status
            reservation.status = 'completed'
            reservation.save()
            
            # Create notification
            Notification.objects.create(
                user=reservation.user,
                notification_type='system_announcement',
                title='Reservation Completed',
                message=f'Your reservation for {reservation.device.name} has been automatically completed.',
                related_reservation=reservation,
                related_device=reservation.device
            )
            
            overdue_count += 1
        
        logger.info(f"Processed {overdue_count} overdue reservations")
        return {'overdue_processed': overdue_count}


class AnalyticsTasks:
    """
    Background tasks for analytics and reporting
    """
    
    @staticmethod
    @background_task('generate_usage_analytics')
    def generate_usage_analytics(start_date=None, end_date=None):
        """
        Generate usage analytics in background
        """
        from .models import Device, Reservation, User, Feedback
        from django.db.models import Count, Avg, Q
        
        if not start_date:
            start_date = timezone.now() - timedelta(days=30)
        if not end_date:
            end_date = timezone.now()
        
        # Device usage statistics
        device_stats = Device.objects.annotate(
            reservation_count=Count(
                'reservations',
                filter=Q(
                    reservations__created_at__gte=start_date,
                    reservations__created_at__lte=end_date
                )
            ),
            avg_reservation_duration=Avg(
                'reservations__duration_hours',
                filter=Q(
                    reservations__created_at__gte=start_date,
                    reservations__created_at__lte=end_date
                )
            )
        ).values('id', 'name', 'reservation_count', 'avg_reservation_duration')
        
        # User activity statistics
        user_stats = User.objects.annotate(
            reservation_count=Count(
                'reservations',
                filter=Q(
                    reservations__created_at__gte=start_date,
                    reservations__created_at__lte=end_date
                )
            ),
            feedback_count=Count(
                'feedback',
                filter=Q(
                    feedback__created_at__gte=start_date,
                    feedback__created_at__lte=end_date
                )
            )
        ).values('id', 'username', 'reservation_count', 'feedback_count')
        
        analytics_data = {
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'device_stats': list(device_stats),
            'user_stats': list(user_stats),
            'generated_at': timezone.now().isoformat()
        }
        
        # Cache the analytics data
        from django.core.cache import cache
        cache_key = f"analytics:{start_date.date()}:{end_date.date()}"
        cache.set(cache_key, analytics_data, timeout=3600)  # Cache for 1 hour
        
        logger.info(f"Generated usage analytics for period {start_date.date()} to {end_date.date()}")
        return analytics_data
    
    @staticmethod
    @background_task('export_data')
    def export_data(model_name, filters=None, format='json'):
        """
        Export data in background
        """
        from .models import Device, Reservation, Feedback, User
        
        model_map = {
            'device': Device,
            'reservation': Reservation,
            'feedback': Feedback,
            'user': User
        }
        
        if model_name not in model_map:
            raise ValueError(f"Unknown model: {model_name}")
        
        model_class = model_map[model_name]
        queryset = model_class.objects.all()
        
        if filters:
            queryset = queryset.filter(**filters)
        
        # Convert to list of dictionaries
        data = []
        for obj in queryset:
            obj_data = {}
            for field in obj._meta.fields:
                value = getattr(obj, field.name)
                if hasattr(value, 'isoformat'):  # DateTime fields
                    value = value.isoformat()
                elif hasattr(value, '__str__'):
                    value = str(value)
                obj_data[field.name] = value
            data.append(obj_data)
        
        export_result = {
            'model': model_name,
            'count': len(data),
            'data': data,
            'exported_at': timezone.now().isoformat()
        }
        
        logger.info(f"Exported {len(data)} {model_name} records")
        return export_result


class MaintenanceTasks:
    """
    Background tasks for system maintenance
    """
    
    @staticmethod
    @background_task('cleanup_expired_sessions')
    def cleanup_expired_sessions():
        """
        Clean up expired sessions
        """
        from django.contrib.sessions.models import Session
        
        expired_count = Session.objects.filter(
            expire_date__lt=timezone.now()
        ).count()
        
        Session.objects.filter(expire_date__lt=timezone.now()).delete()
        
        logger.info(f"Cleaned up {expired_count} expired sessions")
        return {'cleaned_sessions': expired_count}
    
    @staticmethod
    @background_task('optimize_database')
    def optimize_database():
        """
        Perform database optimization tasks
        """
        from django.db import connection
        
        optimizations = []
        
        if connection.vendor == 'postgresql':
            with connection.cursor() as cursor:
                # Analyze tables for better query planning
                cursor.execute("ANALYZE;")
                optimizations.append("Analyzed all tables")
                
                # Vacuum to reclaim space
                cursor.execute("VACUUM;")
                optimizations.append("Vacuumed database")
        
        logger.info(f"Database optimizations completed: {optimizations}")
        return {'optimizations': optimizations}


# Task scheduler
class TaskScheduler:
    """
    Simple task scheduler for recurring background tasks
    """
    
    def __init__(self):
        self.scheduled_tasks = []
        self.scheduler_thread = None
        self.running = False
    
    def add_recurring_task(self, task_func, interval_seconds, *args, **kwargs):
        """
        Add a recurring task
        """
        task = {
            'function': task_func,
            'interval': interval_seconds,
            'args': args,
            'kwargs': kwargs,
            'last_run': 0,
            'name': task_func.__name__
        }
        
        self.scheduled_tasks.append(task)
        logger.info(f"Added recurring task: {task['name']} (every {interval_seconds}s)")
    
    def start(self):
        """
        Start the task scheduler
        """
        if self.running:
            return
        
        self.running = True
        self.scheduler_thread = threading.Thread(
            target=self._scheduler_loop,
            name='TaskScheduler',
            daemon=True
        )
        self.scheduler_thread.start()
        logger.info("Task scheduler started")
    
    def stop(self):
        """
        Stop the task scheduler
        """
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Task scheduler stopped")
    
    def _scheduler_loop(self):
        """
        Main scheduler loop
        """
        while self.running:
            current_time = time.time()
            
            for task in self.scheduled_tasks:
                if current_time - task['last_run'] >= task['interval']:
                    try:
                        # Execute task in background
                        task_queue.add_task(
                            f"scheduled_{task['name']}",
                            task['function'],
                            *task['args'],
                            **task['kwargs']
                        )
                        
                        task['last_run'] = current_time
                        logger.debug(f"Scheduled task executed: {task['name']}")
                        
                    except Exception as e:
                        logger.error(f"Failed to schedule task {task['name']}: {e}")
            
            time.sleep(10)  # Check every 10 seconds


# Global task scheduler
task_scheduler = TaskScheduler()


def setup_background_tasks():
    """
    Set up background task processing and scheduling
    """
    # Start task queue
    task_queue.start()
    
    # Add recurring tasks
    task_scheduler.add_recurring_task(
        ReservationTasks.process_reservation_reminders,
        3600  # Every hour
    )
    
    task_scheduler.add_recurring_task(
        ReservationTasks.check_overdue_reservations,
        1800  # Every 30 minutes
    )
    
    task_scheduler.add_recurring_task(
        NotificationTasks.cleanup_old_notifications,
        86400,  # Every day
        days_old=30
    )
    
    task_scheduler.add_recurring_task(
        MaintenanceTasks.cleanup_expired_sessions,
        3600  # Every hour
    )
    
    # Start scheduler
    task_scheduler.start()
    
    logger.info("Background task processing setup completed")


def shutdown_background_tasks():
    """
    Shutdown background task processing
    """
    task_scheduler.stop()
    task_queue.stop()
    logger.info("Background task processing shutdown completed")