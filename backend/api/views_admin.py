"""
Admin-specific views for device management
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Reservation, EnhancedReservation, Device, SystemConfig
from .auto_return_service import AutoReturnService, ManualReturnService

@staff_member_required
def device_return_view(request):
    """
    Admin view for managing device returns
    Shows all active reservations that need to be returned
    """
    # Handle auto-return toggle
    if request.method == 'POST' and 'toggle_auto_return' in request.POST:
        config = SystemConfig.get_config()
        config.auto_return_enabled = not config.auto_return_enabled
        config.save()
        
        status = "enabled" if config.auto_return_enabled else "disabled"
        messages.success(request, f'Auto-return has been {status}')
        return redirect('device_return')
    
    # Handle grace period update
    if request.method == 'POST' and 'update_grace_period' in request.POST:
        try:
            grace_period = int(request.POST.get('grace_period', 30))
            if 0 <= grace_period <= 1440:  # 0-24 hours
                config = SystemConfig.get_config()
                config.auto_return_grace_period = grace_period
                config.save()
                messages.success(request, f'Grace period updated to {grace_period} minutes')
            else:
                messages.error(request, 'Grace period must be between 0 and 1440 minutes')
        except ValueError:
            messages.error(request, 'Invalid grace period value')
        return redirect('device_return')
    
    # Get all approved reservations that have started but not yet marked as completed
    # This includes both ongoing and overdue reservations that need to be returned
    now = timezone.now()
    active_reservations = Reservation.objects.filter(
        status='approved',
        start_time__lte=now  # Already started (includes both ongoing and overdue)
    ).select_related('device', 'user').order_by('end_time')
    
    # Build items list
    items = []
    
    for reservation in active_reservations:
        items.append({
            'type': 'reservation',
            'id': str(reservation.id),
            'device_name': reservation.device.name,
            'device_id': str(reservation.device.id),
            'user_name': reservation.user.get_display_name(),
            'user_email': reservation.user.email,
            'start_time': reservation.start_time,
            'end_time': reservation.end_time,
            'is_overdue': reservation.is_overdue(),
            'status': reservation.status,
            'purpose': reservation.purpose,
        })
    
    # Get auto-return status
    auto_return_status = AutoReturnService.get_auto_return_status()
    
    context = {
        'items': items,
        'total_count': len(items),
        'overdue_count': sum(1 for item in items if item['is_overdue']),
        'auto_return_status': auto_return_status,
    }
    
    return render(request, 'admin/device_return.html', context)


@staff_member_required
def confirm_device_return(request, item_type, item_id):
    """
    Confirm device return and mark as completed
    Uses the improved ManualReturnService for better handling
    """
    if request.method != 'POST':
        messages.error(request, 'Invalid request method')
        return redirect('device_return')
    
    try:
        if item_type == 'reservation':
            # Handle reservation using ManualReturnService
            reservation = get_object_or_404(Reservation, id=item_id)
            
            success = ManualReturnService.manual_return_device(reservation, request.user)
            
            if success:
                # Check if it was an early return
                early_return = reservation.actual_end_time < reservation.end_time
                early_text = " (early return)" if early_return else ""
                
                messages.success(
                    request, 
                    f'Device "{reservation.device.name}" returned successfully{early_text}. '
                    f'Device status updated to available.'
                )
            else:
                messages.error(request, 'Failed to process device return')
        else:
            messages.error(request, 'Invalid item type')
            
    except Exception as e:
        messages.error(request, f'Error processing return: {str(e)}')
    
    return redirect('device_return')


@staff_member_required
def process_auto_returns_now(request):
    """
    Manually trigger auto-return processing
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=405)
    
    try:
        results = AutoReturnService.process_auto_returns()
        
        return JsonResponse({
            'success': True,
            'message': f'Processed {results["processed"]} reservations: '
                      f'{results["success"]} successful, {results["failed"]} failed',
            'results': results
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@staff_member_required
def batch_return_all(request):
    """
    Batch-return every overdue reservation that has not been marked as completed.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=405)
    
    try:
        now = timezone.now()
        # Only include overdue reservations that are still active
        overdue_reservations = Reservation.objects.filter(
            status='approved',
            end_time__lte=now,
            actual_end_time__isnull=True
        ).select_related('device', 'user')
        
        results = {
            'processed': overdue_reservations.count(),
            'success': 0,
            'failed': 0,
            'details': []
        }
        
        if results['processed'] == 0:
            return JsonResponse({
                'success': True,
                'message': 'No overdue reservations need to be returned right now.',
                'results': results
            })
        
        for reservation in overdue_reservations:
            try:
                success = ManualReturnService.manual_return_device(reservation, request.user)
                if success:
                    results['success'] += 1
                    results['details'].append({
                        'reservation_id': str(reservation.id),
                        'device_name': reservation.device.name,
                        'user': reservation.user.username,
                        'status': 'success'
                    })
                else:
                    results['failed'] += 1
                    results['details'].append({
                        'reservation_id': str(reservation.id),
                        'device_name': reservation.device.name,
                        'user': reservation.user.username,
                        'status': 'failed'
                    })
            except Exception as e:
                results['failed'] += 1
                results['details'].append({
                    'reservation_id': str(reservation.id),
                    'device_name': reservation.device.name if reservation.device else 'Unknown',
                    'user': reservation.user.username if reservation.user else 'Unknown',
                    'status': 'error',
                    'error': str(e)
                })
        
        return JsonResponse({
            'success': True,
            'message': f'Batch return finished: {results["success"]} succeeded, {results["failed"]} failed.',
            'results': results
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
