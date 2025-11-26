"""
Device utility functions
Shared utilities for device management across views and admin
"""
from django.utils import timezone


def recalculate_device_status(device):
    """
    Recalculate and update device status based on approved reservations.
    
    Logic:
    - If there's an approved reservation currently in progress (start_time <= now <= end_time): 'in_use'
    - Else if there's an approved reservation in the future: 'reserved'
    - Else: 'available'
    
    Args:
        device: Device instance to update
    
    Returns:
        str: The new status that was set
    """
    now = timezone.now()
    
    try:
        # Check if device is currently in use
        in_use = device.reservations.filter(
            status='approved',
            start_time__lte=now,
            end_time__gte=now
        ).exists()
        
        if in_use:
            new_status = 'in_use'
        else:
            # Check if device has upcoming reservations
            has_upcoming = device.reservations.filter(
                status='approved',
                start_time__gt=now
            ).exists()
            new_status = 'reserved' if has_upcoming else 'available'
        
        # Only update if status changed
        if device.status != new_status:
            device.status = new_status
            device.save(update_fields=['status'])
        
        return new_status
    except Exception as e:
        # Log error but don't raise to avoid breaking the main operation
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error recalculating device status for {device.id}: {str(e)}")
        return device.status
