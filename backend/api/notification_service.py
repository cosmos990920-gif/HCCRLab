"""
Notification Service for real-time delivery and management
"""
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.contrib.auth import get_user_model
from .models import Notification, UserActivity, Reservation
from .email_service import EmailService
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class NotificationService:
    """Service class for managing notifications and real-time delivery"""
    
    @staticmethod
    def create_notification(user, notification_type, title, message, send_email=True, **kwargs):
        """Create a notification with optional related objects"""
        notification = Notification.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            priority=kwargs.get('priority', 'normal'),
            related_device=kwargs.get('related_device'),
            related_reservation=kwargs.get('related_reservation'),
            related_feedback=kwargs.get('related_feedback'),
            expires_at=kwargs.get('expires_at')
        )
        
        # Attempt to deliver notification via email/SMS if enabled
        if send_email:
            NotificationService.deliver_notification(notification)
        
        return notification
    
    @staticmethod
    def create_bulk_notifications(users, notification_type, title, message, **kwargs):
        """Create notifications for multiple users"""
        notifications = []
        
        for user in users:
            notification = Notification(
                user=user,
                notification_type=notification_type,
                title=title,
                message=message,
                priority=kwargs.get('priority', 'normal'),
                related_device=kwargs.get('related_device'),
                related_reservation=kwargs.get('related_reservation'),
                related_feedback=kwargs.get('related_feedback'),
                expires_at=kwargs.get('expires_at')
            )
            notifications.append(notification)
        
        # Bulk create notifications
        created_notifications = Notification.objects.bulk_create(notifications)
        
        # Deliver notifications
        for notification in created_notifications:
            NotificationService.deliver_notification(notification)
        
        return created_notifications
    
    @staticmethod
    def deliver_notification(notification):
        """Deliver notification via email and/or SMS based on user preferences"""
        try:
            # Email delivery
            if notification.user.email_notifications and notification.user.email:
                NotificationService.send_email_notification(notification)
            
            # SMS delivery (placeholder - would integrate with SMS service)
            if notification.user.sms_notifications and notification.user.phone_number:
                NotificationService.send_sms_notification(notification)
                
        except Exception as e:
            logger.error(f"Failed to deliver notification {notification.id}: {str(e)}")
    
    @staticmethod
    def send_email_notification(notification):
        """Send email notification"""
        try:
            subject = f"[Cardiff Robot Warehouse] {notification.title}"
            
            # Create email context
            context = {
                'notification': notification,
                'user': notification.user,
                'site_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:8080'),
                'notification_type_display': notification.get_notification_type_display(),
                'priority_display': notification.get_priority_display(),
            }
            
            # Add related object context
            if notification.related_device:
                context['device'] = notification.related_device
            if notification.related_reservation:
                context['reservation'] = notification.related_reservation
            if notification.related_feedback:
                context['feedback'] = notification.related_feedback
            
            # Render email templates
            html_message = render_to_string('notifications/email_notification.html', context)
            text_message = render_to_string('notifications/email_notification.txt', context)

            # Send via Mailtrap API if available, else SMTP
            EmailService.send_raw_email(
                subject=subject,
                plain_message=text_message,
                html_message=html_message,
                recipient_email=notification.user.email
            )
            
            # Update notification delivery status
            notification.email_sent = True
            notification.email_sent_at = timezone.now()
            notification.save(update_fields=['email_sent', 'email_sent_at'])
            
            logger.info(f"Email notification sent to {notification.user.email} for notification {notification.id}")
            
        except Exception as e:
            logger.error(f"Failed to send email notification {notification.id}: {str(e)}")
    
    @staticmethod
    def send_sms_notification(notification):
        """Send SMS notification (placeholder implementation)"""
        try:
            # This is a placeholder - in a real implementation, you would integrate
            # with an SMS service like Twilio, AWS SNS, or similar
            
            message = f"{notification.title}: {notification.message[:100]}..."
            phone_number = notification.user.phone_number
            
            # Placeholder SMS sending logic
            logger.info(f"SMS would be sent to {phone_number}: {message}")
            
            # Update notification delivery status
            notification.sms_sent = True
            notification.sms_sent_at = timezone.now()
            notification.save(update_fields=['sms_sent', 'sms_sent_at'])
            
        except Exception as e:
            logger.error(f"Failed to send SMS notification {notification.id}: {str(e)}")
    
    @staticmethod
    def create_reservation_notification(reservation, notification_type, actor_user=None, send_email=True):
        """Create reservation-related notifications"""
        title_map = {
            'reservation_approved': 'Reservation Approved',
            'reservation_rejected': 'Reservation Rejected',
            'reservation_cancelled': 'Reservation Cancelled',
            'reservation_reminder': 'Reservation Reminder',
            'pending_approval': 'Reservation Pending Approval'
        }
        
        message_map = {
            'reservation_approved': f'Your reservation for {reservation.device.name} has been approved.',
            'reservation_rejected': f'Your reservation for {reservation.device.name} has been rejected.',
            'reservation_cancelled': f'Your reservation for {reservation.device.name} has been cancelled.',
            'reservation_reminder': f'Your reservation for {reservation.device.name} starts soon.',
            'pending_approval': f'Your reservation for {reservation.device.name} has been created and is pending approval.'
        }
        
        title = title_map.get(notification_type, 'Reservation Update')
        message = message_map.get(notification_type, 'Your reservation has been updated.')
        
        # Add rejection reason if applicable
        if notification_type == 'reservation_rejected' and reservation.rejection_reason:
            message += f' Reason: {reservation.rejection_reason}'
        
        return NotificationService.create_notification(
            user=reservation.user,
            notification_type=notification_type,
            title=title,
            message=message,
            related_reservation=reservation,
            related_device=reservation.device,
            priority='high' if notification_type == 'reservation_reminder' else 'normal',
            send_email=send_email
        )
    
    @staticmethod
    def create_enhanced_reservation_notification(enhanced_reservation, notification_type, actor_user=None, notes=None, send_email=True):
        """Create enhanced reservation-related notifications with workflow status support"""
        reservation = enhanced_reservation.reservation
        venue_info = f" at {enhanced_reservation.venue.name}" if enhanced_reservation.venue else ""
        
        title_map = {
            'reservation_approved': 'Enhanced Reservation Approved',
            'reservation_rejected': 'Enhanced Reservation Rejected',
            'reservation_cancelled': 'Enhanced Reservation Cancelled',
            'reservation_reminder': 'Enhanced Reservation Reminder',
            'workflow_updated': 'Reservation Status Updated',
            'pending_approval': 'Reservation Pending Approval'
        }
        
        message_map = {
            'reservation_approved': f'Your enhanced reservation for {reservation.device.name}{venue_info} has been approved by {actor_user.get_display_name() if actor_user else "an administrator"}.',
            'reservation_rejected': f'Your enhanced reservation for {reservation.device.name}{venue_info} has been rejected by {actor_user.get_display_name() if actor_user else "an administrator"}.',
            'reservation_cancelled': f'Your enhanced reservation for {reservation.device.name}{venue_info} has been cancelled.',
            'reservation_reminder': f'Your enhanced reservation for {reservation.device.name}{venue_info} starts soon.',
            'workflow_updated': f'Your reservation for {reservation.device.name}{venue_info} status has been updated to {enhanced_reservation.get_workflow_status_display()}.',
            'pending_approval': f'Your reservation for {reservation.device.name}{venue_info} is now pending administrator approval.'
        }
        
        title = title_map.get(notification_type, 'Reservation Update')
        message = message_map.get(notification_type, 'Your reservation has been updated.')
        
        # Add approval/rejection notes if provided
        if notes and notification_type in ['reservation_approved', 'reservation_rejected']:
            message += f' Notes: {notes}'
        
        # Add venue information to message if available
        if enhanced_reservation.venue and notification_type not in ['workflow_updated']:
            message += f' Location: {enhanced_reservation.venue.building}, {enhanced_reservation.venue.room_number}.'
        
        # Determine priority based on notification type and workflow status
        priority = 'normal'
        if notification_type == 'reservation_reminder':
            priority = 'high'
        elif notification_type == 'reservation_rejected':
            priority = 'high'
        elif enhanced_reservation.workflow_status == 'pending_approval':
            priority = 'normal'
        
        return NotificationService.create_notification(
            user=reservation.user,
            notification_type=notification_type,
            title=title,
            message=message,
            related_reservation=reservation,
            related_device=reservation.device,
            priority=priority,
            send_email=send_email
        )
    
    @staticmethod
    def notify_admin_new_approval_request(enhanced_reservation):
        """Notify administrators about new approval requests"""
        reservation = enhanced_reservation.reservation
        venue_info = f" at {enhanced_reservation.venue.name}" if enhanced_reservation.venue else ""
        
        title = 'New Reservation Approval Request'
        message = f'A new reservation request from {reservation.user.get_display_name()} for {reservation.device.name}{venue_info} requires your approval.'
        
        # Get all staff users who should receive approval notifications
        admin_users = User.objects.filter(
            is_staff=True, 
            is_active=True,
            email_notifications=True  # Only notify users who have email notifications enabled
        )
        
        notifications = []
        for admin_user in admin_users:
            notification = NotificationService.create_notification(
                user=admin_user,
                notification_type='system_announcement',
                title=title,
                message=message,
                related_reservation=reservation,
                related_device=reservation.device,
                priority='normal'
            )
            notifications.append(notification)
        
        return notifications
    
    @staticmethod
    def notify_approval_decision_made(enhanced_reservation, decision, actor_user, notes=None):
        """Notify user about approval decision and send real-time updates"""
        notification_type = 'reservation_approved' if decision == 'approved' else 'reservation_rejected'
        
        # Create notification for the user
        user_notification = NotificationService.create_enhanced_reservation_notification(
            enhanced_reservation=enhanced_reservation,
            notification_type=notification_type,
            actor_user=actor_user,
            notes=notes,
            send_email=False
        )
        
        # Also notify other admins about the decision for transparency
        admin_users = User.objects.filter(
            is_staff=True, 
            is_active=True
        ).exclude(id=actor_user.id)  # Exclude the admin who made the decision
        
        admin_notifications = []
        for admin_user in admin_users:
            admin_title = f'Reservation {decision.title()}'
            admin_message = f'{actor_user.get_display_name()} has {decision} a reservation request from {enhanced_reservation.reservation.user.get_display_name()} for {enhanced_reservation.reservation.device.name}.'
            
            if notes:
                admin_message += f' Notes: {notes}'
            
            admin_notification = NotificationService.create_notification(
                user=admin_user,
                notification_type='system_announcement',
                title=admin_title,
                message=admin_message,
                related_reservation=enhanced_reservation.reservation,
                related_device=enhanced_reservation.reservation.device,
                priority='low'
            )
            admin_notifications.append(admin_notification)
        
        return {
            'user_notification': user_notification,
            'admin_notifications': admin_notifications
        }
    
    @staticmethod
    def send_approval_email_notification(enhanced_reservation, decision, actor_user, notes=None):
        """Send specialized email notification for approval decisions"""
        try:
            reservation = enhanced_reservation.reservation
            user = reservation.user
            
            if not user.email or not user.email_notifications:
                return False
            
            # Determine email template and subject based on decision
            if decision == 'approved':
                template_name = 'notifications/reservation_approved_email.html'
                text_template_name = 'notifications/reservation_approved_email.txt'
                subject = f'[Cardiff Robot Warehouse] Reservation Approved - {reservation.device.name}'
            else:
                template_name = 'notifications/reservation_rejected_email.html'
                text_template_name = 'notifications/reservation_rejected_email.txt'
                subject = f'[Cardiff Robot Warehouse] Reservation Rejected - {reservation.device.name}'
            
            # Create comprehensive email context
            context = {
                'user': user,
                'reservation': reservation,
                'enhanced_reservation': enhanced_reservation,
                'device': reservation.device,
                'venue': enhanced_reservation.venue,
                'decision': decision,
                'actor_user': actor_user,
                'notes': notes,
                'site_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:8080'),
                'reservation_url': f"{getattr(settings, 'FRONTEND_URL', 'http://localhost:8080')}/my-reservations",
                'start_time': reservation.start_time,
                'end_time': reservation.end_time,
                'duration': reservation.duration_hours,
                'workflow_status': enhanced_reservation.get_workflow_status_display(),
            }
            
            # Render email templates
            html_message = render_to_string(template_name, context)
            text_message = render_to_string(text_template_name, context)

            # Send via Mailtrap API if available, else SMTP
            EmailService.send_raw_email(
                subject=subject,
                plain_message=text_message,
                html_message=html_message,
                recipient_email=user.email
            )
            
            logger.info(f"Approval decision email sent to {user.email} for reservation {reservation.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send approval decision email: {str(e)}")
            return False
    
    @staticmethod
    def send_cancellation_email_notification(enhanced_reservation, cancelled_by, is_self_cancel=True):
        """Send email notification for reservation cancellation"""
        try:
            reservation = enhanced_reservation.reservation
            user = reservation.user
            
            if not user.email or not user.email_notifications:
                return False
            
            # Determine email template and subject based on who cancelled
            if is_self_cancel:
                template_name = 'notifications/reservation_cancelled_self_email.html'
                text_template_name = 'notifications/reservation_cancelled_self_email.txt'
                subject = f'[Cardiff Robot Warehouse] Reservation Cancelled - {reservation.device.name}'
            else:
                template_name = 'notifications/reservation_cancelled_admin_email.html'
                text_template_name = 'notifications/reservation_cancelled_admin_email.txt'
                subject = f'[Cardiff Robot Warehouse] Reservation Cancelled by Admin - {reservation.device.name}'
            
            # Create comprehensive email context
            context = {
                'user': user,
                'reservation': reservation,
                'enhanced_reservation': enhanced_reservation,
                'device': reservation.device,
                'venue': enhanced_reservation.venue,
                'cancelled_by': cancelled_by,
                'is_self_cancel': is_self_cancel,
                'site_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:8080'),
                'reservation_url': f"{getattr(settings, 'FRONTEND_URL', 'http://localhost:8080')}/my-reservations",
                'start_time': reservation.start_time,
                'end_time': reservation.end_time,
                'duration': reservation.duration_hours,
                'workflow_status': enhanced_reservation.get_workflow_status_display(),
            }
            
            # Render email templates
            html_message = render_to_string(template_name, context)
            text_message = render_to_string(text_template_name, context)

            # Send via Mailtrap API if available, else SMTP
            EmailService.send_raw_email(
                subject=subject,
                plain_message=text_message,
                html_message=html_message,
                recipient_email=user.email
            )
            
            logger.info(f"Cancellation email sent to {user.email} for reservation {reservation.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send cancellation email: {str(e)}")
            return False
    
    @staticmethod
    def create_feedback_notification(feedback, notification_type, actor_user=None):
        """Create feedback-related notifications"""
        if notification_type == 'feedback_response':
            title = 'Feedback Response Received'
            message = f'You have received a response to your feedback: {feedback.subject}'
            user = feedback.user
        else:
            title = f'New {feedback.get_priority_display()} Priority Feedback'
            message = f'New feedback from {feedback.user.get_display_name()}: {feedback.subject}'
            # For staff notifications, we'll handle this in the calling code
            user = None
        
        if user:
            return NotificationService.create_notification(
                user=user,
                notification_type=notification_type,
                title=title,
                message=message,
                related_feedback=feedback,
                related_device=feedback.device,
                priority=feedback.priority
            )
    
    @staticmethod
    def create_system_announcement(title, message, priority='normal', expires_at=None, user_filter=None):
        """Create system announcement for all or filtered users"""
        if user_filter:
            users = User.objects.filter(**user_filter, is_active=True)
        else:
            users = User.objects.filter(is_active=True)
        
        return NotificationService.create_bulk_notifications(
            users=users,
            notification_type='system_announcement',
            title=title,
            message=message,
            priority=priority,
            expires_at=expires_at
        )
    
    @staticmethod
    def create_device_maintenance_notification(device, maintenance_type='scheduled'):
        """Create device maintenance notifications"""
        if maintenance_type == 'scheduled':
            title = 'Device Maintenance Scheduled'
            message = f'Maintenance has been scheduled for {device.name}. The device may be unavailable during this time.'
        else:
            title = 'Device Under Maintenance'
            message = f'{device.name} is currently under maintenance and unavailable for reservations.'
        
        # Notify users with active reservations for this device
        active_reservations = device.reservations.filter(
            status='approved',
            start_time__gte=timezone.now()
        )
        
        notifications = []
        for reservation in active_reservations:
            notification = NotificationService.create_notification(
                user=reservation.user,
                notification_type='maintenance_scheduled',
                title=title,
                message=message,
                related_device=device,
                related_reservation=reservation,
                priority='high'
            )
            notifications.append(notification)
        
        return notifications
    
    @staticmethod
    def cleanup_expired_notifications():
        """Clean up expired notifications"""
        expired_notifications = Notification.objects.filter(
            expires_at__isnull=False,
            expires_at__lte=timezone.now()
        )
        
        count = expired_notifications.count()
        expired_notifications.delete()
        
        logger.info(f"Cleaned up {count} expired notifications")
        return count
    
    @staticmethod
    def cleanup_old_notifications(days=90):
        """Clean up old read notifications"""
        from datetime import timedelta
        
        cutoff_date = timezone.now() - timedelta(days=days)
        old_notifications = Notification.objects.filter(
            is_read=True,
            read_at__lt=cutoff_date
        )
        
        count = old_notifications.count()
        old_notifications.delete()
        
        logger.info(f"Cleaned up {count} old read notifications")
        return count
    
    @staticmethod
    def get_notification_statistics():
        """Get comprehensive notification statistics"""
        from django.db.models import Count, Q
        from datetime import timedelta
        
        now = timezone.now()
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)
        
        stats = {
            'total_notifications': Notification.objects.count(),
            'unread_notifications': Notification.objects.filter(is_read=False).count(),
            'notifications_last_7_days': Notification.objects.filter(
                created_at__gte=seven_days_ago
            ).count(),
            'notifications_last_30_days': Notification.objects.filter(
                created_at__gte=thirty_days_ago
            ).count(),
            'expired_notifications': Notification.objects.filter(
                expires_at__isnull=False,
                expires_at__lte=now
            ).count(),
            'email_delivery_rate': 0,
            'sms_delivery_rate': 0
        }
        
        # Calculate delivery rates
        total_with_email = Notification.objects.exclude(user__email='').count()
        if total_with_email > 0:
            email_sent = Notification.objects.filter(email_sent=True).count()
            stats['email_delivery_rate'] = round((email_sent / total_with_email) * 100, 2)
        
        total_with_sms = Notification.objects.exclude(user__phone_number='').count()
        if total_with_sms > 0:
            sms_sent = Notification.objects.filter(sms_sent=True).count()
            stats['sms_delivery_rate'] = round((sms_sent / total_with_sms) * 100, 2)
        
        # Notifications by type
        stats['by_type'] = dict(
            Notification.objects.values('notification_type')
            .annotate(count=Count('id'))
            .values_list('notification_type', 'count')
        )
        
        # Notifications by priority
        stats['by_priority'] = dict(
            Notification.objects.values('priority')
            .annotate(count=Count('id'))
            .values_list('priority', 'count')
        )
        
        return stats


class NotificationScheduler:
    """Service for scheduling and managing notification tasks"""
    
    @staticmethod
    def schedule_reservation_reminders():
        """Schedule reminders for upcoming reservations"""
        from datetime import timedelta
        
        # Find reservations starting in 1 hour
        one_hour_from_now = timezone.now() + timedelta(hours=1)
        upcoming_reservations = Reservation.objects.filter(
            status='approved',
            start_time__lte=one_hour_from_now,
            start_time__gt=timezone.now()
        )
        
        reminders_sent = 0
        for reservation in upcoming_reservations:
            # Check if reminder already sent
            existing_reminder = Notification.objects.filter(
                user=reservation.user,
                notification_type='reservation_reminder',
                related_reservation=reservation
            ).exists()
            
            if not existing_reminder:
                NotificationService.create_reservation_notification(
                    reservation=reservation,
                    notification_type='reservation_reminder'
                )
                reminders_sent += 1
        
        return reminders_sent
    
    @staticmethod
    def check_overdue_reservations():
        """Check for overdue reservations and notify staff"""
        overdue_reservations = []
        
        for reservation in Reservation.objects.filter(status='approved'):
            if reservation.is_overdue():
                overdue_reservations.append(reservation)
        
        if overdue_reservations:
            # Notify staff about overdue reservations
            staff_users = User.objects.filter(is_staff=True, is_active=True)
            
            for staff_user in staff_users:
                message = f"There are {len(overdue_reservations)} overdue reservations that need attention."
                NotificationService.create_notification(
                    user=staff_user,
                    notification_type='system_announcement',
                    title='Overdue Reservations Alert',
                    message=message,
                    priority='high'
                )
        
        return len(overdue_reservations)