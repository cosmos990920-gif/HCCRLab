"""
Time conflict detection and resolution services
"""
from django.utils import timezone
from datetime import timedelta
from .models import Reservation, EnhancedReservation, Venue, Device


class TimeConflictDetector:
    """Service for detecting time conflicts in reservations"""
    
    def check_device_conflicts(self, device, start_time, end_time, exclude_reservation=None):
        """
        Check for conflicts with existing device reservations
        """
        conflicts = []
        
        # Get overlapping reservations for this device
        # Only check approved and pending reservations (exclude completed, cancelled, rejected, no_show)
        overlapping_reservations = Reservation.objects.filter(
            device=device,
            status__in=['approved', 'pending'],
            start_time__lt=end_time,
            end_time__gt=start_time
        ).select_related('user')
        
        if exclude_reservation:
            overlapping_reservations = overlapping_reservations.exclude(id=exclude_reservation.id)
        
        for reservation in overlapping_reservations:
            conflicts.append({
                'type': 'device_conflict',
                'message': f"Device {device.name} is already reserved by {reservation.user.get_display_name()}",
                'start_time': reservation.start_time,
                'end_time': reservation.end_time,
                'reservation_id': str(reservation.id),
                'user': reservation.user.get_display_name()
            })
        
        return conflicts
    
    def check_venue_conflicts(self, venue, start_time, end_time, exclude_reservation=None):
        """
        Check for conflicts with existing venue reservations
        """
        conflicts = []
        
        # Get overlapping enhanced reservations for this venue
        # Only check approved and pending reservations (exclude completed, cancelled, rejected, no_show)
        overlapping_enhanced = EnhancedReservation.objects.filter(
            venue=venue,
            reservation__status__in=['approved', 'pending'],
            reservation__start_time__lt=end_time,
            reservation__end_time__gt=start_time
        ).select_related('reservation', 'reservation__user', 'reservation__device')
        
        if exclude_reservation:
            overlapping_enhanced = overlapping_enhanced.exclude(reservation_id=exclude_reservation.id)
        
        current_count = overlapping_enhanced.count()
        
        # Check if venue capacity would be exceeded
        if current_count >= venue.capacity:
            conflicts.append({
                'type': 'venue_conflict',
                'message': f"Venue {venue.name} is at capacity ({current_count}/{venue.capacity})",
                'venue_id': str(venue.id),
                'venue_name': venue.name,
                'capacity': venue.capacity,
                'current_reservations': current_count
            })
        
        return conflicts
    
    def check_all_conflicts(self, device_id=None, venue_id=None, start_time=None, end_time=None, exclude_reservation=None):
        """
        Check for all types of conflicts
        """
        all_conflicts = []
        
        if device_id:
            try:
                device = Device.objects.get(id=device_id)
                device_conflicts = self.check_device_conflicts(device, start_time, end_time, exclude_reservation)
                all_conflicts.extend(device_conflicts)
            except Device.DoesNotExist:
                all_conflicts.append({
                    'type': 'error',
                    'message': 'Device not found'
                })
        
        if venue_id:
            try:
                venue = Venue.objects.get(id=venue_id)
                venue_conflicts = self.check_venue_conflicts(venue, start_time, end_time, exclude_reservation)
                all_conflicts.extend(venue_conflicts)
            except Venue.DoesNotExist:
                all_conflicts.append({
                    'type': 'error',
                    'message': 'Venue not found'
                })
        
        return all_conflicts


class RealTimeConflictChecker:
    """Real-time conflict checking service"""
    
    def __init__(self):
        self.detector = TimeConflictDetector()
    
    def check_conflicts(self, device_id=None, venue_id=None, start_time=None, end_time=None, exclude_reservation=None):
        """
        Perform real-time conflict checking
        """
        conflicts = self.detector.check_all_conflicts(
            device_id=device_id,
            venue_id=venue_id,
            start_time=start_time,
            end_time=end_time,
            exclude_reservation=exclude_reservation
        )
        
        return {
            'has_conflicts': len(conflicts) > 0,
            'conflicts': conflicts,
            'checked_at': timezone.now().isoformat()
        }


class ConflictResolutionService:
    """Service for suggesting alternative times when conflicts occur"""
    
    def suggest_alternative_times(self, device=None, venue=None, preferred_start=None, duration_hours=2, max_suggestions=5):
        """
        Suggest alternative time slots when conflicts occur
        """
        alternatives = []
        
        if not preferred_start:
            preferred_start = timezone.now() + timedelta(hours=1)
        
        # Search for available slots within the next 7 days
        search_end = preferred_start + timedelta(days=7)
        current_time = preferred_start
        
        detector = TimeConflictDetector()
        
        while current_time < search_end and len(alternatives) < max_suggestions:
            end_time = current_time + timedelta(hours=duration_hours)
            
            # Check for conflicts
            conflicts = []
            if device:
                conflicts.extend(detector.check_device_conflicts(device, current_time, end_time))
            if venue:
                conflicts.extend(detector.check_venue_conflicts(venue, current_time, end_time))
            
            # If no conflicts, add as alternative
            if not conflicts:
                # Calculate a score based on how close it is to preferred time
                time_diff = abs((current_time - preferred_start).total_seconds())
                score = max(0, 100 - (time_diff / 3600))  # Score decreases with time difference
                
                alternatives.append({
                    'start_time': current_time.isoformat(),
                    'end_time': end_time.isoformat(),
                    'score': round(score, 2),
                    'time_diff_hours': round(time_diff / 3600, 1)
                })
            
            # Move to next hour
            current_time += timedelta(hours=1)
        
        # Sort by score (highest first)
        alternatives.sort(key=lambda x: x['score'], reverse=True)
        
        return alternatives[:max_suggestions]
    
    def get_next_available_slot(self, device=None, venue=None, after_time=None, duration_hours=2):
        """
        Get the next available time slot after the specified time
        """
        if not after_time:
            after_time = timezone.now()
        
        alternatives = self.suggest_alternative_times(
            device=device,
            venue=venue,
            preferred_start=after_time,
            duration_hours=duration_hours,
            max_suggestions=1
        )
        
        return alternatives[0] if alternatives else None