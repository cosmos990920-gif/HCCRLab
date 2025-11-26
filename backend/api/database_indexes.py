# Database Indexing for Performance Optimization
# Implements custom database indexes for improved query performance

from django.db import models
from django.contrib.postgres.indexes import GinIndex, BTreeIndex
from django.db.models import Index


class DatabaseIndexes:
    """
    Centralized database index definitions for performance optimization
    """
    
    # Device model indexes
    DEVICE_INDEXES = [
        # Composite indexes for common query patterns
        Index(fields=['status', 'is_active'], name='device_status_active_idx'),
        Index(fields=['category', 'status'], name='device_category_status_idx'),
        Index(fields=['location', 'status'], name='device_location_status_idx'),
        Index(fields=['category', 'location', 'status'], name='device_cat_loc_status_idx'),
        
        # Search and filtering indexes
        Index(fields=['name'], name='device_name_idx'),
        Index(fields=['model_number'], name='device_model_idx'),
        Index(fields=['serial_number'], name='device_serial_idx'),
        Index(fields=['manufacturer'], name='device_manufacturer_idx'),
        
        # Date-based indexes
        Index(fields=['created_at'], name='device_created_idx'),
        Index(fields=['updated_at'], name='device_updated_idx'),
        Index(fields=['purchase_date'], name='device_purchase_idx'),
        Index(fields=['next_maintenance'], name='device_maintenance_idx'),
        
        # Availability checking indexes
        Index(fields=['status', 'created_at'], name='device_status_created_idx'),
        Index(fields=['is_active', 'status', 'category'], name='device_active_status_cat_idx'),
    ]
    
    # Reservation model indexes
    RESERVATION_INDEXES = [
        # Time-based indexes for availability checking
        Index(fields=['device', 'start_time', 'end_time'], name='reservation_device_time_idx'),
        Index(fields=['start_time', 'end_time'], name='reservation_time_range_idx'),
        Index(fields=['device', 'status', 'start_time'], name='reservation_device_status_start_idx'),
        
        # User and status indexes
        Index(fields=['user', 'status'], name='reservation_user_status_idx'),
        Index(fields=['user', 'created_at'], name='reservation_user_created_idx'),
        Index(fields=['status', 'start_time'], name='reservation_status_start_idx'),
        Index(fields=['status', 'created_at'], name='reservation_status_created_idx'),
        
        # Approval workflow indexes
        Index(fields=['approved_by', 'approved_at'], name='reservation_approval_idx'),
        Index(fields=['status', 'approved_at'], name='reservation_status_approved_idx'),
        
        # Priority and scheduling indexes
        Index(fields=['priority', 'start_time'], name='reservation_priority_start_idx'),
        Index(fields=['device', 'priority', 'status'], name='reservation_device_priority_idx'),
        
        # Overdue and cleanup indexes
        Index(fields=['end_time', 'status'], name='reservation_end_status_idx'),
        Index(fields=['start_time', 'status'], name='reservation_start_status_idx'),
    ]
    
    # Feedback model indexes
    FEEDBACK_INDEXES = [
        # User and status indexes
        Index(fields=['user', 'status'], name='feedback_user_status_idx'),
        Index(fields=['feedback_type', 'status'], name='feedback_type_status_idx'),
        Index(fields=['priority', 'status'], name='feedback_priority_status_idx'),
        Index(fields=['status', 'created_at'], name='feedback_status_created_idx'),
        
        # Device-related feedback indexes
        Index(fields=['device', 'feedback_type'], name='feedback_device_type_idx'),
        Index(fields=['device', 'status'], name='feedback_device_status_idx'),
        
        # Response tracking indexes
        Index(fields=['responded_by', 'responded_at'], name='feedback_response_idx'),
        Index(fields=['status', 'responded_at'], name='feedback_status_responded_idx'),
        
        # Analytics indexes
        Index(fields=['created_at', 'feedback_type'], name='feedback_created_type_idx'),
        Index(fields=['priority', 'created_at'], name='feedback_priority_created_idx'),
    ]
    
    # Notification model indexes
    NOTIFICATION_INDEXES = [
        # User notification indexes
        Index(fields=['user', 'is_read'], name='notification_user_read_idx'),
        Index(fields=['user', 'created_at'], name='notification_user_created_idx'),
        Index(fields=['user', 'notification_type'], name='notification_user_type_idx'),
        
        # Type and priority indexes
        Index(fields=['notification_type', 'created_at'], name='notification_type_created_idx'),
        Index(fields=['priority', 'is_read'], name='notification_priority_read_idx'),
        Index(fields=['priority', 'created_at'], name='notification_priority_created_idx'),
        
        # Cleanup and expiry indexes
        Index(fields=['expires_at'], name='notification_expires_idx'),
        Index(fields=['created_at', 'is_read'], name='notification_created_read_idx'),
        
        # Related object indexes
        Index(fields=['related_reservation', 'user'], name='notification_reservation_user_idx'),
        Index(fields=['related_device', 'user'], name='notification_device_user_idx'),
        Index(fields=['related_feedback', 'user'], name='notification_feedback_user_idx'),
    ]
    
    # User activity indexes
    USER_ACTIVITY_INDEXES = [
        # User activity tracking
        Index(fields=['user', 'activity_type'], name='activity_user_type_idx'),
        Index(fields=['user', 'created_at'], name='activity_user_created_idx'),
        Index(fields=['activity_type', 'created_at'], name='activity_type_created_idx'),
        
        # Security and audit indexes
        Index(fields=['ip_address', 'created_at'], name='activity_ip_created_idx'),
        Index(fields=['activity_type', 'ip_address'], name='activity_type_ip_idx'),
        
        # Related object indexes
        Index(fields=['related_reservation', 'activity_type'], name='activity_reservation_type_idx'),
        Index(fields=['related_device', 'activity_type'], name='activity_device_type_idx'),
    ]
    
    # Audit log indexes
    AUDIT_LOG_INDEXES = [
        # Primary audit indexes
        Index(fields=['timestamp', 'action'], name='audit_timestamp_action_idx'),
        Index(fields=['user', 'timestamp'], name='audit_user_timestamp_idx'),
        Index(fields=['action', 'success'], name='audit_action_success_idx'),
        Index(fields=['severity', 'timestamp'], name='audit_severity_timestamp_idx'),
        
        # Security indexes
        Index(fields=['ip_address', 'timestamp'], name='audit_ip_timestamp_idx'),
        Index(fields=['action', 'ip_address'], name='audit_action_ip_idx'),
        Index(fields=['user', 'action', 'timestamp'], name='audit_user_action_time_idx'),
        
        # Content type indexes for generic relations
        Index(fields=['content_type', 'object_id'], name='audit_content_object_idx'),
    ]


class IndexOptimizationMixin:
    """
    Mixin to add index-aware query optimizations
    """
    
    def get_optimized_queryset(self):
        """
        Get queryset optimized for database indexes
        """
        queryset = self.get_queryset()
        
        # Apply index-friendly ordering
        if hasattr(self, 'get_index_optimized_ordering'):
            ordering = self.get_index_optimized_ordering()
            if ordering:
                queryset = queryset.order_by(*ordering)
        
        return queryset
    
    def get_index_optimized_ordering(self):
        """
        Override in subclasses to provide index-optimized ordering
        """
        return None


class DeviceIndexOptimization(IndexOptimizationMixin):
    """
    Device-specific index optimizations
    """
    
    def get_index_optimized_ordering(self):
        """
        Ordering that uses device indexes efficiently
        """
        # Use composite index: status, is_active, created_at
        return ['status', '-is_active', '-created_at']
    
    def filter_by_availability(self, queryset, available_only=True):
        """
        Filter devices by availability using optimized indexes
        """
        if available_only:
            # Uses device_status_active_idx
            return queryset.filter(status='available', is_active=True)
        return queryset
    
    def filter_by_category_and_location(self, queryset, category_id=None, location_id=None):
        """
        Filter by category and location using composite index
        """
        filters = {}
        if category_id:
            filters['category_id'] = category_id
        if location_id:
            filters['location_id'] = location_id
        
        if filters:
            # Uses device_cat_loc_status_idx when combined with status
            return queryset.filter(**filters)
        return queryset


class ReservationIndexOptimization(IndexOptimizationMixin):
    """
    Reservation-specific index optimizations
    """
    
    def get_index_optimized_ordering(self):
        """
        Ordering that uses reservation indexes efficiently
        """
        # Use index: status, start_time
        return ['status', '-start_time']
    
    def filter_by_time_range(self, queryset, start_time, end_time):
        """
        Filter reservations by time range using optimized indexes
        """
        # Uses reservation_time_range_idx
        return queryset.filter(
            start_time__lt=end_time,
            end_time__gt=start_time
        )
    
    def filter_by_device_and_status(self, queryset, device_id, status=None):
        """
        Filter by device and status using composite index
        """
        filters = {'device_id': device_id}
        if status:
            filters['status'] = status
        
        # Uses reservation_device_status_start_idx
        return queryset.filter(**filters)
    
    def get_user_reservations_optimized(self, queryset, user_id, status=None):
        """
        Get user reservations using optimized indexes
        """
        filters = {'user_id': user_id}
        if status:
            filters['status'] = status
        
        # Uses reservation_user_status_idx
        return queryset.filter(**filters).order_by('-created_at')


class FeedbackIndexOptimization(IndexOptimizationMixin):
    """
    Feedback-specific index optimizations
    """
    
    def get_index_optimized_ordering(self):
        """
        Ordering that uses feedback indexes efficiently
        """
        # Use index: status, created_at
        return ['status', '-created_at']
    
    def filter_by_status_and_type(self, queryset, status=None, feedback_type=None):
        """
        Filter feedback by status and type using indexes
        """
        filters = {}
        if status:
            filters['status'] = status
        if feedback_type:
            filters['feedback_type'] = feedback_type
        
        if filters:
            return queryset.filter(**filters)
        return queryset
    
    def get_unresponded_feedback(self, queryset):
        """
        Get unresponded feedback using optimized query
        """
        # Uses feedback_status_responded_idx
        return queryset.filter(
            status__in=['open', 'in_progress'],
            responded_at__isnull=True
        )


class NotificationIndexOptimization(IndexOptimizationMixin):
    """
    Notification-specific index optimizations
    """
    
    def get_index_optimized_ordering(self):
        """
        Ordering that uses notification indexes efficiently
        """
        # Use index: user, created_at
        return ['-created_at']
    
    def get_user_notifications_optimized(self, queryset, user_id, unread_only=False):
        """
        Get user notifications using optimized indexes
        """
        # Uses notification_user_read_idx or notification_user_created_idx
        filters = {'user_id': user_id}
        if unread_only:
            filters['is_read'] = False
        
        return queryset.filter(**filters).order_by('-created_at')
    
    def filter_by_type_and_priority(self, queryset, notification_type=None, priority=None):
        """
        Filter notifications by type and priority using indexes
        """
        filters = {}
        if notification_type:
            filters['notification_type'] = notification_type
        if priority:
            filters['priority'] = priority
        
        if filters:
            return queryset.filter(**filters)
        return queryset


# Database maintenance utilities
class IndexMaintenanceUtils:
    """
    Utilities for database index maintenance and monitoring
    """
    
    @staticmethod
    def get_index_usage_stats():
        """
        Get database index usage statistics (PostgreSQL specific)
        """
        from django.db import connection
        
        if 'postgresql' not in connection.vendor:
            return {'error': 'Index statistics only available for PostgreSQL'}
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    indexname,
                    idx_scan as index_scans,
                    idx_tup_read as tuples_read,
                    idx_tup_fetch as tuples_fetched
                FROM pg_stat_user_indexes 
                WHERE schemaname = 'public'
                AND tablename LIKE 'api_%'
                ORDER BY idx_scan DESC;
            """)
            
            columns = [col[0] for col in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
        return results
    
    @staticmethod
    def get_unused_indexes():
        """
        Identify potentially unused indexes (PostgreSQL specific)
        """
        from django.db import connection
        
        if 'postgresql' not in connection.vendor:
            return {'error': 'Unused index detection only available for PostgreSQL'}
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    indexname,
                    idx_scan as scans
                FROM pg_stat_user_indexes 
                WHERE schemaname = 'public'
                AND tablename LIKE 'api_%'
                AND idx_scan = 0
                ORDER BY tablename, indexname;
            """)
            
            columns = [col[0] for col in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
        return results
    
    @staticmethod
    def analyze_query_performance(query_sql):
        """
        Analyze query performance and index usage
        """
        from django.db import connection
        
        with connection.cursor() as cursor:
            # Use EXPLAIN ANALYZE for detailed performance info
            cursor.execute(f"EXPLAIN ANALYZE {query_sql}")
            results = cursor.fetchall()
            
        return [row[0] for row in results]
    
    @staticmethod
    def suggest_missing_indexes(model_class):
        """
        Suggest missing indexes based on model fields and common query patterns
        """
        suggestions = []
        
        # Check for foreign key fields without indexes
        for field in model_class._meta.get_fields():
            if hasattr(field, 'related_model') and field.related_model:
                if not any(field.name in idx.fields for idx in getattr(model_class._meta, 'indexes', [])):
                    suggestions.append({
                        'type': 'foreign_key',
                        'field': field.name,
                        'suggestion': f"Index(fields=['{field.name}'])"
                    })
        
        # Check for commonly filtered fields
        common_filter_fields = ['status', 'is_active', 'created_at', 'updated_at']
        for field_name in common_filter_fields:
            if hasattr(model_class, field_name):
                if not any(field_name in idx.fields for idx in getattr(model_class._meta, 'indexes', [])):
                    suggestions.append({
                        'type': 'common_filter',
                        'field': field_name,
                        'suggestion': f"Index(fields=['{field_name}'])"
                    })
        
        return suggestions