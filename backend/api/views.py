from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Count
from django.contrib.auth import get_user_model
from .models import (
    Device, DeviceCategory, Location, Reservation, Feedback, Notification, UserActivity,
    Venue, EnhancedReservation, ComputerRental, BusinessTimeRule, TimeRuleException, SystemConfig, Accessory
)

User = get_user_model()
from .serializers import (
    DeviceSerializer, DeviceCategorySerializer, LocationSerializer,
    ReservationSerializer, FeedbackSerializer, NotificationSerializer,
    ReservationApprovalSerializer, BatchReservationSerializer,
    CreateFeedbackSerializer, FeedbackResponseSerializer,
    FeedbackAnalyticsSerializer, BatchFeedbackSerializer,
    NotificationPreferencesSerializer, CreateNotificationSerializer,
    NotificationAnalyticsSerializer, BulkNotificationActionSerializer,
    # Enhanced Reservation System Serializers
    VenueSerializer, VenueAvailabilitySerializer,
    EnhancedReservationSerializer, CreateEnhancedReservationSerializer, WorkflowUpdateSerializer,
    ComputerRentalSerializer, CreateComputerRentalSerializer, ComputerRentalStatusUpdateSerializer,
    ComputerAvailabilitySerializer, CostCalculationSerializer,
    # Business Time Rule Management Serializers
    BusinessTimeRuleSerializer, CreateBusinessTimeRuleSerializer,
    TimeRuleExceptionSerializer, CreateTimeRuleExceptionSerializer,
    TimeRuleValidationSerializer, BusinessHoursConfigSerializer,
    AccessorySerializer
)
from .permissions import (
    DevicePermission, ReservationPermission, FeedbackPermission,
    IsStaffOrReadOnly, CanApproveReservations, CanManageDevices
)
from .notification_service import NotificationService
from .time_conflict_service import TimeConflictDetector, RealTimeConflictChecker
from .business_time_service import BusinessTimeRuleService, WorkingHoursManager, HolidayManager

# --- Computer Inventory Management (Admin) ---
from rest_framework.decorators import action
from rest_framework.response import Response

class ComputerInventoryViewSet(viewsets.ViewSet):
    """Admin-facing computer inventory CRUD using Device model filtered to computer categories.
    This provides a thin API for the existing frontend ComputerInventoryManager component.
    """
    permission_classes = [permissions.IsAdminUser]

    def list(self, request):
        queryset = Device.objects.filter(category__name__iregex=r"laptop|desktop|workstation|tablet|chromebook|computer")
        serializer = DeviceSerializer(queryset, many=True, context={ 'request': request })
        return Response(serializer.data)

    def create(self, request):
        data = request.data.copy()
        # Map simple fields
        if 'model' in data and 'model_number' not in data:
            data['model_number'] = data.get('model')
        # Ensure name exists
        name = data.get('name') or 'Computer'
        data['name'] = name
        # Ensure description is present (Device.description is required)
        if not data.get('description'):
            data['description'] = f"Auto-created device for {name}"
        # Ensure specifications is JSON
        specs = data.get('specifications')
        if isinstance(specs, str):
            data['specifications'] = { 'notes': specs }
        # Default status
        if 'status' not in data:
            data['status'] = 'available'
        # Ensure unique serial_number to avoid unique constraint issues when blank
        if not data.get('serial_number'):
            import uuid as _uuid
            data['serial_number'] = f"SN-{_uuid.uuid4().hex[:12].upper()}"

        # Ensure category and location exist
        from .models import DeviceCategory, Location
        category = DeviceCategory.objects.filter(name__iregex=r"computer|laptop|desktop|workstation|tablet|chromebook").first()
        if not category:
            category, _ = DeviceCategory.objects.get_or_create(name='Computers', defaults={ 'description': 'Computer equipment' })
        location = Location.objects.first()
        if not location:
            location, _ = Location.objects.get_or_create(name='Default Lab', defaults={ 'building': 'Main', 'room': '101' })
        data['category'] = str(category.id)
        data['location'] = str(location.id)

        serializer = DeviceSerializer(data=data, context={ 'request': request })
        serializer.is_valid(raise_exception=True)
        device = serializer.save()
        return Response(DeviceSerializer(device, context={ 'request': request }).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        device = Device.objects.get(pk=pk)
        return Response(DeviceSerializer(device, context={ 'request': request }).data)

    def partial_update(self, request, pk=None):
        device = Device.objects.get(pk=pk)
        data = request.data.copy()
        if 'model' in data and 'model_number' not in data:
            data['model_number'] = data.get('model')
        specs = data.get('specifications')
        if isinstance(specs, str):
            data['specifications'] = { 'notes': specs }
        serializer = DeviceSerializer(device, data=data, partial=True, context={ 'request': request })
        serializer.is_valid(raise_exception=True)
        device = serializer.save()
        return Response(DeviceSerializer(device, context={ 'request': request }).data)

    def destroy(self, request, pk=None):
        device = Device.objects.get(pk=pk)
        device.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        device = Device.objects.get(pk=pk)
        status_value = request.data.get('status')
        if status_value not in dict(Device.STATUS_CHOICES):
            return Response({ 'error': 'Invalid status' }, status=status.HTTP_400_BAD_REQUEST)
        device.status = status_value
        device.save(update_fields=['status'])
        return Response({ 'status': device.status })

# Import pagination
from .pagination import PaginationMixin, OptimizedPaginationMixin

class DeviceViewSet(viewsets.ModelViewSet):
    """Enhanced DeviceViewSet with proper permissions and additional actions"""
    queryset = Device.objects.select_related('category', 'location').prefetch_related('reservations', 'accessories')
    serializer_class = DeviceSerializer
    permission_classes = [DevicePermission]
    filterset_fields = ['category', 'location', 'status', 'condition']
    search_fields = ['name', 'description', 'model_number', 'manufacturer']
    ordering_fields = ['name', 'created_at', 'category__name', 'location__name']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter devices based on user permissions and active status"""
        queryset = self.queryset.filter(is_active=True)
        
        # Add availability filtering
        availability = self.request.query_params.get('availability')
        if availability == 'available':
            queryset = queryset.filter(status='available')
        elif availability == 'unavailable':
            queryset = queryset.exclude(status='available')
        
        return queryset

    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Get device availability calendar"""
        device = self.get_object()
        
        # Get date range from query params
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from datetime import datetime
            start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get reservations in the date range
        reservations = device.reservations.filter(
            status__in=['pending', 'approved'],
            start_time__lt=end,
            end_time__gt=start
        ).order_by('start_time')
        
        availability_data = {
            'device_id': device.id,
            'device_name': device.name,
            'is_available': device.is_available(),
            'current_status': device.get_availability_status(),
            'reservations': [
                {
                    'id': str(res.id),
                    'start_time': res.start_time,
                    'end_time': res.end_time,
                    'status': res.status,
                    'user': res.user.get_display_name(),
                    'purpose': res.purpose
                }
                for res in reservations
            ]
        }
        
        return Response(availability_data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reserve(self, request, pk=None):
        """Quick reserve device"""
        device = self.get_object()
        
        # Check if user can make reservations
        if not request.user.student_id and not request.user.is_staff:
            return Response(
                {'error': 'Only students and staff can make reservations'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Create reservation using ReservationSerializer
        reservation_data = request.data.copy()
        reservation_data['device'] = device.id
        
        serializer = ReservationSerializer(data=reservation_data, context={'request': request})
        
        if serializer.is_valid():
            reservation = serializer.save(user=request.user)

            # Auto-approve if system flag is enabled
            try:
                if SystemConfig.get_config().auto_approve_enabled and reservation.status == 'pending':
                    reservation.status = 'approved'
                    # quick reserve by regular user: approved_by left as None
                    reservation.approved_at = timezone.now()
                    reservation.save(update_fields=['status', 'approved_at'])
                    # Update device status
                    from .device_utils import recalculate_device_status
                    recalculate_device_status(device)
            except Exception:
                pass
            
            # Track device reservation activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='reservation_create',
                description=f'Reserved device: {device.name}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={'device_id': str(device.id), 'reservation_id': str(reservation.id)},
                related_device=device,
                related_reservation=reservation
            )
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class DeviceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Device category viewset with read-only access"""
    queryset = DeviceCategory.objects.filter(is_active=True)
    serializer_class = DeviceCategorySerializer
    # Allow anonymous read-only access
    permission_classes = [permissions.AllowAny]
    ordering = ['name']


class LocationViewSet(viewsets.ReadOnlyModelViewSet):
    """Location viewset with read-only access and image support"""
    queryset = Location.objects.filter(is_active=True).prefetch_related('venues')
    serializer_class = LocationSerializer
    # Allow anonymous read-only access
    permission_classes = [permissions.AllowAny]
    ordering = ['building', 'room']
    
    @action(detail=True, methods=['get'])
    def details(self, request, pk=None):
        """Get location details with image and venue information"""
        location = self.get_object()
        
        # Get venue information for this location
        venues = location.venues.filter(is_active=True).order_by('number')
        venue_data = []
        
        for venue in venues:
            current_reservations = venue.get_current_reservations().count()
            venue_data.append({
                'id': venue.id,
                'name': venue.name,
                'number': venue.number,
                'description': venue.description,
                'capacity': venue.capacity,
                'current_usage': current_reservations,
                'usage_percentage': venue.get_usage_percentage(),
                'is_available': current_reservations < venue.capacity
            })
        
        response_data = {
            'location': LocationSerializer(location, context={'request': request}).data,
            'image_url': location.image.url if location.image else None,
            'venues': venue_data,
            'total_venues': len(venue_data),
            'available_venues': len([v for v in venue_data if v['is_available']])
        }
        
        return Response(response_data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def upload_image(self, request, pk=None):
        """Upload image for a location (admin only)"""
        location = self.get_object()
        
        if 'image' not in request.FILES:
            return Response(
                {'error': 'image file is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        image = request.FILES['image']
        
        # Validate file type
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if image.content_type not in allowed_types:
            return Response(
                {'error': 'Only image files (JPEG, PNG, GIF, WebP) are allowed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if image.size > max_size:
            return Response(
                {'error': 'File size must be less than 10MB'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update location
        location.image = image
        location.save()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Uploaded image for location {location.name}',
            details={
                'location_id': str(location.id),
                'file_name': image.name,
                'file_size': image.size
            }
        )
        
        return Response({
            'message': 'Location image uploaded successfully',
            'location': LocationSerializer(location, context={'request': request}).data,
            'image_url': location.image.url if location.image else None
        })
    
    @action(detail=True, methods=['delete'], permission_classes=[permissions.IsAdminUser])
    def remove_image(self, request, pk=None):
        """Remove image from a location (admin only)"""
        location = self.get_object()
        
        if not location.image:
            return Response(
                {'error': 'No image to remove'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Delete the file
        old_file_name = location.image.name
        location.image.delete(save=False)
        location.save()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Removed image from location {location.name}',
            details={
                'location_id': str(location.id),
                'removed_file': old_file_name
            }
        )
        
        return Response({
            'message': 'Location image removed successfully',
            'location': LocationSerializer(location).data
        })
    
    @action(detail=False, methods=['get'])
    def with_images(self, request):
        """Get all locations that have images"""
        locations_with_images = self.get_queryset().exclude(
            Q(image='') | Q(image__isnull=True)
        )
        
        locations_data = []
        for location in locations_with_images:
            location_data = LocationSerializer(location, context={'request': request}).data
            location_data['venue_count'] = location.venues.filter(is_active=True).count()
            locations_data.append(location_data)
        
        return Response({
            'locations_with_images': locations_data,
            'total_count': len(locations_data)
        })


class ReservationViewSet(viewsets.ModelViewSet):
    """Enhanced ReservationViewSet with approval workflow and proper permissions"""
    queryset = Reservation.objects.select_related('device', 'user', 'approved_by').prefetch_related(
        'device__category', 'device__location'
    )
    serializer_class = ReservationSerializer
    permission_classes = [ReservationPermission]
    filterset_fields = ['status', 'priority', 'device', 'device__category']
    search_fields = ['purpose', 'notes', 'device__name', 'user__username']
    ordering_fields = ['start_time', 'end_time', 'created_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter reservations based on user permissions"""
        queryset = self.queryset
        
        if not self.request.user.is_staff:
            # Regular users can only see their own reservations
            queryset = queryset.filter(user=self.request.user)
        
        # Filter by date range if provided
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            try:
                from datetime import datetime
                start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                queryset = queryset.filter(start_time__gte=start)
            except ValueError:
                pass
        
        if end_date:
            try:
                from datetime import datetime
                end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                queryset = queryset.filter(end_time__lte=end)
            except ValueError:
                pass
        
        return queryset

    def perform_create(self, serializer):
        """Create reservation with notifications and activity tracking"""
        # If device requires venue and 'venue' was provided in serializer.validated_data,
        # create an EnhancedReservation with that venue; otherwise create normal reservation
        validated = getattr(serializer, 'validated_data', {})
        reservation = serializer.save(user=self.request.user)
        
        # Create corresponding EnhancedReservation
        from .models import EnhancedReservation, Venue
        venue_obj = None
        venue_id = validated.get('venue')
        if venue_id:
            try:
                venue_obj = Venue.objects.get(id=venue_id)
            except Exception:
                venue_obj = None
        # Determine initial workflow/status based on auto-approve setting
        auto_enabled = SystemConfig.get_config().auto_approve_enabled
        initial_workflow = 'approved' if auto_enabled else 'pending_approval'
        enhanced_reservation = EnhancedReservation.objects.create(
            reservation=reservation,
            workflow_status=initial_workflow,
            venue=venue_obj
        )

        # If auto-approval is enabled, immediately mark reservation approved
        if auto_enabled and reservation.status == 'pending':
            reservation.status = 'approved'
            reservation.approved_by = self.request.user if self.request.user.is_staff else None
            reservation.approved_at = timezone.now()
            reservation.save(update_fields=['status', 'approved_by', 'approved_at'])
            # Update device status according to current and upcoming reservations
            self._recalculate_device_status(reservation.device)
        
        # Create notification for user
        NotificationService.create_notification(
            user=self.request.user,
            notification_type='reservation_approved' if auto_enabled else 'pending_approval',
            title='Reservation Created' if not auto_enabled else 'Reservation Approved',
            message=(
                f'Your reservation for {reservation.device.name} has been approved automatically.'
                if auto_enabled else
                f'Your reservation for {reservation.device.name} has been created and is pending approval.'
            ),
            related_reservation=reservation,
            related_device=reservation.device,
            send_email=True
        )
        
        # Track reservation creation activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='reservation_create',
            description=f'Created reservation for {reservation.device.name}',
            ip_address=self.get_client_ip(self.request),
            user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
            details={
                'device_id': str(reservation.device.id),
                'reservation_id': str(reservation.id),
                'start_time': reservation.start_time.isoformat(),
                'end_time': reservation.end_time.isoformat()
            },
            related_device=reservation.device,
            related_reservation=reservation
        )

    def _recalculate_device_status(self, device):
        """Set device.status based on approved reservations relative to now."""
        from .device_utils import recalculate_device_status
        recalculate_device_status(device)

    @action(detail=True, methods=['post'], permission_classes=[CanApproveReservations])
    def approve(self, request, pk=None):
        """Approve a reservation (staff only)"""
        reservation = self.get_object()
        
        if reservation.status != 'pending':
            return Response(
                {'error': f'Cannot approve reservation with status: {reservation.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update reservation status
        reservation.status = 'approved'
        reservation.approved_by = request.user
        reservation.approved_at = timezone.now()
        reservation.save()
        # Update device status
        self._recalculate_device_status(reservation.device)
        
        # Create notification for user (with email delivery)
        NotificationService.create_notification(
            user=reservation.user,
            notification_type='reservation_approved',
            title='Reservation Approved',
            message=f'Your reservation for {reservation.device.name} has been approved.',
            related_reservation=reservation,
            related_device=reservation.device,
            send_email=False
        )
        # Send decision email using dedicated template
        try:
            from .notification_service import NotificationService as NS
            enhanced_res = EnhancedReservation.objects.filter(reservation=reservation).first()
            if enhanced_res:
                NS.send_approval_email_notification(
                    enhanced_reservation=enhanced_res,
                    decision='approved',
                    actor_user=request.user,
                    notes=None
                )
            else:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"No EnhancedReservation found for reservation {reservation.id}, email not sent")
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send approval email: {str(e)}", exc_info=True)
        
        # Track approval activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Approved reservation for {reservation.device.name}',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={
                'action': 'approve_reservation',
                'reservation_id': str(reservation.id),
                'reservation_user': reservation.user.username
            },
            related_reservation=reservation
        )
        
        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[CanApproveReservations])
    def reject(self, request, pk=None):
        """Reject a reservation (staff only)"""
        reservation = self.get_object()
        
        if reservation.status != 'pending':
            return Response(
                {'error': f'Cannot reject reservation with status: {reservation.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ReservationApprovalSerializer(data=request.data)
        if serializer.is_valid():
            reservation.status = 'rejected'
            reservation.approved_by = request.user
            reservation.approved_at = timezone.now()
            reservation.rejection_reason = serializer.validated_data.get('rejection_reason', '')
            reservation.save()
            # Update device status
            self._recalculate_device_status(reservation.device)
            
            # Create notification for user (with email delivery)
            NotificationService.create_notification(
                user=reservation.user,
                notification_type='reservation_rejected',
                title='Reservation Rejected',
                message=f'Your reservation for {reservation.device.name} has been rejected. Reason: {reservation.rejection_reason}',
                related_reservation=reservation,
                related_device=reservation.device,
                send_email=False
            )
            # Send decision email using dedicated template
            try:
                from .notification_service import NotificationService as NS
                enhanced_res = EnhancedReservation.objects.filter(reservation=reservation).first()
                if enhanced_res:
                    NS.send_approval_email_notification(
                        enhanced_reservation=enhanced_res,
                        decision='rejected',
                        actor_user=request.user,
                        notes=reservation.rejection_reason
                    )
                else:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(f"No EnhancedReservation found for reservation {reservation.id}, email not sent")
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to send rejection email: {str(e)}", exc_info=True)
            
            # Track rejection activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Rejected reservation for {reservation.device.name}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': 'reject_reservation',
                    'reservation_id': str(reservation.id),
                    'reservation_user': reservation.user.username,
                    'rejection_reason': reservation.rejection_reason
                },
                related_reservation=reservation
            )
            
            serializer = self.get_serializer(reservation)
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a reservation"""
        reservation = self.get_object()
        
        # Check if user can cancel this reservation
        if not reservation.can_be_cancelled():
            return Response(
                {'error': 'This reservation cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        if reservation.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You can only cancel your own reservations'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        reservation.status = 'cancelled'
        reservation.save()
        # Update device status
        self._recalculate_device_status(reservation.device)
        
        # Create notification without sending duplicate emails
        NotificationService.create_notification(
            user=reservation.user,
            notification_type='reservation_cancelled',
            title='Reservation Cancelled',
            message=f'Your reservation for {reservation.device.name} has been cancelled.',
            related_reservation=reservation,
            related_device=reservation.device,
            send_email=False
        )
        
        enhanced_reservation = EnhancedReservation.objects.filter(reservation=reservation).first()
        
        # Send cancellation email
        try:
            if enhanced_reservation:
                NotificationService.send_cancellation_email_notification(
                    enhanced_reservation=enhanced_reservation,
                    cancelled_by=request.user,
                    is_self_cancel=reservation.user == request.user
                )
            else:
                from .email_service import EmailService
                from django.conf import settings
                EmailService.send_email(
                    subject='Reservation Cancelled - Cardiff University Equipment Portal',
                    template_name='reservation_cancelled',
                    context={
                        'user': reservation.user,
                        'reservation': reservation,
                        'device': reservation.device,
                        'site_name': 'Cardiff University Equipment Portal',
                        'site_url': settings.FRONTEND_URL,
                    },
                    recipient_email=reservation.user.email
                )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send cancellation email: {str(e)}", exc_info=True)
        
        # Track cancellation activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='reservation_cancel',
            description=f'Cancelled reservation for {reservation.device.name}',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={
                'reservation_id': str(reservation.id),
                'cancelled_by': 'user' if reservation.user == request.user else 'admin'
            },
            related_reservation=reservation
        )
        
        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], permission_classes=[CanApproveReservations])
    def batch_action(self, request):
        """Perform batch actions on reservations (staff only)"""
        serializer = BatchReservationSerializer(data=request.data)
        
        if serializer.is_valid():
            reservation_ids = serializer.validated_data['reservation_ids']
            action = serializer.validated_data['action']
            rejection_reason = serializer.validated_data.get('rejection_reason', '')
            
            reservations = Reservation.objects.filter(id__in=reservation_ids)
            updated_reservations = []
            
            for reservation in reservations:
                if action == 'approve' and reservation.status == 'pending':
                    reservation.status = 'approved'
                    reservation.approved_by = request.user
                    reservation.approved_at = timezone.now()
                    reservation.save()
                    self._recalculate_device_status(reservation.device)
                    
                    # Create notification
                    NotificationService.create_notification(
                        user=reservation.user,
                        notification_type='reservation_approved',
                        title='Reservation Approved',
                        message=f'Your reservation for {reservation.device.name} has been approved.',
                        related_reservation=reservation,
                        related_device=reservation.device
                    )
                    
                elif action == 'reject' and reservation.status == 'pending':
                    reservation.status = 'rejected'
                    reservation.approved_by = request.user
                    reservation.approved_at = timezone.now()
                    reservation.rejection_reason = rejection_reason
                    reservation.save()
                    self._recalculate_device_status(reservation.device)
                    
                    # Create notification
                    NotificationService.create_notification(
                        user=reservation.user,
                        notification_type='reservation_rejected',
                        title='Reservation Rejected',
                        message=f'Your reservation for {reservation.device.name} has been rejected. Reason: {rejection_reason}',
                        related_reservation=reservation,
                        related_device=reservation.device
                    )
                    
                elif action == 'cancel' and reservation.can_be_cancelled():
                    reservation.status = 'cancelled'
                    reservation.save()
                    self._recalculate_device_status(reservation.device)
                    
                    # Create notification
                    NotificationService.create_notification(
                        user=reservation.user,
                        notification_type='reservation_cancelled',
                        title='Reservation Cancelled',
                        message=f'Your reservation for {reservation.device.name} has been cancelled.',
                        related_reservation=reservation,
                        related_device=reservation.device
                    )
                    
                    # Send cancellation email
                    try:
                        from .email_service import EmailService
                        from django.conf import settings
                        EmailService.send_email(
                            subject='Reservation Cancelled - Cardiff University Equipment Portal',
                            template_name='reservation_cancelled',
                            context={
                                'user': reservation.user,
                                'reservation': reservation,
                                'device': reservation.device,
                                'site_name': 'Cardiff University Equipment Portal',
                                'site_url': settings.FRONTEND_URL,
                            },
                            recipient_email=reservation.user.email
                        )
                    except Exception as e:
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.error(f"Failed to send cancellation email: {str(e)}", exc_info=True)
                
                updated_reservations.append(reservation)
            
            # Track batch action activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Performed batch {action} on {len(updated_reservations)} reservations',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': f'batch_{action}',
                    'reservation_count': len(updated_reservations),
                    'reservation_ids': [str(r.id) for r in updated_reservations]
                }
            )
            
            return Response({
                'message': f'Successfully performed {action} on {len(updated_reservations)} reservations',
                'updated_count': len(updated_reservations)
            })
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def check_conflicts(self, request):
        """Check for time conflicts before creating a reservation"""
        device_id = request.data.get('device_id')
        venue_id = request.data.get('venue_id')  # Optional
        start_time = request.data.get('start_time')
        end_time = request.data.get('end_time')
        exclude_reservation_id = request.data.get('exclude_reservation_id')  # For updates
        
        # Validate required parameters
        if not device_id or not start_time or not end_time:
            return Response(
                {'error': 'device_id, start_time, and end_time are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from datetime import datetime
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        except ValueError:
            return Response(
                {'error': 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check comprehensive conflicts
        conflict_result = TimeConflictDetector.check_comprehensive_conflicts(
            device_id=device_id,
            venue_id=venue_id,
            start_time=start_dt,
            end_time=end_dt,
            exclude_reservation_id=exclude_reservation_id
        )
        
        return Response(conflict_result)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def real_time_status(self, request):
        """Get real-time conflict status for devices and venues"""
        device_id = request.query_params.get('device_id')
        venue_id = request.query_params.get('venue_id')
        
        if not device_id:
            return Response(
                {'error': 'device_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get real-time status
        real_time_status = RealTimeConflictChecker.check_live_conflicts(
            device_id=device_id,
            venue_id=venue_id
        )
        
        return Response(real_time_status)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def find_alternatives(self, request):
        """Find alternative time slots or devices when conflicts exist"""
        device_id = request.data.get('device_id')
        start_time = request.data.get('start_time')
        end_time = request.data.get('end_time')
        date = request.data.get('date')  # Optional, defaults to start_time date
        
        if not device_id or not start_time or not end_time:
            return Response(
                {'error': 'device_id, start_time, and end_time are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from datetime import datetime
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            
            if date:
                search_date = datetime.fromisoformat(date).date()
            else:
                search_date = start_dt.date()
        except ValueError:
            return Response(
                {'error': 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            device = Device.objects.get(id=device_id)
        except Device.DoesNotExist:
            return Response(
                {'error': 'Device not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Find available time slots for the device
        available_slots = TimeConflictDetector._find_available_time_slots(
            device, search_date, start_dt, end_dt
        )
        
        # Find alternative devices
        alternative_devices = TimeConflictDetector._find_alternative_devices(
            device, start_dt, end_dt
        )
        
        # Format alternative devices data
        alternatives_data = []
        for alt_device in alternative_devices[:5]:  # Limit to 5 alternatives
            alternatives_data.append({
                'id': str(alt_device.id),
                'name': alt_device.name,
                'category': alt_device.category.name,
                'location': alt_device.location.name,
                'description': alt_device.description,
                'image': alt_device.image.url if alt_device.image else None,
                'specifications': alt_device.specifications
            })
        
        return Response({
            'original_device': {
                'id': str(device.id),
                'name': device.name,
                'category': device.category.name,
                'location': device.location.name
            },
            'requested_time': {
                'start_time': start_dt,
                'end_time': end_dt,
                'duration_minutes': int((end_dt - start_dt).total_seconds() / 60)
            },
            'available_time_slots': [
                {
                    'start_time': slot['start'],
                    'end_time': slot['end'],
                    'duration_minutes': int(slot['duration'].total_seconds() / 60),
                    'is_exact_match': slot['duration'] >= (end_dt - start_dt)
                }
                for slot in available_slots
            ],
            'alternative_devices': alternatives_data,
            'search_date': search_date,
            'total_alternatives_found': len(alternative_devices)
        })

    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class FeedbackViewSet(viewsets.ModelViewSet):
    """Enhanced FeedbackViewSet with comprehensive feedback management"""
    queryset = Feedback.objects.select_related(
        'user', 'device', 'device__category', 'device__location', 'responded_by'
    ).prefetch_related('notifications')
    serializer_class = FeedbackSerializer
    permission_classes = [FeedbackPermission]
    filterset_fields = ['feedback_type', 'is_read', 'device', 'device__category']
    search_fields = ['subject', 'message', 'response', 'user__username', 'user__email']
    ordering_fields = ['created_at', 'updated_at', 'is_read', 'read_at', 'responded_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter feedback based on user permissions with advanced filtering"""
        queryset = self.queryset
        
        # Staff can see all feedback
        if self.request.user.is_staff:
            # Add query parameters for staff filtering
            user_id = self.request.query_params.get('user_id')
            if user_id:
                queryset = queryset.filter(user_id=user_id)
            
            date_from = self.request.query_params.get('date_from')
            if date_from:
                queryset = queryset.filter(created_at__date__gte=date_from)
            
            date_to = self.request.query_params.get('date_to')
            if date_to:
                queryset = queryset.filter(created_at__date__lte=date_to)
            
            unresponded = self.request.query_params.get('unresponded')
            if unresponded == 'true':
                queryset = queryset.filter(response='', responded_by__isnull=True)
            
            return queryset
        
        # Regular users can only see their own feedback
        return queryset.filter(user=self.request.user)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return CreateFeedbackSerializer
        elif self.action == 'respond':
            return FeedbackResponseSerializer
        elif self.action in ['batch_operations']:
            return BatchFeedbackSerializer
        return FeedbackSerializer
    
    def perform_create(self, serializer):
        """Create feedback with comprehensive tracking and notifications"""
        feedback = serializer.save(user=self.request.user)
        
        # Track feedback submission activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='feedback_submit',
            description=f'Submitted feedback: {feedback.subject}',
            ip_address=self.get_client_ip(self.request),
            user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
            details={
                'feedback_id': str(feedback.id),
                'feedback_type': feedback.feedback_type,
                'device_id': str(feedback.device.id) if feedback.device else None
            },
            related_feedback=feedback,
            related_device=feedback.device
        )
        
        # Create notification for staff for equipment issues and technical support
        if feedback.feedback_type in ['equipment_issue', 'technical_support']:
            # Notify all staff members
            from django.contrib.auth import get_user_model
            User = get_user_model()
            staff_users = User.objects.filter(is_staff=True, is_active=True)
            
            for staff_user in staff_users:
                Notification.objects.create(
                    user=staff_user,
                    notification_type='system_announcement',
                    priority='normal',
                    title=f'New Feedback: {feedback.get_feedback_type_display()}',
                    message=f'New feedback from {feedback.user.get_display_name()}: {feedback.subject}',
                    related_feedback=feedback,
                    related_device=feedback.device
                )
    
    def perform_update(self, serializer):
        """Update feedback with tracking"""
        old_feedback = self.get_object()
        old_read_status = old_feedback.is_read
        
        feedback = serializer.save()
        
        # Track changes
        changes = []
        if old_read_status != feedback.is_read:
            status_text = "read" if feedback.is_read else "unread"
            changes.append(f'marked as {status_text}')
        
        if changes:
            UserActivity.objects.create(
                user=self.request.user,
                activity_type='feedback_update' if not self.request.user.is_staff else 'admin_action',
                description=f'Updated feedback: {feedback.subject} ({", ".join(changes)})',
                ip_address=self.get_client_ip(self.request),
                user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'feedback_id': str(feedback.id),
                    'changes': changes,
                    'old_status': old_status,
                    'new_status': feedback.status
                },
                related_feedback=feedback
            )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def respond(self, request, pk=None):
        """Enhanced respond to feedback with email notifications"""
        feedback = self.get_object()
        serializer = FeedbackResponseSerializer(feedback, data=request.data, partial=True)
        
        if serializer.is_valid():
            # Save the response
            feedback = serializer.save(
                responded_by=request.user,
                responded_at=timezone.now()
            )
            
            # Create notification for user
            Notification.objects.create(
                user=feedback.user,
                notification_type='feedback_response',
                priority='normal',
                title='Feedback Response Received',
                message=f'You have received a response to your feedback: {feedback.subject}',
                related_feedback=feedback
            )
            
            # Track response activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Responded to feedback: {feedback.subject}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': 'respond_to_feedback',
                    'feedback_id': str(feedback.id),
                    'feedback_user': feedback.user.username,
                    'response_length': len(feedback.response)
                },
                related_feedback=feedback
            )
            
            # Send email notification
            self.send_feedback_response_email(feedback)
            
            # Return updated feedback
            response_serializer = self.get_serializer(feedback)
            return Response(response_serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def mark_read(self, request, pk=None):
        """Mark feedback as read"""
        feedback = self.get_object()
        
        if not feedback.is_read:
            feedback.mark_as_read(request.user)
            
            # Track activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Marked feedback as read: {feedback.subject}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': 'mark_feedback_read',
                    'feedback_id': str(feedback.id),
                    'feedback_user': feedback.user.username
                },
                related_feedback=feedback
            )
        
        serializer = self.get_serializer(feedback)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def mark_unread(self, request, pk=None):
        """Mark feedback as unread"""
        feedback = self.get_object()
        
        if feedback.is_read:
            feedback.mark_as_unread()
            
            # Track activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Marked feedback as unread: {feedback.subject}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': 'mark_feedback_unread',
                    'feedback_id': str(feedback.id),
                    'feedback_user': feedback.user.username
                },
                related_feedback=feedback
            )
        
        serializer = self.get_serializer(feedback)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread feedback"""
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        count = Feedback.objects.filter(is_read=False).count()
        return Response({'unread_count': count})
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def analytics(self, request):
        """Get feedback analytics and reporting data"""
        from django.db.models import Count, Avg, Q
        from datetime import datetime, timedelta
        
        # Get date range from query params
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        queryset = Feedback.objects.filter(created_at__gte=start_date)
        
        # Basic counts
        total_feedback = queryset.count()
        
        # Feedback by type
        feedback_by_type = dict(
            queryset.values('feedback_type')
            .annotate(count=Count('id'))
            .values_list('feedback_type', 'count')
        )
        
        # Feedback by read status
        unread_feedback = queryset.filter(is_read=False).count()
        read_feedback = queryset.filter(is_read=True).count()
        
        # Average response time (in hours)
        responded_feedback = queryset.filter(
            responded_at__isnull=False,
            created_at__isnull=False
        )
        
        response_times = []
        for feedback in responded_feedback:
            if feedback.responded_at and feedback.created_at:
                diff = feedback.responded_at - feedback.created_at
                response_times.append(diff.total_seconds() / 3600)
        
        response_time_avg = sum(response_times) / len(response_times) if response_times else 0
        
        # Response rate
        responded_count = queryset.filter(response__isnull=False).exclude(response='').count()
        response_rate = (responded_count / total_feedback * 100) if total_feedback > 0 else 0
        
        # Trending issues (most common feedback types)
        trending_issues = list(
            queryset.values('feedback_type', 'device__category__name')
            .annotate(count=Count('id'))
            .order_by('-count')[:10]
        )
        
        # Monthly stats for the last 12 months
        monthly_stats = []
        for i in range(12):
            month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
            month_end = month_start + timedelta(days=30)
            
            month_feedback = Feedback.objects.filter(
                created_at__gte=month_start,
                created_at__lt=month_end
            )
            
            monthly_stats.append({
                'month': month_start.strftime('%Y-%m'),
                'total': month_feedback.count(),
                'responded': month_feedback.filter(response__isnull=False).exclude(response='').count(),
                'avg_response_time': self.calculate_avg_response_time(month_feedback)
            })
        
        # Device feedback stats
        device_feedback_stats = list(
            queryset.filter(device__isnull=False)
            .values('device__name', 'device__category__name')
            .annotate(
                total_feedback=Count('id'),
                issues=Count('id', filter=Q(feedback_type='equipment_issue')),
                unread_count=Count('id', filter=Q(is_read=False))
            )
            .order_by('-total_feedback')[:20]
        )
        
        analytics_data = {
            'total_feedback': total_feedback,
            'feedback_by_type': feedback_by_type,
            'unread_feedback': unread_feedback,
            'read_feedback': read_feedback,
            'response_time_avg': round(response_time_avg, 2),
            'response_rate': round(response_rate, 2),
            'trending_issues': trending_issues,
            'monthly_stats': monthly_stats,
            'device_feedback_stats': device_feedback_stats
        }
        
        serializer = FeedbackAnalyticsSerializer(analytics_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def batch_operations(self, request):
        """Perform batch operations on multiple feedback items"""
        serializer = BatchFeedbackSerializer(data=request.data)
        
        if serializer.is_valid():
            feedback_ids = serializer.validated_data['feedback_ids']
            action = serializer.validated_data['action']
            response_text = serializer.validated_data.get('response', '')
            
            feedback_items = Feedback.objects.filter(id__in=feedback_ids)
            updated_count = 0
            
            for feedback in feedback_items:
                if action == 'mark_read':
                    if not feedback.is_read:
                        feedback.mark_as_read(request.user)
                        updated_count += 1
                elif action == 'mark_unread':
                    if feedback.is_read:
                        feedback.mark_as_unread()
                        updated_count += 1
                elif action == 'respond':
                    if response_text:
                        feedback.response = response_text
                        feedback.responded_by = request.user
                        feedback.responded_at = timezone.now()
                        feedback.save()
                        updated_count += 1
                        
                        # Create notification for user
                        Notification.objects.create(
                            user=feedback.user,
                            notification_type='feedback_response',
                            title='Feedback Response Received',
                            message=f'You have received a response to your feedback: {feedback.subject}',
                            related_feedback=feedback
                        )
                        
                        # Send email notification
                        self.send_feedback_response_email(feedback)
            
            # Track batch operation
            UserActivity.objects.create(
                user=request.user,
                activity_type='admin_action',
                description=f'Batch {action} on {updated_count} feedback items',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'action': f'batch_{action}',
                    'feedback_count': updated_count,
                    'feedback_ids': [str(fid) for fid in feedback_ids]
                }
            )
            
            return Response({
                'message': f'Successfully {action}d {updated_count} feedback items',
                'updated_count': updated_count
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get feedback categories and their counts"""
        from django.db.models import Count
        
        queryset = self.get_queryset()
        
        categories = []
        for choice in Feedback.TYPE_CHOICES:
            type_code, type_name = choice
            count = queryset.filter(feedback_type=type_code).count()
            categories.append({
                'code': type_code,
                'name': type_name,
                'count': count
            })
        
        return Response(categories)
    
    @action(detail=False, methods=['get'])
    def my_stats(self, request):
        """Get current user's feedback statistics"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=401)
        
        user_feedback = Feedback.objects.filter(user=request.user)
        
        stats = {
            'total_feedback': user_feedback.count(),
            'open_feedback': user_feedback.filter(status='open').count(),
            'resolved_feedback': user_feedback.filter(status='resolved').count(),
            'response_rate': 0,
            'avg_response_time_hours': 0,
            'feedback_by_type': dict(
                user_feedback.values('feedback_type')
                .annotate(count=Count('id'))
                .values_list('feedback_type', 'count')
            )
        }
        
        # Calculate response rate
        responded_count = user_feedback.filter(response__isnull=False).exclude(response='').count()
        if stats['total_feedback'] > 0:
            stats['response_rate'] = round((responded_count / stats['total_feedback']) * 100, 1)
        
        # Calculate average response time
        response_times = []
        for feedback in user_feedback.filter(responded_at__isnull=False):
            if feedback.responded_at and feedback.created_at:
                diff = feedback.responded_at - feedback.created_at
                response_times.append(diff.total_seconds() / 3600)
        
        if response_times:
            stats['avg_response_time_hours'] = round(sum(response_times) / len(response_times), 1)
        
        return Response(stats)
    
    def calculate_avg_response_time(self, queryset):
        """Calculate average response time for a queryset"""
        response_times = []
        for feedback in queryset.filter(responded_at__isnull=False):
            if feedback.responded_at and feedback.created_at:
                diff = feedback.responded_at - feedback.created_at
                response_times.append(diff.total_seconds() / 3600)
        
        return round(sum(response_times) / len(response_times), 2) if response_times else 0
    
    def send_feedback_response_email(self, feedback):
        """Send email notification for feedback response"""
        if not feedback.user.email_notifications or not feedback.user.email:
            return
        
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            
            subject = f'Response to Your Feedback: {feedback.subject}'
            message = f"""
Dear {feedback.user.get_display_name()},

You have received a response to your feedback submission.

Original Feedback: {feedback.subject}
Submitted: {feedback.created_at.strftime('%Y-%m-%d %H:%M')}
Status: {feedback.get_status_display()}

Response from {feedback.responded_by.get_display_name()}:
{feedback.response}

You can view the full conversation by logging into the Robot Warehouse Management System.

Best regards,
Cardiff University Robot Warehouse Team
            """
            
            # 使用邮件队列异步发送
            try:
                from .email_queue import send_email_async
                send_email_async(
                    subject=subject,
                    message=message,
                    recipient_email=feedback.user.email,
                    priority=5
                )
            except ImportError:
                # 降级到同步发送
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@cardiff.ac.uk'),
                    recipient_list=[feedback.user.email],
                    fail_silently=True
                )
            
        except Exception as e:
            # Log the error but don't fail the request
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Failed to send feedback response email: {str(e)}')
    
    def send_equipment_issue_email(self, feedback):
        """Send email notification for equipment issues"""
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            from django.contrib.auth import get_user_model
            
            User = get_user_model()
            staff_emails = list(
                User.objects.filter(is_staff=True, is_active=True, email__isnull=False)
                .exclude(email='')
                .values_list('email', flat=True)
            )
            
            if not staff_emails:
                return
            
            subject = f'Equipment Issue: {feedback.get_feedback_type_display()} - {feedback.subject}'
            message = f"""
EQUIPMENT ISSUE ALERT

A new equipment issue has been reported that may require attention.

Details:
- Type: {feedback.get_feedback_type_display()}
- Subject: {feedback.subject}
- Submitted by: {feedback.user.get_display_name()} ({feedback.user.email})
- Device: {feedback.device.name if feedback.device else 'N/A'}
- Submitted: {feedback.created_at.strftime('%Y-%m-%d %H:%M')}

Message:
{feedback.message}

Please log into the admin system to respond to this feedback.

Cardiff University Robot Warehouse Management System
            """
            
            # 使用邮件队列异步发送（高优先级）
            try:
                from .email_queue import send_email_async
                for email in staff_emails:
                    send_email_async(
                        subject=subject,
                        message=message,
                        recipient_email=email,
                        priority=3  # 设备问题是高优先级
                    )
            except ImportError:
                # 降级到同步发送
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@cardiff.ac.uk'),
                    recipient_list=staff_emails,
                    fail_silently=True
                )
            
        except Exception as e:
            # Log the error but don't fail the request
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Failed to send urgent feedback email: {str(e)}')
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip


class NotificationViewSet(viewsets.ModelViewSet):
    """Comprehensive NotificationViewSet with advanced features"""
    queryset = Notification.objects.select_related(
        'user', 'related_device', 'related_device__category', 
        'related_reservation', 'related_reservation__device',
        'related_feedback', 'related_feedback__device'
    )
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['notification_type', 'priority', 'is_read']
    search_fields = ['title', 'message']
    ordering_fields = ['created_at', 'priority', 'is_read']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter notifications for current user with advanced filtering"""
        queryset = self.queryset.filter(user=self.request.user)
        
        # Filter out expired notifications unless explicitly requested
        include_expired = self.request.query_params.get('include_expired', 'false').lower() == 'true'
        if not include_expired:
            queryset = queryset.filter(
                Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
            )
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            try:
                from datetime import datetime
                start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                queryset = queryset.filter(created_at__gte=start)
            except ValueError:
                pass
        
        if end_date:
            try:
                from datetime import datetime
                end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                queryset = queryset.filter(created_at__lte=end)
            except ValueError:
                pass
        
        return queryset

    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return CreateNotificationSerializer
        elif self.action == 'preferences':
            return NotificationPreferencesSerializer
        elif self.action == 'bulk_action':
            return BulkNotificationActionSerializer
        elif self.action == 'analytics':
            return NotificationAnalyticsSerializer
        return NotificationSerializer

    def create(self, request, *args, **kwargs):
        """Create notifications (admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Only staff members can create notifications'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        notifications = serializer.save()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Created {len(notifications)} notifications',
            details={
                'notification_type': request.data.get('notification_type'),
                'title': request.data.get('title'),
                'recipient_count': len(notifications)
            }
        )
        
        return Response({
            'message': f'Created {len(notifications)} notifications',
            'count': len(notifications)
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark notification as read"""
        notification = self.get_object()
        notification.mark_as_read()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='api_access',
            description='Marked notification as read',
            details={'notification_id': str(notification.id)}
        )
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_unread(self, request, pk=None):
        """Mark notification as unread"""
        notification = self.get_object()
        notification.is_read = False
        notification.read_at = None
        notification.save(update_fields=['is_read', 'read_at'])
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read"""
        notifications = self.get_queryset().filter(is_read=False)
        count = notifications.count()
        
        for notification in notifications:
            notification.mark_as_read()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='api_access',
            description=f'Marked {count} notifications as read'
        )
        
        return Response({
            'message': f'Marked {count} notifications as read',
            'count': count
        })

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'unread_count': count})

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get notification summary statistics"""
        queryset = self.get_queryset()
        
        total = queryset.count()
        unread = queryset.filter(is_read=False).count()
        read = total - unread
        
        # Count by type
        type_counts = {}
        for choice in Notification.TYPE_CHOICES:
            type_key = choice[0]
            type_counts[type_key] = queryset.filter(notification_type=type_key).count()
        
        # Count by priority
        priority_counts = {}
        for choice in Notification.PRIORITY_CHOICES:
            priority_key = choice[0]
            priority_counts[priority_key] = queryset.filter(priority=priority_key).count()
        
        # Recent notifications (last 7 days)
        from datetime import timedelta
        seven_days_ago = timezone.now() - timedelta(days=7)
        recent_count = queryset.filter(created_at__gte=seven_days_ago).count()
        
        return Response({
            'total_notifications': total,
            'unread_notifications': unread,
            'read_notifications': read,
            'notifications_by_type': type_counts,
            'notifications_by_priority': priority_counts,
            'recent_notifications_7_days': recent_count
        })

    @action(detail=False, methods=['post'])
    def bulk_action(self, request):
        """Perform bulk actions on notifications"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        notification_ids = serializer.validated_data['notification_ids']
        action = serializer.validated_data['action']
        
        notifications = self.get_queryset().filter(id__in=notification_ids)
        count = notifications.count()
        
        if action == 'mark_read':
            for notification in notifications:
                notification.mark_as_read()
            message = f'Marked {count} notifications as read'
        elif action == 'mark_unread':
            notifications.update(is_read=False, read_at=None)
            message = f'Marked {count} notifications as unread'
        elif action == 'delete':
            notifications.delete()
            message = f'Deleted {count} notifications'
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='api_access',
            description=f'Bulk action: {action}',
            details={
                'action': action,
                'notification_count': count,
                'notification_ids': [str(nid) for nid in notification_ids]
            }
        )
        
        return Response({
            'message': message,
            'count': count
        })

    @action(detail=False, methods=['get', 'put'], permission_classes=[permissions.IsAuthenticated])
    def preferences(self, request):
        """Get or update notification preferences"""
        if request.method == 'GET':
            serializer = NotificationPreferencesSerializer(request.user)
            return Response(serializer.data)
        
        elif request.method == 'PUT':
            serializer = NotificationPreferencesSerializer(
                request.user, 
                data=request.data, 
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            # Track activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='profile_update',
                description='Updated notification preferences',
                details=request.data
            )
            
            return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def analytics(self, request):
        """Get comprehensive notification analytics (admin only)"""
        from datetime import timedelta
        from django.db.models import Avg, Count
        
        # Time ranges
        now = timezone.now()
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)
        
        # All notifications (not just current user)
        all_notifications = Notification.objects.all()
        
        # Basic counts
        total_notifications = all_notifications.count()
        unread_notifications = all_notifications.filter(is_read=False).count()
        read_notifications = total_notifications - unread_notifications
        expired_notifications = all_notifications.filter(
            expires_at__isnull=False,
            expires_at__lte=now
        ).count()
        
        # By type
        notifications_by_type = {}
        for choice in Notification.TYPE_CHOICES:
            type_key = choice[0]
            notifications_by_type[type_key] = all_notifications.filter(
                notification_type=type_key
            ).count()
        
        # By priority
        notifications_by_priority = {}
        for choice in Notification.PRIORITY_CHOICES:
            priority_key = choice[0]
            notifications_by_priority[priority_key] = all_notifications.filter(
                priority=priority_key
            ).count()
        
        # Delivery statistics
        total_with_email = all_notifications.exclude(user__email='').count()
        email_sent = all_notifications.filter(email_sent=True).count()
        email_delivery_rate = (email_sent / total_with_email * 100) if total_with_email > 0 else 0
        
        total_with_sms = all_notifications.exclude(user__phone_number='').count()
        sms_sent = all_notifications.filter(sms_sent=True).count()
        sms_delivery_rate = (sms_sent / total_with_sms * 100) if total_with_sms > 0 else 0
        
        # Time-based statistics
        notifications_last_7_days = all_notifications.filter(
            created_at__gte=seven_days_ago
        ).count()
        notifications_last_30_days = all_notifications.filter(
            created_at__gte=thirty_days_ago
        ).count()
        
        # Average read time (for read notifications)
        read_notifications_with_time = all_notifications.filter(
            is_read=True,
            read_at__isnull=False
        )
        
        if read_notifications_with_time.exists():
            total_read_time = sum([
                (notif.read_at - notif.created_at).total_seconds() / 3600
                for notif in read_notifications_with_time
            ])
            average_read_time = total_read_time / read_notifications_with_time.count()
        else:
            average_read_time = 0
        
        # Most active users (by notification count)
        most_active_users = list(
            User.objects.annotate(
                notification_count=Count('notifications')
            ).filter(
                notification_count__gt=0
            ).order_by('-notification_count')[:10].values(
                'id', 'username', 'first_name', 'last_name', 'notification_count'
            )
        )
        
        # Notification volume by day (last 30 days)
        notification_volume_by_day = []
        for i in range(30):
            day = now - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            count = all_notifications.filter(
                created_at__gte=day_start,
                created_at__lt=day_end
            ).count()
            
            notification_volume_by_day.append({
                'date': day_start.date().isoformat(),
                'count': count
            })
        
        # Peak notification hours (24-hour breakdown)
        peak_notification_hours = []
        for hour in range(24):
            count = all_notifications.filter(
                created_at__hour=hour
            ).count()
            
            peak_notification_hours.append({
                'hour': hour,
                'count': count
            })
        
        analytics_data = {
            'total_notifications': total_notifications,
            'unread_notifications': unread_notifications,
            'read_notifications': read_notifications,
            'expired_notifications': expired_notifications,
            'notifications_by_type': notifications_by_type,
            'notifications_by_priority': notifications_by_priority,
            'email_delivery_rate': round(email_delivery_rate, 2),
            'sms_delivery_rate': round(sms_delivery_rate, 2),
            'notifications_last_7_days': notifications_last_7_days,
            'notifications_last_30_days': notifications_last_30_days,
            'average_read_time': round(average_read_time, 2),
            'most_active_users': most_active_users,
            'notification_volume_by_day': notification_volume_by_day,
            'peak_notification_hours': peak_notification_hours
        }
        
        return Response(analytics_data)

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def cleanup_expired(self, request):
        """Clean up expired notifications (admin only)"""
        expired_notifications = Notification.objects.filter(
            expires_at__isnull=False,
            expires_at__lte=timezone.now()
        )
        
        count = expired_notifications.count()
        expired_notifications.delete()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Cleaned up {count} expired notifications'
        )
        
        return Response({
            'message': f'Cleaned up {count} expired notifications',
            'count': count
        })

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def send_system_announcement(self, request):
        """Send system announcement to all users (admin only)"""
        title = request.data.get('title', 'System Announcement')
        message = request.data.get('message', '')
        priority = request.data.get('priority', 'normal')
        expires_at = request.data.get('expires_at')
        
        if not message:
            return Response(
                {'error': 'Message is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse expiration date if provided
        expires_datetime = None
        if expires_at:
            try:
                from datetime import datetime
                expires_datetime = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                if expires_datetime <= timezone.now():
                    return Response(
                        {'error': 'Expiration date must be in the future'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except ValueError:
                return Response(
                    {'error': 'Invalid expiration date format'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Create notifications for all active users
        users = User.objects.filter(is_active=True)
        notifications = []
        
        for user in users:
            notifications.append(Notification(
                user=user,
                notification_type='system_announcement',
                priority=priority,
                title=title,
                message=message,
                expires_at=expires_datetime
            ))
        
        created_notifications = Notification.objects.bulk_create(notifications)
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Sent system announcement to {len(created_notifications)} users',
            details={
                'title': title,
                'priority': priority,
                'recipient_count': len(created_notifications)
            }
        )
        
        return Response({
            'message': f'System announcement sent to {len(created_notifications)} users',
            'count': len(created_notifications)
        }, status=status.HTTP_201_CREATED)


# Enhanced Reservation System ViewSets

class VenueViewSet(viewsets.ModelViewSet):
    """Venue management ViewSet with availability checking"""
    queryset = Venue.objects.select_related('location').prefetch_related('enhanced_reservations')
    serializer_class = VenueSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ['location', 'is_active', 'number']
    search_fields = ['name', 'description']
    ordering_fields = ['number', 'name', 'created_at']
    ordering = ['location', 'number']
    
    def get_queryset(self):
        """Filter venues based on query parameters"""
        queryset = self.queryset
        
        # Filter by location if specified
        location_id = self.request.query_params.get('location_id')
        if location_id:
            queryset = queryset.filter(location_id=location_id)
        
        # Filter by availability if specified
        available_only = self.request.query_params.get('available_only')
        if available_only and available_only.lower() == 'true':
            queryset = queryset.filter(is_active=True)
        
        return queryset
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def check_availability(self, request):
        """Check venue availability for specified time range"""
        serializer = VenueAvailabilitySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        start_time = serializer.validated_data['start_time']
        end_time = serializer.validated_data['end_time']
        location_id = serializer.validated_data.get('location_id')
        
        # Get venues to check
        venues = self.get_queryset()
        if location_id:
            venues = venues.filter(location_id=location_id)
        
        available_venues = []
        for venue in venues:
            if venue.is_available_at_time(start_time, end_time):
                # Check for conflicting reservations
                # Only check approved and pending reservations (exclude completed, cancelled, rejected, no_show)
                conflicting_reservations = venue.enhanced_reservations.filter(
                    reservation__status__in=['approved', 'pending'],
                    reservation__start_time__lt=end_time,
                    reservation__end_time__gt=start_time
                ).count()
                
                if conflicting_reservations < venue.capacity:
                    venue_data = VenueSerializer(venue, context={'request': request}).data
                    venue_data['available_capacity'] = venue.capacity - conflicting_reservations
                    available_venues.append(venue_data)
        
        return Response({
            'available_venues': available_venues,
            'query_time_range': {
                'start_time': start_time,
                'end_time': end_time
            },
            'total_available': len(available_venues)
        })
    
    @action(detail=True, methods=['get'])
    def current_reservations(self, request, pk=None):
        """Get current reservations for a venue"""
        venue = self.get_object()
        current_reservations = venue.get_current_reservations()
        
        reservations_data = []
        for enhanced_res in current_reservations:
            reservations_data.append({
                'id': enhanced_res.id,
                'user_name': enhanced_res.reservation.user.get_display_name(),
                'device_name': enhanced_res.reservation.device.name,
                'start_time': enhanced_res.reservation.start_time,
                'end_time': enhanced_res.reservation.end_time,
                'purpose': enhanced_res.reservation.purpose,
                'workflow_status': enhanced_res.workflow_status
            })
        
        return Response({
            'venue': VenueSerializer(venue, context={'request': request}).data,
            'current_reservations': reservations_data,
            'usage_percentage': venue.get_usage_percentage()
        })
    
    @action(detail=False, methods=['get'])
    def usage_statistics(self, request):
        """Get venue usage statistics"""
        venues = self.get_queryset()
        
        statistics = []
        for venue in venues:
            current_usage = venue.get_current_reservations().count()
            usage_percentage = venue.get_usage_percentage()
            
            # Get today's reservations
            today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = today_start + timezone.timedelta(days=1)
            
            today_reservations = venue.enhanced_reservations.filter(
                reservation__start_time__gte=today_start,
                reservation__start_time__lt=today_end,
                reservation__status='approved'
            ).count()
            
            statistics.append({
                'venue': VenueSerializer(venue, context={'request': request}).data,
                'current_usage': current_usage,
                'usage_percentage': usage_percentage,
                'today_reservations': today_reservations,
                'is_available': current_usage < venue.capacity
            })
        
        return Response({
            'venue_statistics': statistics,
            'total_venues': len(statistics),
            'active_venues': len([s for s in statistics if s['venue']['is_active']])
        })


class EnhancedReservationViewSet(viewsets.ModelViewSet):
    """Enhanced reservation management with workflow support"""
    queryset = EnhancedReservation.objects.select_related(
        'reservation__device', 'reservation__user', 'venue__location', 'approved_by'
    ).prefetch_related('reservation__notifications')
    serializer_class = EnhancedReservationSerializer
    permission_classes = [ReservationPermission]
    filterset_fields = ['workflow_status', 'venue', 'created_within_24h']
    search_fields = ['reservation__device__name', 'reservation__user__username', 'reservation__purpose']
    ordering_fields = ['created_at', 'reservation__start_time', 'workflow_status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter reservations based on user permissions"""
        user = self.request.user
        queryset = self.queryset
        
        # Explicit user filter param support
        user_param = self.request.query_params.get('user')
        if user_param == 'current':
            queryset = queryset.filter(reservation__user=user)
        elif not user.is_staff:
            # Regular users can only see their own reservations
            queryset = queryset.filter(reservation__user=user)
        
        # Filter by status if specified
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(reservation__status=status_filter)
        
        # Filter by time range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            try:
                start_datetime = timezone.datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                queryset = queryset.filter(reservation__start_time__gte=start_datetime)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_datetime = timezone.datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                queryset = queryset.filter(reservation__end_time__lte=end_datetime)
            except ValueError:
                pass
        
        return queryset
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return CreateEnhancedReservationSerializer
        return EnhancedReservationSerializer
    
    def perform_create(self, serializer):
        """Create enhanced reservation with activity tracking"""
        enhanced_reservation = serializer.save()
        
        # Track user activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='reservation_create',
            description=f'Created enhanced reservation for {enhanced_reservation.reservation.device.name}',
            related_reservation=enhanced_reservation.reservation,
            related_device=enhanced_reservation.reservation.device,
            details={
                'venue_id': str(enhanced_reservation.venue.id) if enhanced_reservation.venue else None,
                'workflow_status': enhanced_reservation.workflow_status,
                'created_within_24h': enhanced_reservation.created_within_24h
            }
        )
        
        # Send notification if needed
        if enhanced_reservation.workflow_status == 'pending_approval':
            # Notify user that their reservation is pending approval
            NotificationService.create_enhanced_reservation_notification(
                enhanced_reservation=enhanced_reservation,
                notification_type='pending_approval'
            )
            
            # Notify administrators about new approval request
            NotificationService.notify_admin_new_approval_request(enhanced_reservation)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def update_workflow_status(self, request, pk=None):
        """Update workflow status with validation"""
        enhanced_reservation = self.get_object()
        
        # Check permissions
        if not request.user.is_staff and enhanced_reservation.reservation.user != request.user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = WorkflowUpdateSerializer(
            data=request.data,
            context={'enhanced_reservation': enhanced_reservation}
        )
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        new_status = serializer.validated_data['new_status']
        notes = serializer.validated_data.get('notes', '')
        
        # Check for time conflicts when submitting for approval
        if new_status == 'pending_approval':
            reservation = enhanced_reservation.reservation
            
            # Check device conflicts
            device_conflicts = TimeConflictDetector.check_device_conflicts(
                device=reservation.device,
                start_time=reservation.start_time,
                end_time=reservation.end_time,
                exclude_reservation=reservation
            )
            
            # Check venue conflicts if venue is selected
            venue_conflicts = []
            if enhanced_reservation.venue:
                venue_conflicts = TimeConflictDetector.check_venue_conflicts(
                    venue=enhanced_reservation.venue,
                    start_time=reservation.start_time,
                    end_time=reservation.end_time,
                    exclude_reservation=reservation
                )
            
            # If there are conflicts, return error
            if device_conflicts or venue_conflicts:
                conflict_messages = []
                if device_conflicts:
                    conflict_messages.append(f'Device time conflict: {len(device_conflicts)} conflicting reservation(s)')
                if venue_conflicts:
                    conflict_messages.append(f'Venue time conflict: {len(venue_conflicts)} conflicting reservation(s)')
                
                return Response(
                    {
                        'error': 'Time conflict detected',
                        'message': '. '.join(conflict_messages),
                        'device_conflicts': device_conflicts,
                        'venue_conflicts': venue_conflicts
                    },
                    status=status.HTTP_409_CONFLICT
                )
        
        # Update workflow status
        if enhanced_reservation.advance_workflow(new_status):
            if notes:
                enhanced_reservation.approval_notes = notes
                enhanced_reservation.save()
            
            # Track activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='reservation_update',
                description=f'Updated workflow status to {new_status}',
                related_reservation=enhanced_reservation.reservation,
                details={
                    'old_status': enhanced_reservation.workflow_status,
                    'new_status': new_status,
                    'notes': notes
                }
            )
            
            # Send notification for status changes
            if new_status in ['approved', 'rejected']:
                # Send enhanced notification with approval details
                NotificationService.notify_approval_decision_made(
                    enhanced_reservation=enhanced_reservation,
                    decision=new_status,
                    actor_user=request.user,
                    notes=notes
                )
                
                # Send specialized email notification
                try:
                    NotificationService.send_approval_email_notification(
                        enhanced_reservation=enhanced_reservation,
                        decision=new_status,
                        actor_user=request.user,
                        notes=notes
                    )
                except Exception as e:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f"Failed to send approval email for {enhanced_reservation.id}: {str(e)}", exc_info=True)
            elif new_status == 'pending_approval':
                # Notify administrators about new approval request
                NotificationService.notify_admin_new_approval_request(enhanced_reservation)
            else:
                # Send general workflow update notification
                NotificationService.create_enhanced_reservation_notification(
                    enhanced_reservation=enhanced_reservation,
                    notification_type='workflow_updated',
                    actor_user=request.user,
                    notes=notes
                )
            
            return Response({
                'message': f'Workflow status updated to {new_status}',
                'enhanced_reservation': EnhancedReservationSerializer(enhanced_reservation).data
            })
        else:
            return Response(
                {'error': f'Invalid workflow transition to {new_status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def select_venue(self, request, pk=None):
        """Select venue for reservation"""
        enhanced_reservation = self.get_object()
        
        # Check permissions
        if not request.user.is_staff and enhanced_reservation.reservation.user != request.user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if venue selection is allowed
        if not enhanced_reservation.can_select_venue():
            return Response(
                {'error': 'Venue selection not allowed in current workflow status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        venue_id = request.data.get('venue_id')
        if not venue_id:
            return Response(
                {'error': 'venue_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            venue = Venue.objects.get(id=venue_id, is_active=True)
        except Venue.DoesNotExist:
            return Response(
                {'error': 'Venue not found or inactive'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check venue availability
        if not venue.is_available_at_time(
            enhanced_reservation.reservation.start_time,
            enhanced_reservation.reservation.end_time
        ):
            return Response(
                {'error': 'Venue is not available for the selected time'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update venue and workflow status
        enhanced_reservation.venue = venue
        enhanced_reservation.advance_workflow('venue_selected')
        
        return Response({
            'message': 'Venue selected successfully',
            'enhanced_reservation': EnhancedReservationSerializer(enhanced_reservation).data
        })
    
    @action(detail=False, methods=['post'])
    def check_venue_conflicts(self, request):
        """Check for venue time conflicts"""
        venue_id = request.data.get('venue_id')
        start_time = request.data.get('start_time')
        end_time = request.data.get('end_time')
        exclude_reservation_id = request.data.get('exclude_reservation_id')
        
        if not venue_id or not start_time or not end_time:
            return Response(
                {'error': 'venue_id, start_time, and end_time are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from datetime import datetime
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        except ValueError:
            return Response(
                {'error': 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check venue conflicts
        conflict_result = TimeConflictDetector.check_venue_conflicts(
            venue_id=venue_id,
            start_time=start_dt,
            end_time=end_dt,
            exclude_reservation_id=exclude_reservation_id
        )
        
        return Response(conflict_result)
    
    @action(detail=False, methods=['post'])
    def find_alternative_venues(self, request):
        """Find alternative venues when conflicts exist"""
        venue_id = request.data.get('venue_id')
        start_time = request.data.get('start_time')
        end_time = request.data.get('end_time')
        location_id = request.data.get('location_id')  # Optional filter by location
        
        if not venue_id or not start_time or not end_time:
            return Response(
                {'error': 'venue_id, start_time, and end_time are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from datetime import datetime
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        except ValueError:
            return Response(
                {'error': 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            original_venue = Venue.objects.get(id=venue_id)
        except Venue.DoesNotExist:
            return Response(
                {'error': 'Original venue not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Find alternative venues
        alternative_venues = TimeConflictDetector._find_alternative_venues(
            original_venue, start_dt, end_dt
        )
        
        # Filter by location if specified
        if location_id:
            alternative_venues = [v for v in alternative_venues if str(v.location.id) == location_id]
        
        # Format venue data
        alternatives_data = []
        for venue in alternative_venues[:10]:  # Limit to 10 alternatives
            alternatives_data.append({
                'id': str(venue.id),
                'name': venue.name,
                'number': venue.number,
                'description': venue.description,
                'capacity': venue.capacity,
                'location': {
                    'id': str(venue.location.id),
                    'name': venue.location.name,
                    'building': venue.location.building,
                    'room': venue.location.room
                } if venue.location else None,
                'facilities': venue.facilities,
                'available_hours': {
                    'start': venue.available_hours_start.strftime('%H:%M'),
                    'end': venue.available_hours_end.strftime('%H:%M')
                },
                'current_usage': venue.get_current_reservations().count(),
                'usage_percentage': venue.get_usage_percentage()
            })
        
        return Response({
            'original_venue': {
                'id': str(original_venue.id),
                'name': original_venue.name,
                'number': original_venue.number,
                'location': original_venue.location.name if original_venue.location else None
            },
            'requested_time': {
                'start_time': start_dt,
                'end_time': end_dt,
                'duration_minutes': int((end_dt - start_dt).total_seconds() / 60)
            },
            'alternative_venues': alternatives_data,
            'total_alternatives_found': len(alternative_venues),
            'search_criteria': {
                'location_filter': location_id,
                'capacity_required': 1,  # Minimum capacity
                'time_range': f"{start_dt.strftime('%H:%M')} - {end_dt.strftime('%H:%M')}"
            }
        })
    
    @action(detail=True, methods=['get'])
    def conflict_analysis(self, request, pk=None):
        """Get detailed conflict analysis for a specific enhanced reservation"""
        enhanced_reservation = self.get_object()
        reservation = enhanced_reservation.reservation
        
        # Check device conflicts
        device_conflicts = TimeConflictDetector.check_device_conflicts(
            device_id=str(reservation.device.id),
            start_time=reservation.start_time,
            end_time=reservation.end_time,
            exclude_reservation_id=str(reservation.id)
        )
        
        # Check venue conflicts if venue is assigned
        venue_conflicts = None
        if enhanced_reservation.venue:
            venue_conflicts = TimeConflictDetector.check_venue_conflicts(
                venue_id=str(enhanced_reservation.venue.id),
                start_time=reservation.start_time,
                end_time=reservation.end_time,
                exclude_reservation_id=str(reservation.id)
            )
        
        # Get real-time status
        real_time_status = RealTimeConflictChecker.check_live_conflicts(
            device_id=str(reservation.device.id),
            venue_id=str(enhanced_reservation.venue.id) if enhanced_reservation.venue else None
        )
        
        return Response({
            'enhanced_reservation_id': str(enhanced_reservation.id),
            'reservation_id': str(reservation.id),
            'current_workflow_status': enhanced_reservation.workflow_status,
            'reservation_details': {
                'device_name': reservation.device.name,
                'venue_name': enhanced_reservation.venue.name if enhanced_reservation.venue else None,
                'start_time': reservation.start_time,
                'end_time': reservation.end_time,
                'duration_minutes': int((reservation.end_time - reservation.start_time).total_seconds() / 60),
                'status': reservation.status
            },
            'conflict_analysis': {
                'device_conflicts': device_conflicts,
                'venue_conflicts': venue_conflicts,
                'has_any_conflicts': device_conflicts['has_conflict'] or (
                    venue_conflicts and venue_conflicts['has_conflict']
                ),
                'total_conflicts': len(device_conflicts['conflicts']) + (
                    len(venue_conflicts['conflicts']) if venue_conflicts else 0
                )
            },
            'real_time_status': real_time_status,
            'recommendations': {
                'can_proceed': not (device_conflicts['has_conflict'] or (
                    venue_conflicts and venue_conflicts['has_conflict']
                )),
                'suggested_actions': self._get_conflict_resolution_actions(
                    enhanced_reservation, device_conflicts, venue_conflicts
                )
            }
        })
    
    def _get_conflict_resolution_actions(self, enhanced_reservation, device_conflicts, venue_conflicts):
        """Get suggested actions to resolve conflicts"""
        actions = []
        
        if device_conflicts['has_conflict']:
            actions.append({
                'action': 'resolve_device_conflicts',
                'title': 'Resolve Device Conflicts',
                'description': f"Found {len(device_conflicts['conflicts'])} device conflicts",
                'suggestions': device_conflicts['suggestions'][:3],  # Top 3 suggestions
                'priority': 'high'
            })
        
        if venue_conflicts and venue_conflicts['has_conflict']:
            actions.append({
                'action': 'resolve_venue_conflicts',
                'title': 'Resolve Venue Conflicts',
                'description': f"Found {len(venue_conflicts['conflicts'])} venue conflicts",
                'suggestions': venue_conflicts['suggestions'][:3],  # Top 3 suggestions
                'priority': 'high'
            })
        
        if not device_conflicts['has_conflict'] and not (venue_conflicts and venue_conflicts['has_conflict']):
            actions.append({
                'action': 'proceed_with_reservation',
                'title': 'Proceed with Reservation',
                'description': 'No conflicts detected. Reservation can proceed.',
                'priority': 'low'
            })
        
        return actions
    
    @action(detail=False, methods=['post'])
    def validate_time(self, request):
        """Validate reservation time against 24-hour limit and other constraints"""
        from .time_validators import validate_reservation_time_limits, ReservationTimeValidator
        from datetime import datetime
        
        start_time_str = request.data.get('start_time')
        end_time_str = request.data.get('end_time')
        
        if not start_time_str or not end_time_str:
            return Response(
                {'error': 'start_time and end_time are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
            end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
        except ValueError:
            return Response(
                {'error': 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Perform comprehensive time validation
        validation_result = validate_reservation_time_limits(start_time, end_time)
        
        # Get available time window
        time_window = ReservationTimeValidator.get_available_time_window()
        
        response_data = {
            'valid': validation_result['valid'],
            'within_24h': validation_result['within_24h'],
            'errors': validation_result['errors'],
            'time_window': {
                'earliest': time_window['earliest'].isoformat(),
                'latest': time_window['latest'].isoformat(),
                'current_time': time_window['current_time'].isoformat()
            }
        }
        
        if not validation_result['valid']:
            response_data['suggestions'] = []
            
            # Provide helpful suggestions
            if not validation_result['within_24h']:
                response_data['suggestions'].append(
                    f"Please select a time before {time_window['latest'].strftime('%Y-%m-%d %H:%M')}"
                )
            
            if start_time <= time_window['current_time']:
                response_data['suggestions'].append(
                    f"Please select a time after {time_window['earliest'].strftime('%Y-%m-%d %H:%M')}"
                )
        
        return Response(response_data)
    
    @action(detail=False, methods=['get'])
    def available_time_window(self, request):
        """Get the current available time window for reservations"""
        from .time_validators import ReservationTimeValidator
        
        time_window = ReservationTimeValidator.get_available_time_window()
        
        return Response({
            'earliest': time_window['earliest'].isoformat(),
            'latest': time_window['latest'].isoformat(),
            'current_time': time_window['current_time'].isoformat(),
            'window_hours': 24,
            'buffer_minutes': 15
        })
    
    @action(detail=False, methods=['get'])
    def workflow_statistics(self, request):
        """Get workflow statistics"""
        queryset = self.get_queryset()
        
        # Count by workflow status
        status_counts = {}
        for status_choice in EnhancedReservation.WORKFLOW_STATUS_CHOICES:
            status_key = status_choice[0]
            status_counts[status_key] = queryset.filter(workflow_status=status_key).count()
        
        # Count by 24-hour compliance
        within_24h = queryset.filter(created_within_24h=True).count()
        beyond_24h = queryset.filter(created_within_24h=False).count()
        
        # Recent activity (last 7 days)
        week_ago = timezone.now() - timezone.timedelta(days=7)
        recent_reservations = queryset.filter(created_at__gte=week_ago).count()
        
        return Response({
            'workflow_status_counts': status_counts,
            'time_compliance': {
                'within_24h': within_24h,
                'beyond_24h': beyond_24h,
                'compliance_rate': (within_24h / (within_24h + beyond_24h) * 100) if (within_24h + beyond_24h) > 0 else 0
            },
            'recent_activity': {
                'last_7_days': recent_reservations
            }
        })
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def approval_statistics(self, request):
        """Get comprehensive approval statistics for administrators"""
        from django.db.models import Count, Avg, Q, F
        from datetime import timedelta
        
        # Get date range from query parameters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        time_range = request.query_params.get('time_range', '30d')
        
        # Calculate date range
        now = timezone.now()
        if start_date and end_date:
            try:
                start_datetime = timezone.datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                end_datetime = timezone.datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            except ValueError:
                return Response({'error': 'Invalid date format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            days_map = {'7d': 7, '30d': 30, '3m': 90, '6m': 180, '1y': 365}
            days = days_map.get(time_range, 30)
            start_datetime = now - timedelta(days=days)
            end_datetime = now
        
        # Filter queryset by date range
        queryset = self.get_queryset().filter(
            created_at__gte=start_datetime,
            created_at__lte=end_datetime
        )
        
        # Basic counts
        total_count = queryset.count()
        pending_count = queryset.filter(workflow_status='pending_approval').count()
        approved_count = queryset.filter(workflow_status='approved').count()
        rejected_count = queryset.filter(workflow_status='rejected').count()
        
        # Calculate average response time for approved/rejected reservations
        processed_reservations = queryset.filter(
            workflow_status__in=['approved', 'rejected'],
            approved_at__isnull=False
        )
        
        avg_response_time = 0
        if processed_reservations.exists():
            response_times = []
            for reservation in processed_reservations:
                if reservation.approved_at and reservation.created_at:
                    response_time = (reservation.approved_at - reservation.created_at).total_seconds() / 3600
                    response_times.append(response_time)
            
            if response_times:
                avg_response_time = sum(response_times) / len(response_times)
        
        # Administrator performance analysis
        admin_performance = []
        admin_users = User.objects.filter(
            is_staff=True,
            approved_enhanced_reservations__created_at__gte=start_datetime,
            approved_enhanced_reservations__created_at__lte=end_datetime
        ).distinct()
        
        for admin in admin_users:
            admin_reservations = queryset.filter(approved_by=admin)
            total_processed = admin_reservations.count()
            
            if total_processed > 0:
                approved = admin_reservations.filter(workflow_status='approved').count()
                rejected = admin_reservations.filter(workflow_status='rejected').count()
                
                # Calculate average response time for this admin
                admin_response_times = []
                for reservation in admin_reservations.filter(approved_at__isnull=False):
                    if reservation.approved_at and reservation.created_at:
                        response_time = (reservation.approved_at - reservation.created_at).total_seconds() / 3600
                        admin_response_times.append(response_time)
                
                avg_admin_response_time = sum(admin_response_times) / len(admin_response_times) if admin_response_times else 0
                efficiency = (approved / total_processed * 100) if total_processed > 0 else 0
                
                admin_performance.append({
                    'id': admin.id,
                    'name': admin.get_display_name(),
                    'role': 'Administrator',  # Could be enhanced with actual role field
                    'total_processed': total_processed,
                    'approved': approved,
                    'rejected': rejected,
                    'average_time': round(avg_admin_response_time, 1),
                    'efficiency': round(efficiency, 1)
                })
        
        # Device category analysis
        category_analysis = []
        categories = queryset.values('reservation__device__category__name').annotate(
            total_requests=Count('id'),
            approved=Count('id', filter=Q(workflow_status='approved')),
            rejected=Count('id', filter=Q(workflow_status='rejected'))
        ).order_by('-total_requests')
        
        for category in categories:
            if category['reservation__device__category__name']:
                total = category['total_requests']
                approved = category['approved']
                approval_rate = (approved / total * 100) if total > 0 else 0
                
                # Calculate average response time for this category
                category_reservations = queryset.filter(
                    reservation__device__category__name=category['reservation__device__category__name'],
                    approved_at__isnull=False
                )
                
                category_response_times = []
                for reservation in category_reservations:
                    if reservation.approved_at and reservation.created_at:
                        response_time = (reservation.approved_at - reservation.created_at).total_seconds() / 3600
                        category_response_times.append(response_time)
                
                avg_category_response_time = sum(category_response_times) / len(category_response_times) if category_response_times else 0
                
                category_analysis.append({
                    'category': category['reservation__device__category__name'],
                    'total_requests': total,
                    'approved': approved,
                    'rejected': category['rejected'],
                    'approval_rate': round(approval_rate, 1),
                    'average_time': round(avg_category_response_time, 1)
                })
        
        # User behavior analysis
        user_behavior = []
        user_types = queryset.values('reservation__user__user_type').annotate(
            total_requests=Count('id'),
            approved=Count('id', filter=Q(workflow_status='approved')),
            rejected=Count('id', filter=Q(workflow_status='rejected'))
        ).order_by('-total_requests')
        
        for user_type in user_types:
            if user_type['reservation__user__user_type']:
                total = user_type['total_requests']
                approved = user_type['approved']
                success_rate = (approved / total * 100) if total > 0 else 0
                
                # Calculate average response time for this user type
                user_type_reservations = queryset.filter(
                    reservation__user__user_type=user_type['reservation__user__user_type'],
                    approved_at__isnull=False
                )
                
                user_type_response_times = []
                for reservation in user_type_reservations:
                    if reservation.approved_at and reservation.created_at:
                        response_time = (reservation.approved_at - reservation.created_at).total_seconds() / 3600
                        user_type_response_times.append(response_time)
                
                avg_user_type_response_time = sum(user_type_response_times) / len(user_type_response_times) if user_type_response_times else 0
                
                user_behavior.append({
                    'user_type': user_type['reservation__user__user_type'].title(),
                    'total_requests': total,
                    'approved': approved,
                    'rejected': user_type['rejected'],
                    'success_rate': round(success_rate, 1),
                    'average_time': round(avg_user_type_response_time, 1)
                })
        
        # Trends data (daily breakdown for the selected period)
        trends_data = []
        current_date = start_datetime.date()
        end_date_only = end_datetime.date()
        
        while current_date <= end_date_only:
            day_start = timezone.datetime.combine(current_date, timezone.datetime.min.time()).replace(tzinfo=timezone.utc)
            day_end = day_start + timedelta(days=1)
            
            day_queryset = queryset.filter(
                created_at__gte=day_start,
                created_at__lt=day_end
            )
            
            trends_data.append({
                'date': current_date.isoformat(),
                'total': day_queryset.count(),
                'approved': day_queryset.filter(workflow_status='approved').count(),
                'rejected': day_queryset.filter(workflow_status='rejected').count(),
                'pending': day_queryset.filter(workflow_status='pending_approval').count()
            })
            
            current_date += timedelta(days=1)
        
        # Compute recent activity for last 7 days
        week_ago = timezone.now() - timezone.timedelta(days=7)
        recent_count = queryset.filter(created_at__gte=week_ago).count()

        return Response({
            'summary': {
                'total_count': total_count,
                'pending_count': pending_count,
                'approved_count': approved_count,
                'rejected_count': rejected_count,
                'average_response_time': round(avg_response_time, 1),
                'approval_rate': round((approved_count / total_count * 100) if total_count > 0 else 0, 1)
            },
            'admin_performance': admin_performance,
            'category_analysis': category_analysis,
            'user_behavior': user_behavior,
            'trends_data': trends_data,
            'date_range': {
                'start_date': start_datetime.isoformat(),
                'end_date': end_datetime.isoformat()
            },
            'recent_activity': {
                'last_7_days': recent_count
            },
            'total_enhanced_reservations': queryset.count()
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an enhanced reservation"""
        enhanced_reservation = self.get_object()
        reservation = enhanced_reservation.reservation
        
        # Check if user can cancel this reservation
        if not reservation.can_be_cancelled():
            return Response(
                {'error': 'This reservation cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        if reservation.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You can only cancel your own reservations'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Cancel the underlying reservation
        reservation.status = 'cancelled'
        reservation.save()
        
        # Update enhanced reservation workflow status
        enhanced_reservation.workflow_status = 'cancelled'
        enhanced_reservation.save()
        
        # Update device status
        from .device_utils import recalculate_device_status
        recalculate_device_status(reservation.device)
        
        # Create notification without triggering duplicate emails
        NotificationService.create_notification(
            user=reservation.user,
            notification_type='reservation_cancelled',
            title='Reservation Cancelled',
            message=f'Your reservation for {reservation.device.name} has been cancelled.',
            related_reservation=reservation,
            related_device=reservation.device,
            send_email=False
        )
        
        # Send cancellation email
        try:
            NotificationService.send_cancellation_email_notification(
                enhanced_reservation=enhanced_reservation,
                cancelled_by=request.user,
                is_self_cancel=reservation.user == request.user
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send cancellation email: {str(e)}", exc_info=True)
        
        # Track cancellation activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='reservation_cancel',
            description=f'Cancelled reservation for {reservation.device.name}',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={
                'reservation_id': str(reservation.id),
                'enhanced_reservation_id': str(enhanced_reservation.id),
                'cancelled_by': 'user' if reservation.user == request.user else 'admin'
            },
            related_reservation=reservation
        )
        
        serializer = self.get_serializer(enhanced_reservation)
        return Response(serializer.data)
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class ComputerRentalViewSet(viewsets.ModelViewSet):
    """Computer rental management ViewSet"""
    queryset = ComputerRental.objects.select_related('user', 'approved_by')
    serializer_class = ComputerRentalSerializer
    permission_classes = [permissions.IsAuthenticated]
    ordering = ['-created_at']

    def get_queryset(self):
        """Limit rentals to current user unless staff; support ?user=current"""
        qs = super().get_queryset()
        user = self.request.user
        user_param = self.request.query_params.get('user')
        if user_param == 'current':
            return qs.filter(user=user)
        if not user.is_staff:
            return qs.filter(user=user)
        return qs
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['computer_type', 'status', 'delivery_method']
    search_fields = ['user__username', 'purpose', 'computer_type']
    ordering_fields = ['created_at', 'start_date', 'end_date', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter rentals based on user permissions"""
        user = self.request.user
        queryset = self.queryset
        
        if not user.is_staff:
            # Regular users can only see their own rentals
            queryset = queryset.filter(user=user)
        
        # Filter by status if specified
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            try:
                start_datetime = timezone.datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                queryset = queryset.filter(start_date__gte=start_datetime)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_datetime = timezone.datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                queryset = queryset.filter(end_date__lte=end_datetime)
            except ValueError:
                pass
        
        return queryset
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return CreateComputerRentalSerializer
        return ComputerRentalSerializer
    
    def perform_create(self, serializer):
        """Create computer rental with activity tracking"""
        rental = serializer.save(user=self.request.user)

        # Auto-approve if enabled
        auto_enabled = SystemConfig.get_config().auto_approve_enabled
        if auto_enabled and rental.status == 'pending':
            rental.status = 'approved'
            # Approved by current staff user if available; else leave null
            rental.approved_by = self.request.user if self.request.user.is_staff else None
            rental.approved_at = timezone.now()
            rental.save(update_fields=['status', 'approved_by', 'approved_at'])
        
        # Track user activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Created computer rental for {rental.get_computer_type_display()}',
            details={
                'computer_type': rental.computer_type,
                'rental_duration': rental.get_rental_duration_days(),
                'total_cost': str(rental.total_cost)
            }
        )
        
        # Notify
        if auto_enabled:
            # Notify user of auto-approval
            Notification.objects.create(
                user=rental.user,
                notification_type='system_announcement',
                priority='normal',
                title='Computer Rental Approved',
                message=f'Your computer rental for {rental.get_computer_type_display()} has been approved automatically.'
            )
        else:
            # Send notification to admins for approval
            admin_users = User.objects.filter(is_staff=True, is_active=True)
            for admin in admin_users:
                Notification.objects.create(
                    user=admin,
                    notification_type='system_announcement',
                    priority='normal',
                    title='New Computer Rental Request',
                    message=f'New computer rental request from {rental.user.get_display_name()} for {rental.get_computer_type_display()}'
                )
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a computer rental"""
        rental = self.get_object()
        
        # Check if user can cancel this rental
        if not rental.can_be_cancelled():
            return Response(
                {'error': 'This rental cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        if rental.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You can only cancel your own rentals'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        rental.status = 'cancelled'
        rental.save()
        
        # Create notification
        NotificationService.create_notification(
            user=rental.user,
            notification_type='rental_cancelled',
            title='Computer Rental Cancelled',
            message=f'Your computer rental for {rental.get_computer_type_display()} has been cancelled.',
            related_computer_rental=rental
        )
        
        # Track cancellation activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='rental_cancel',
            description=f'Cancelled computer rental for {rental.get_computer_type_display()}',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={
                'rental_id': str(rental.id),
                'cancelled_by': 'user' if rental.user == request.user else 'admin'
            }
        )
        
        serializer = self.get_serializer(rental)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def return_rental(self, request, pk=None):
        """Return a computer rental"""
        rental = self.get_object()
        
        # Check if user can return this rental
        if not rental.can_be_returned():
            return Response(
                {'error': 'This rental cannot be returned'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        if rental.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You can only return your own rentals'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get return data from request
        return_method = request.data.get('return_method', 'pickup')
        pickup_location = request.data.get('pickup_location', '')
        return_address = request.data.get('return_address', '')
        condition = request.data.get('condition', 'excellent')
        damage_description = request.data.get('damage_description', '')
        notes = request.data.get('notes', '')
        accessories_included = request.data.get('accessories_included', [])
        actual_return_date = request.data.get('actual_return_date')
        
        # Parse actual return date
        if actual_return_date:
            try:
                actual_return_date = timezone.datetime.fromisoformat(actual_return_date.replace('Z', '+00:00'))
            except ValueError:
                actual_return_date = timezone.now()
        else:
            actual_return_date = timezone.now()
        
        # Update rental status and return information
        rental.status = 'returned'
        rental.actual_return_date = actual_return_date
        rental.return_method = return_method
        rental.pickup_location = pickup_location
        rental.return_address = return_address
        rental.condition = condition
        rental.damage_description = damage_description
        rental.return_notes = notes
        rental.accessories_included = accessories_included
        rental.save()
        
        # Create notification
        NotificationService.create_notification(
            user=rental.user,
            notification_type='rental_returned',
            title='Computer Rental Returned',
            message=f'Your computer rental for {rental.get_computer_type_display()} has been returned successfully.',
            related_computer_rental=rental
        )
        
        # Track return activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='rental_return',
            description=f'Returned computer rental for {rental.get_computer_type_display()}',
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            details={
                'rental_id': str(rental.id),
                'return_method': return_method,
                'condition': condition,
                'returned_by': 'user' if rental.user == request.user else 'admin'
            }
        )
        
        serializer = self.get_serializer(rental)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def available_computers(self, request):
        """Check available computers for specified criteria"""
        serializer = ComputerAvailabilitySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        computer_type = serializer.validated_data.get('computer_type')
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']
        specifications = serializer.validated_data.get('specifications', {})
        
        # For now, return mock availability data
        # In a real implementation, this would check actual inventory
        available_computers = []
        
        computer_types = [computer_type] if computer_type else [choice[0] for choice in ComputerRental.COMPUTER_TYPE_CHOICES]
        
        for comp_type in computer_types:
            # Check for conflicting rentals
            conflicting_rentals = ComputerRental.objects.filter(
                computer_type=comp_type,
                status__in=['approved', 'active'],
                start_date__lt=end_date,
                end_date__gt=start_date
            ).count()
            
            # Mock inventory - in real implementation, this would be from inventory system
            total_inventory = {
                'laptop_basic': 10,
                'laptop_advanced': 5,
                'desktop_basic': 8,
                'desktop_workstation': 3,
                'tablet': 15,
                'chromebook': 12,
            }
            
            available_count = total_inventory.get(comp_type, 0) - conflicting_rentals
            
            if available_count > 0:
                available_computers.append({
                    'computer_type': comp_type,
                    'computer_type_display': dict(ComputerRental.COMPUTER_TYPE_CHOICES)[comp_type],
                    'available_count': available_count,
                    'daily_rate': {
                        'laptop_basic': '15.00',
                        'laptop_advanced': '25.00',
                        'desktop_basic': '20.00',
                        'desktop_workstation': '35.00',
                        'tablet': '12.00',
                        'chromebook': '10.00',
                    }.get(comp_type, '20.00'),
                    'deposit': {
                        'laptop_basic': '100.00',
                        'laptop_advanced': '200.00',
                        'desktop_basic': '150.00',
                        'desktop_workstation': '300.00',
                        'tablet': '150.00',
                        'chromebook': '80.00',
                    }.get(comp_type, '150.00')
                })
        
        return Response({
            'available_computers': available_computers,
            'query_period': {
                'start_date': start_date,
                'end_date': end_date
            },
            'total_available_types': len(available_computers)
        })
    
    @action(detail=False, methods=['post'])
    def calculate_cost(self, request):
        """Calculate comprehensive rental cost for specified parameters"""
        serializer = CostCalculationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        computer_type = serializer.validated_data['computer_type']
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']
        delivery_method = serializer.validated_data.get('delivery_method', 'pickup')
        specifications = serializer.validated_data.get('specifications', {})
        user_type = getattr(request.user, 'user_type', 'student')
        
        # Calculate duration
        duration = end_date - start_date
        rental_days = max(1, duration.days)
        
        # Base rates and deposits
        daily_rates = {
            'laptop_basic': 15.00,
            'laptop_advanced': 25.00,
            'desktop_basic': 20.00,
            'desktop_workstation': 35.00,
            'tablet': 12.00,
            'chromebook': 10.00,
        }
        
        deposits = {
            'laptop_basic': 100.00,
            'laptop_advanced': 200.00,
            'desktop_basic': 150.00,
            'desktop_workstation': 300.00,
            'tablet': 150.00,
            'chromebook': 80.00,
        }
        
        # Get base rates
        daily_rate = daily_rates.get(computer_type, 20.00)
        deposit = deposits.get(computer_type, 150.00)
        
        # Calculate specification upgrades
        spec_upgrades = []
        spec_total = 0.0
        
        # RAM upgrades
        ram_costs = {'8GB': 0, '16GB': 2.00, '32GB': 5.00, '64GB': 10.00}
        if specifications.get('ram') and specifications['ram'] in ram_costs:
            upgrade_cost = ram_costs[specifications['ram']]
            if upgrade_cost > 0:
                spec_upgrades.append({
                    'type': 'RAM',
                    'description': f'Upgrade to {specifications["ram"]}',
                    'daily_cost': upgrade_cost,
                    'total_cost': upgrade_cost
                })
                daily_rate += upgrade_cost
                spec_total += upgrade_cost
        
        # CPU upgrades
        cpu_costs = {'Intel i5': 0, 'Intel i7': 3.00, 'Intel i9': 6.00, 'AMD Ryzen 5': 1.00, 'AMD Ryzen 7': 4.00, 'AMD Ryzen 9': 7.00}
        if specifications.get('cpu') and specifications['cpu'] in cpu_costs:
            upgrade_cost = cpu_costs[specifications['cpu']]
            if upgrade_cost > 0:
                spec_upgrades.append({
                    'type': 'CPU',
                    'description': f'Upgrade to {specifications["cpu"]}',
                    'daily_cost': upgrade_cost,
                    'total_cost': upgrade_cost
                })
                daily_rate += upgrade_cost
                spec_total += upgrade_cost
        
        # GPU upgrades
        gpu_costs = {'integrated': 0, 'nvidia_gtx': 5.00, 'nvidia_rtx': 8.00, 'amd_radeon': 4.00}
        if specifications.get('gpu') and specifications['gpu'] in gpu_costs:
            upgrade_cost = gpu_costs[specifications['gpu']]
            if upgrade_cost > 0:
                spec_upgrades.append({
                    'type': 'GPU',
                    'description': f'Add {specifications["gpu"]}',
                    'daily_cost': upgrade_cost,
                    'total_cost': upgrade_cost
                })
                daily_rate += upgrade_cost
                spec_total += upgrade_cost
        
        # Calculate base subtotal
        base_subtotal = daily_rate * rental_days
        
        # Calculate discounts
        discounts = []
        total_discounts = 0.0
        
        # Long-term rental discount (7+ days)
        if rental_days >= 7:
            discount_amount = base_subtotal * 0.10
            discounts.append({
                'type': 'long_term',
                'description': '10% discount for 7+ day rental',
                'amount': discount_amount,
                'percentage': 0.10
            })
            total_discounts += discount_amount
        
        # Early bird discount (48+ hours in advance)
        hours_until_start = (start_date - timezone.now()).total_seconds() / 3600
        if hours_until_start >= 48:
            discount_amount = base_subtotal * 0.05
            discounts.append({
                'type': 'early_bird',
                'description': '5% early booking discount',
                'amount': discount_amount,
                'percentage': 0.05
            })
            total_discounts += discount_amount
        
        # Student discount
        if user_type == 'student':
            discount_amount = base_subtotal * 0.10
            discounts.append({
                'type': 'student',
                'description': '10% student discount',
                'amount': discount_amount,
                'percentage': 0.10
            })
            total_discounts += discount_amount
        
        # Calculate surcharges
        surcharges = []
        total_surcharges = 0.0
        
        # Weekend surcharge
        current_date = start_date
        has_weekend = False
        while current_date <= end_date:
            if current_date.weekday() >= 5:  # Saturday or Sunday
                has_weekend = True
                break
            current_date += timezone.timedelta(days=1)
        
        if has_weekend:
            surcharge_amount = base_subtotal * 0.15
            surcharges.append({
                'type': 'weekend',
                'description': '15% weekend surcharge',
                'amount': surcharge_amount,
                'percentage': 0.15
            })
            total_surcharges += surcharge_amount
        
        # Peak season surcharge (academic year months)
        peak_months = [9, 10, 11, 12, 1, 2]
        if start_date.month in peak_months:
            surcharge_amount = base_subtotal * 0.20
            surcharges.append({
                'type': 'peak_season',
                'description': '20% peak season surcharge',
                'amount': surcharge_amount,
                'percentage': 0.20
            })
            total_surcharges += surcharge_amount
        
        # Calculate adjusted subtotal
        adjusted_subtotal = base_subtotal - total_discounts + total_surcharges
        
        # Additional fees
        delivery_fee = 10.00 if delivery_method == 'delivery' else 0.00
        vat_rate = 0.20
        vat_amount = adjusted_subtotal * vat_rate
        
        # Final totals
        pre_vat_total = adjusted_subtotal + delivery_fee + deposit
        final_total = pre_vat_total + vat_amount
        
        return Response({
            'computer_type': computer_type,
            'computer_type_display': dict(ComputerRental.COMPUTER_TYPE_CHOICES)[computer_type],
            'rental_period': {
                'start_date': start_date,
                'end_date': end_date,
                'duration_days': rental_days
            },
            'cost_breakdown': {
                'daily_rate': f'{daily_rate:.2f}',
                'rental_days': rental_days,
                'base_subtotal': f'{base_subtotal:.2f}',
                'specification_upgrades': spec_upgrades,
                'specification_total': f'{spec_total:.2f}',
                'discounts': discounts,
                'total_discounts': f'{total_discounts:.2f}',
                'surcharges': surcharges,
                'total_surcharges': f'{total_surcharges:.2f}',
                'adjusted_subtotal': f'{adjusted_subtotal:.2f}',
                'delivery_fee': f'{delivery_fee:.2f}',
                'deposit': f'{deposit:.2f}',
                'vat_amount': f'{vat_amount:.2f}',
                'pre_vat_total': f'{pre_vat_total:.2f}',
                'final_total': f'{final_total:.2f}'
            },
            'total_amount_due': f'{final_total:.2f}',
            'calculated_at': timezone.now().isoformat(),
            'pricing_version': '1.0'
        })
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def update_status(self, request, pk=None):
        """Update rental status (admin only)"""
        rental = self.get_object()
        
        serializer = ComputerRentalStatusUpdateSerializer(
            data=request.data,
            context={'rental': rental}
        )
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        new_status = serializer.validated_data['status']
        admin_notes = serializer.validated_data.get('admin_notes', '')
        actual_return_date = serializer.validated_data.get('actual_return_date')
        
        # Update rental
        old_status = rental.status
        rental.status = new_status
        if admin_notes:
            rental.admin_notes = admin_notes
        if actual_return_date:
            rental.actual_return_date = actual_return_date
        if new_status in ['approved', 'active'] and not rental.approved_by:
            rental.approved_by = request.user
            rental.approved_at = timezone.now()
        
        rental.save()
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Updated rental status from {old_status} to {new_status}',
            details={
                'rental_id': str(rental.id),
                'old_status': old_status,
                'new_status': new_status,
                'admin_notes': admin_notes
            }
        )
        
        # Send notification to user
        Notification.objects.create(
            user=rental.user,
            notification_type='system_announcement',
            priority='normal',
            title=f'Computer Rental {new_status.title()}',
            message=f'Your computer rental request has been {new_status}. {admin_notes}' if admin_notes else f'Your computer rental request has been {new_status}.'
        )
        
        return Response({
            'message': f'Rental status updated to {new_status}',
            'rental': ComputerRentalSerializer(rental).data
        })
    
    @action(detail=False, methods=['get'])
    def rental_statistics(self, request):
        """Get rental statistics"""
        queryset = self.get_queryset()
        
        # Count by status
        status_counts = {}
        for status_choice in ComputerRental.RENTAL_STATUS_CHOICES:
            status_key = status_choice[0]
            status_counts[status_key] = queryset.filter(status=status_key).count()
        
        # Count by computer type
        type_counts = {}
        for type_choice in ComputerRental.COMPUTER_TYPE_CHOICES:
            type_key = type_choice[0]
            type_counts[type_key] = queryset.filter(computer_type=type_key).count()
        
        # Revenue statistics
        from django.db.models import Sum
        total_revenue = queryset.filter(status__in=['active', 'returned']).aggregate(
            total=Sum('total_cost')
        )['total'] or 0
        
        # Overdue rentals
        overdue_count = queryset.filter(
            status='active',
            end_date__lt=timezone.now()
        ).count()
        
        return Response({
            'status_counts': status_counts,
            'computer_type_counts': type_counts,
            'revenue_statistics': {
                'total_revenue': total_revenue,
                'active_rentals_value': queryset.filter(status='active').aggregate(
                    total=Sum('total_cost')
                )['total'] or 0
            },
            'overdue_rentals': overdue_count,
            'total_rentals': queryset.count()
        })


# Business Time Rule Management ViewSets

class BusinessTimeRuleViewSet(viewsets.ModelViewSet):
    """Business time rule management ViewSet"""
    queryset = BusinessTimeRule.objects.select_related('created_by').prefetch_related(
        'device_categories', 'devices', 'venues', 'exceptions'
    )
    serializer_class = BusinessTimeRuleSerializer
    permission_classes = [permissions.IsAdminUser]  # Only admins can manage time rules
    filterset_fields = ['rule_type', 'priority', 'is_active', 'is_recurring']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'priority', 'created_at', 'rule_type']
    ordering = ['priority', '-created_at']
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'create':
            return CreateBusinessTimeRuleSerializer
        return BusinessTimeRuleSerializer
    
    def perform_create(self, serializer):
        """Create business time rule with creator tracking"""
        rule = serializer.save(created_by=self.request.user)
        
        # Track rule creation activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Created business time rule: {rule.name}',
            details={
                'rule_id': str(rule.id),
                'rule_type': rule.rule_type,
                'rule_name': rule.name
            }
        )
    
    def perform_update(self, serializer):
        """Update business time rule with activity tracking"""
        old_rule = self.get_object()
        old_name = old_rule.name
        old_is_active = old_rule.is_active
        
        rule = serializer.save()
        
        # Track rule update activity
        changes = []
        if old_name != rule.name:
            changes.append(f'name: {old_name} → {rule.name}')
        if old_is_active != rule.is_active:
            changes.append(f'active: {old_is_active} → {rule.is_active}')
        
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Updated business time rule: {rule.name}',
            details={
                'rule_id': str(rule.id),
                'changes': changes
            }
        )
    
    def perform_destroy(self, instance):
        """Delete business time rule with activity tracking"""
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Deleted business time rule: {instance.name}',
            details={
                'rule_id': str(instance.id),
                'rule_name': instance.name,
                'rule_type': instance.rule_type
            }
        )
        instance.delete()
    
    @action(detail=False, methods=['post'])
    def validate_time_slot(self, request):
        """Validate a time slot against all active business rules"""
        serializer = TimeRuleValidationSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        device_id = serializer.validated_data.get('device_id')
        venue_id = serializer.validated_data.get('venue_id')
        start_datetime = serializer.validated_data['start_datetime']
        end_datetime = serializer.validated_data['end_datetime']
        
        # Get applicable rules
        applicable_rules = self.get_applicable_rules(device_id, venue_id, start_datetime, end_datetime)
        
        # Validate against each rule
        validation_results = []
        is_valid = True
        
        for rule in applicable_rules:
            rule_result = self.validate_against_rule(rule, start_datetime, end_datetime)
            validation_results.append(rule_result)
            if not rule_result['is_valid']:
                is_valid = False
        
        # Check for exceptions that might override rules
        exceptions = TimeRuleException.objects.filter(
            is_active=True,
            start_datetime__lte=end_datetime,
            end_datetime__gte=start_datetime
        )
        
        exception_results = []
        for exception in exceptions:
            if exception.is_active_at_datetime(start_datetime):
                exception_results.append({
                    'id': str(exception.id),
                    'name': exception.name,
                    'exception_type': exception.exception_type,
                    'allows_reservations': exception.allows_reservations,
                    'max_hours': exception.get_effective_max_hours(),
                    'overrides_rule': str(exception.overrides_rule.id) if exception.overrides_rule else None
                })
        
        return Response({
            'is_valid': is_valid,
            'start_datetime': start_datetime,
            'end_datetime': end_datetime,
            'duration_hours': (end_datetime - start_datetime).total_seconds() / 3600,
            'applicable_rules': validation_results,
            'active_exceptions': exception_results,
            'recommendation': self.get_validation_recommendation(is_valid, validation_results, exception_results)
        })
    
    def get_applicable_rules(self, device_id, venue_id, start_datetime, end_datetime):
        """Get business rules applicable to the given parameters"""
        rules = BusinessTimeRule.objects.filter(is_active=True)
        applicable_rules = []
        
        for rule in rules:
            # Check if rule applies to the date range
            if not rule.is_applicable_on_date(start_datetime.date()):
                continue
            
            # Check if rule applies to the time range
            if not rule.is_applicable_at_time(start_datetime.time()):
                continue
            
            # Check device applicability
            if device_id:
                try:
                    device = Device.objects.get(id=device_id)
                    if not rule.is_applicable_for_device(device):
                        continue
                except Device.DoesNotExist:
                    continue
            
            # Check venue applicability
            if venue_id:
                try:
                    venue = Venue.objects.get(id=venue_id)
                    if not rule.is_applicable_for_venue(venue):
                        continue
                except Venue.DoesNotExist:
                    continue
            
            applicable_rules.append(rule)
        
        return applicable_rules
    
    def validate_against_rule(self, rule, start_datetime, end_datetime):
        """Validate a time slot against a specific rule"""
        duration_hours = (end_datetime - start_datetime).total_seconds() / 3600
        
        result = {
            'rule_id': str(rule.id),
            'rule_name': rule.name,
            'rule_type': rule.rule_type,
            'is_valid': True,
            'violations': []
        }
        
        # Check if reservations are allowed
        if not rule.allows_reservations:
            result['is_valid'] = False
            result['violations'].append(f'Reservations not allowed during {rule.name}')
        
        # Check maximum reservation hours
        if rule.max_reservation_hours and duration_hours > rule.max_reservation_hours:
            result['is_valid'] = False
            result['violations'].append(
                f'Duration ({duration_hours:.1f}h) exceeds maximum allowed ({rule.max_reservation_hours}h) for {rule.name}'
            )
        
        # Check if special approval is required
        if rule.requires_approval:
            result['requires_approval'] = True
            result['violations'].append(f'Special approval required for {rule.name}')
        
        return result
    
    def get_validation_recommendation(self, is_valid, validation_results, exception_results):
        """Get recommendation based on validation results"""
        if is_valid:
            return 'Time slot is valid for reservation'
        
        recommendations = []
        
        # Collect all violations
        for result in validation_results:
            if not result['is_valid']:
                recommendations.extend(result['violations'])
        
        # Check if exceptions might help
        if exception_results:
            recommendations.append('Check active exceptions that might override restrictions')
        
        return recommendations
    
    @action(detail=False, methods=['get'])
    def working_hours(self, request):
        """Get current working hours configuration"""
        working_hours_rules = BusinessTimeRule.objects.filter(
            rule_type='working_hours',
            is_active=True,
            is_recurring=True
        ).order_by('priority')
        
        # Build working hours configuration
        working_hours = {}
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        for day_index, day_name in enumerate(weekdays):
            working_hours[day_name] = {'start': None, 'end': None, 'is_working_day': False}
        
        for rule in working_hours_rules:
            if rule.weekdays and rule.start_time and rule.end_time:
                for weekday in rule.weekdays:
                    if 0 <= weekday <= 6:
                        day_name = weekdays[weekday]
                        working_hours[day_name] = {
                            'start': rule.start_time.strftime('%H:%M'),
                            'end': rule.end_time.strftime('%H:%M'),
                            'is_working_day': True,
                            'rule_name': rule.name
                        }
        
        return Response({
            'working_hours': working_hours,
            'rules_count': working_hours_rules.count()
        })
    
    @action(detail=False, methods=['post'])
    def update_working_hours(self, request):
        """Update working hours configuration"""
        serializer = BusinessHoursConfigSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Clear existing working hours rules
        BusinessTimeRule.objects.filter(
            rule_type='working_hours',
            is_recurring=True
        ).delete()
        
        # Create new working hours rules
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        created_rules = []
        
        for day_index, day_name in enumerate(weekdays):
            start_key = f'{day_name}_start'
            end_key = f'{day_name}_end'
            start_time = serializer.validated_data.get(start_key)
            end_time = serializer.validated_data.get(end_key)
            
            if start_time and end_time:
                rule = BusinessTimeRule.objects.create(
                    name=f'{day_name.title()} Working Hours',
                    description=f'Working hours for {day_name}',
                    rule_type='working_hours',
                    priority=3,
                    start_time=start_time,
                    end_time=end_time,
                    is_recurring=True,
                    weekdays=[day_index],
                    allows_reservations=True,
                    is_active=True,
                    created_by=request.user
                )
                created_rules.append(rule)
        
        # Track activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description='Updated working hours configuration',
            details={
                'created_rules_count': len(created_rules),
                'rule_names': [rule.name for rule in created_rules]
            }
        )
        
        return Response({
            'message': f'Created {len(created_rules)} working hours rules',
            'rules': BusinessTimeRuleSerializer(created_rules, many=True).data
        })
    
    @action(detail=False, methods=['get'])
    def holidays(self, request):
        """Get holiday rules"""
        holiday_rules = BusinessTimeRule.objects.filter(
            rule_type='holiday',
            is_active=True
        ).order_by('start_date', 'priority')
        
        serializer = self.get_serializer(holiday_rules, many=True)
        return Response({
            'holidays': serializer.data,
            'count': holiday_rules.count()
        })
    
    @action(detail=False, methods=['get'])
    def active_rules_summary(self, request):
        """Get summary of all active rules"""
        rules = BusinessTimeRule.objects.filter(is_active=True)
        
        summary = {
            'total_active_rules': rules.count(),
            'by_type': {},
            'by_priority': {},
            'recurring_rules': rules.filter(is_recurring=True).count(),
            'non_recurring_rules': rules.filter(is_recurring=False).count()
        }
        
        # Count by type
        for rule_type, display_name in BusinessTimeRule.RULE_TYPE_CHOICES:
            count = rules.filter(rule_type=rule_type).count()
            if count > 0:
                summary['by_type'][rule_type] = {
                    'count': count,
                    'display_name': display_name
                }
        
        # Count by priority
        for priority, display_name in BusinessTimeRule.PRIORITY_CHOICES:
            count = rules.filter(priority=priority).count()
            if count > 0:
                summary['by_priority'][priority] = {
                    'count': count,
                    'display_name': display_name
                }
        
        return Response(summary)


class TimeRuleExceptionViewSet(viewsets.ModelViewSet):
    """Time rule exception management ViewSet"""
    queryset = TimeRuleException.objects.select_related('overrides_rule', 'approved_by', 'created_by')
    serializer_class = TimeRuleExceptionSerializer
    permission_classes = [permissions.IsAdminUser]  # Only admins can manage exceptions
    filterset_fields = ['exception_type', 'is_active', 'overrides_rule']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'start_datetime', 'created_at']
    ordering = ['-start_datetime']
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'create':
            return CreateTimeRuleExceptionSerializer
        return TimeRuleExceptionSerializer
    
    def perform_create(self, serializer):
        """Create time rule exception with creator tracking"""
        exception = serializer.save(created_by=self.request.user)
        
        # Track exception creation activity
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Created time rule exception: {exception.name}',
            details={
                'exception_id': str(exception.id),
                'exception_type': exception.exception_type,
                'exception_name': exception.name,
                'start_datetime': exception.start_datetime.isoformat(),
                'end_datetime': exception.end_datetime.isoformat()
            }
        )
    
    def perform_update(self, serializer):
        """Update time rule exception with activity tracking"""
        old_exception = self.get_object()
        old_name = old_exception.name
        old_is_active = old_exception.is_active
        
        exception = serializer.save()
        
        # Track exception update activity
        changes = []
        if old_name != exception.name:
            changes.append(f'name: {old_name} → {exception.name}')
        if old_is_active != exception.is_active:
            changes.append(f'active: {old_is_active} → {exception.is_active}')
        
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Updated time rule exception: {exception.name}',
            details={
                'exception_id': str(exception.id),
                'changes': changes
            }
        )
    
    def perform_destroy(self, instance):
        """Delete time rule exception with activity tracking"""
        UserActivity.objects.create(
            user=self.request.user,
            activity_type='admin_action',
            description=f'Deleted time rule exception: {instance.name}',
            details={
                'exception_id': str(instance.id),
                'exception_name': instance.name,
                'exception_type': instance.exception_type
            }
        )
        instance.delete()
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a time rule exception"""
        exception = self.get_object()
        
        if exception.approved_by:
            return Response(
                {'error': 'Exception is already approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        exception.approved_by = request.user
        exception.approved_at = timezone.now()
        exception.save()
        
        # Track approval activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='admin_action',
            description=f'Approved time rule exception: {exception.name}',
            details={
                'exception_id': str(exception.id),
                'exception_name': exception.name
            }
        )
        
        serializer = self.get_serializer(exception)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active_now(self, request):
        """Get exceptions that are currently active"""
        now = timezone.now()
        active_exceptions = self.get_queryset().filter(
            is_active=True,
            start_datetime__lte=now,
            end_datetime__gte=now
        )
        
        serializer = self.get_serializer(active_exceptions, many=True)
        return Response({
            'active_exceptions': serializer.data,
            'count': active_exceptions.count(),
            'current_time': now
        })
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming exceptions"""
        now = timezone.now()
        upcoming_exceptions = self.get_queryset().filter(
            is_active=True,
            start_datetime__gt=now
        ).order_by('start_datetime')[:10]
        
        serializer = self.get_serializer(upcoming_exceptions, many=True)
        return Response({
            'upcoming_exceptions': serializer.data,
            'count': upcoming_exceptions.count()
        })


class AccessoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing device accessories"""
    queryset = Accessory.objects.all()
    serializer_class = AccessorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Filter accessories based on query parameters"""
        queryset = Accessory.objects.select_related('device', 'location')

        # Filter by device
        device_id = self.request.query_params.get('device', None)
        if device_id:
            queryset = queryset.filter(device_id=device_id)

        # Filter by location
        location_id = self.request.query_params.get('location', None)
        if location_id:
            queryset = queryset.filter(location_id=location_id)

        # Filter by active status
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        return queryset

    @action(detail=False, methods=['get'])
    def by_device(self, request):
        """Get accessories grouped by device"""
        device_accessories = Accessory.objects.filter(
            is_active=True
        ).select_related('device', 'location').values(
            'device__id', 'device__name', 'device__category__name'
        ).annotate(
            accessory_count=Count('id')
        ).order_by('device__name')

        return Response({
            'device_accessories': list(device_accessories),
            'total_accessories': Accessory.objects.filter(is_active=True).count()
        })