"""
Time validation utilities for the Enhanced Reservation System
"""
from django.utils import timezone
from datetime import timedelta
from .models import BusinessTimeRule, Reservation, EnhancedReservation


class TimeValidationError(Exception):
    """Custom exception for time validation errors"""
    pass


def validate_24_hour_limit(start_time, end_time):
    """
    Validate that reservation is within 7-day advance booking limit
    """
    now = timezone.now()
    
    # Check if start time is in the past
    if start_time <= now:
        raise TimeValidationError("Reservation start time cannot be in the past")
    
    # Check if start time is beyond 7 days in advance
    max_advance_time = now + timedelta(days=7)
    if start_time > max_advance_time:
        raise TimeValidationError("Reservations cannot be made more than 7 days in advance")
    
    # Check if end time is after start time
    if end_time <= start_time:
        raise TimeValidationError("End time must be after start time")


def validate_business_hours(start_time, end_time, device=None, venue=None):
    """
    Validate that reservation is within business hours
    """
    validator = BusinessHoursValidator()
    validator.validate(start_time, end_time, device, venue)


def validate_time_conflicts(start_time, end_time, device=None, venue=None, exclude_reservation=None):
    """
    Validate that there are no time conflicts with existing reservations
    """
    validator = ConflictValidator()
    validator.validate(start_time, end_time, device, venue, exclude_reservation)


class BusinessHoursValidator:
    """Validator for business hours rules"""
    
    def validate(self, start_time, end_time, device=None, venue=None):
        """
        Validate that the time period is within allowed business hours
        """
        # Get applicable business time rules
        applicable_rules = self._get_applicable_rules(start_time, device, venue)
        
        for rule in applicable_rules:
            if not rule.allows_reservations:
                raise TimeValidationError(
                    f"Reservations are not allowed during {rule.name}"
                )
            
            # Check time restrictions
            if rule.start_time and rule.end_time:
                if not self._is_time_within_range(start_time.time(), rule.start_time, rule.end_time):
                    raise TimeValidationError(
                        f"Reservation start time is outside business hours ({rule.start_time} - {rule.end_time})"
                    )
                
                if not self._is_time_within_range(end_time.time(), rule.start_time, rule.end_time):
                    raise TimeValidationError(
                        f"Reservation end time is outside business hours ({rule.start_time} - {rule.end_time})"
                    )
            
            # Check weekday restrictions
            if rule.is_recurring and rule.weekdays:
                if start_time.weekday() not in rule.weekdays:
                    raise TimeValidationError(
                        f"Reservations are not allowed on this day of the week"
                    )
    
    def _get_applicable_rules(self, datetime_obj, device=None, venue=None):
        """Get applicable business time rules for the given datetime and resources"""
        rules = BusinessTimeRule.objects.filter(is_active=True)
        
        applicable_rules = []
        for rule in rules:
            if rule.is_applicable_on_date(datetime_obj.date()):
                if rule.is_applicable_at_time(datetime_obj.time()):
                    if device and rule.is_applicable_for_device(device):
                        applicable_rules.append(rule)
                    elif venue and rule.is_applicable_for_venue(venue):
                        applicable_rules.append(rule)
                    elif rule.applies_to_all_devices and rule.applies_to_all_venues:
                        applicable_rules.append(rule)
        
        return applicable_rules
    
    def _is_time_within_range(self, time_obj, start_time, end_time):
        """Check if time is within the given range, handling overnight ranges"""
        if start_time <= end_time:
            return start_time <= time_obj <= end_time
        else:
            # Overnight range (e.g., 22:00 to 06:00)
            return time_obj >= start_time or time_obj <= end_time


class ConflictValidator:
    """Validator for time conflicts with existing reservations"""
    
    def validate(self, start_time, end_time, device=None, venue=None, exclude_reservation=None):
        """
        Validate that there are no conflicts with existing reservations
        """
        conflicts = []
        
        if device:
            device_conflicts = self._check_device_conflicts(
                device, start_time, end_time, exclude_reservation
            )
            conflicts.extend(device_conflicts)
        
        if venue:
            venue_conflicts = self._check_venue_conflicts(
                venue, start_time, end_time, exclude_reservation
            )
            conflicts.extend(venue_conflicts)
        
        if conflicts:
            conflict_messages = [conflict['message'] for conflict in conflicts]
            raise TimeValidationError(
                f"Time conflicts detected: {'; '.join(conflict_messages)}"
            )
    
    def _check_device_conflicts(self, device, start_time, end_time, exclude_reservation=None):
        """Check for device conflicts"""
        conflicts = []
        
        # Get overlapping reservations for this device
        # Only check approved and pending reservations (exclude completed, cancelled, rejected, no_show)
        overlapping_reservations = Reservation.objects.filter(
            device=device,
            status__in=['approved', 'pending'],
            start_time__lt=end_time,
            end_time__gt=start_time
        )
        
        if exclude_reservation:
            overlapping_reservations = overlapping_reservations.exclude(id=exclude_reservation.id)
        
        for reservation in overlapping_reservations:
            conflicts.append({
                'type': 'device_conflict',
                'message': f"Device {device.name} is already reserved from {reservation.start_time} to {reservation.end_time}",
                'reservation': reservation
            })
        
        return conflicts
    
    def _check_venue_conflicts(self, venue, start_time, end_time, exclude_reservation=None):
        """Check for venue conflicts"""
        conflicts = []
        
        # Get overlapping enhanced reservations for this venue
        # Only check approved and pending reservations (exclude completed, cancelled, rejected, no_show)
        overlapping_enhanced = EnhancedReservation.objects.filter(
            venue=venue,
            reservation__status__in=['approved', 'pending'],
            reservation__start_time__lt=end_time,
            reservation__end_time__gt=start_time
        ).select_related('reservation')
        
        if exclude_reservation:
            overlapping_enhanced = overlapping_enhanced.exclude(reservation_id=exclude_reservation.id)
        
        # Check if venue capacity is exceeded
        current_count = overlapping_enhanced.count()
        if current_count >= venue.capacity:
            conflicts.append({
                'type': 'venue_conflict',
                'message': f"Venue {venue.name} is at capacity ({current_count}/{venue.capacity}) during the requested time",
                'venue': venue
            })
        
        return conflicts