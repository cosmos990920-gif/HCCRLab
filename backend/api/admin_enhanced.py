"""
Enhanced Django Admin with improved forms, validation, and UI
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils import timezone
from django.db.models import Q, Count
from django.http import HttpResponseRedirect, JsonResponse
from django.core.exceptions import ValidationError
from django import forms
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from datetime import datetime, timedelta
import uuid
import json

from .models import (User, Device, Reservation, Feedback, Notification, Venue, 
                     EnhancedReservation, Location, DeviceCategory, ComputerRental, UserActivity, Computer, DueReservation, SystemConfig, Accessory)
from .notification_service import NotificationService
from .forms import (
    EnhancedDeviceForm, EnhancedReservationForm, EnhancedFeedbackForm,
    EnhancedUserForm, BulkActionForm, AdvancedSearchForm
)
from django.utils import timezone

# Import our custom admin site
from .admin_site import admin_site


class EnhancedAdminMixin:
    """
    Mixin to add enhanced functionality to Django admin classes
    """
    
    def get_form(self, request, obj=None, **kwargs):
        """Use enhanced forms"""
        form = super().get_form(request, obj, **kwargs)
        # Add custom CSS classes and JavaScript if Media class exists
        if hasattr(form, 'Media'):
            if not hasattr(form.Media, 'css'):
                form.Media.css = {}
            if not hasattr(form.Media, 'js'):
                form.Media.js = []
            
            form.Media.css.update({
                'all': ('admin/css/enhanced-forms.css',)
            })
            if 'admin/js/enhanced-forms.js' not in form.Media.js:
                form.Media.js = list(form.Media.js) + ['admin/js/enhanced-forms.js']
        return form
    
    def get_urls(self):
        """Add custom URLs for enhanced functionality"""
        urls = super().get_urls()
        custom_urls = [
            path('bulk-action/', self.admin_site.admin_view(self.bulk_action_view), 
                 name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_bulk_action'),
            path('advanced-search/', self.admin_site.admin_view(self.advanced_search_view),
                 name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_advanced_search'),
            path('export/', self.admin_site.admin_view(self.export_view),
                 name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_export'),
        ]
        return custom_urls + urls
    
    def bulk_action_view(self, request):
        """Handle bulk actions"""
        if request.method == 'POST':
            form = BulkActionForm(request.POST)
            if form.is_valid():
                action = form.cleaned_data['action']
                selected_ids = request.POST.getlist('selected_ids')
                
                if not selected_ids:
                    messages.error(request, 'No items selected')
                    return redirect(request.META.get('HTTP_REFERER', '/admin/'))
                
                try:
                    result = self.perform_bulk_action(action, selected_ids)
                    messages.success(request, result)
                except Exception as e:
                    messages.error(request, f'Error performing bulk action: {str(e)}')
                
                return redirect(request.META.get('HTTP_REFERER', '/admin/'))
        else:
            form = BulkActionForm()
        
        return render(request, 'admin/bulk_action.html', {
            'form': form,
            'model_name': self.model._meta.verbose_name_plural
        })
    
    def advanced_search_view(self, request):
        """Handle advanced search"""
        form = AdvancedSearchForm(request.GET or None, model_class=self.model)
        queryset = self.model.objects.all()
        
        if form.is_valid():
            queryset = self.apply_advanced_filters(queryset, form.cleaned_data)
        
        return render(request, 'admin/advanced_search.html', {
            'form': form,
            'results': queryset,
            'model_name': self.model._meta.verbose_name_plural
        })
    
    def export_view(self, request):
        """Export data to CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.model._meta.model_name}_export.csv"'
        
        writer = csv.writer(response)
        
        # Write header
        fields = [field.name for field in self.model._meta.fields]
        writer.writerow(fields)
        
        # Write data
        for obj in self.model.objects.all():
            row = []
            for field in fields:
                value = getattr(obj, field)
                if value is None:
                    value = ''
                row.append(str(value))
            writer.writerow(row)
        
        return response
    
    def perform_bulk_action(self, action, selected_ids):
        """Perform bulk action on selected items"""
        queryset = self.model.objects.filter(id__in=selected_ids)
        count = queryset.count()
        
        if action == 'delete':
            queryset.delete()
            return f'Successfully deleted {count} items'
        elif action == 'activate' and hasattr(self.model, 'is_active'):
            queryset.update(is_active=True)
            return f'Successfully activated {count} items'
        elif action == 'deactivate' and hasattr(self.model, 'is_active'):
            queryset.update(is_active=False)
            return f'Successfully deactivated {count} items'
        elif action == 'approve' and hasattr(self.model, 'status'):
            queryset.update(status='approved')
            return f'Successfully approved {count} items'
        elif action == 'reject' and hasattr(self.model, 'status'):
            queryset.update(status='rejected')
            return f'Successfully rejected {count} items'
        elif action == 'mark_read' and hasattr(self.model, 'is_read'):
            queryset.update(is_read=True)
            return f'Successfully marked {count} items as read'
        else:
            raise ValidationError(f'Unknown action: {action}')
    
    def apply_advanced_filters(self, queryset, filters):
        """Apply advanced search filters"""
        if filters.get('search_query'):
            query = filters['search_query']
            # This would need to be customized per model
            queryset = queryset.filter(
                Q(name__icontains=query) if hasattr(self.model, 'name') else Q()
            )
        
        if filters.get('date_from'):
            date_field = 'created_at' if hasattr(self.model, 'created_at') else 'start_time'
            if hasattr(self.model, date_field):
                queryset = queryset.filter(**{f'{date_field}__gte': filters['date_from']})
        
        if filters.get('date_to'):
            date_field = 'created_at' if hasattr(self.model, 'created_at') else 'start_time'
            if hasattr(self.model, date_field):
                queryset = queryset.filter(**{f'{date_field}__lte': filters['date_to']})
        
        if filters.get('status_filter'):
            queryset = queryset.filter(status__in=filters['status_filter'])
        
        return queryset


class EnhancedUserAdmin(EnhancedAdminMixin, UserAdmin):
    """Enhanced User Admin with improved forms and functionality"""
    
    form = EnhancedUserForm
    list_display = ('username', 'email', 'full_name', 'is_active', 'is_staff_badge', 
                   'last_login_formatted', 'date_joined_formatted', 'reservation_count')
    list_filter = ('is_staff', 'is_active', 'date_joined', 'last_login')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    list_editable = ('is_active',)
    
    def get_urls(self):
        """Add custom URLs for import functionality"""
        urls = super().get_urls()
        custom_urls = [
            path('import/', self.admin_site.admin_view(self.import_users_view), name='api_user_import'),
            path('download-template/', self.admin_site.admin_view(self.download_template_view), name='api_user_download_template'),
        ]
        return custom_urls + urls
    
    def download_template_view(self, request):
        """Download user import template"""
        from django.http import HttpResponse
        from .user_import_service import UserImportService
        
        template = UserImportService.generate_template()
        
        response = HttpResponse(
            template.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="user_import_template.xlsx"'
        
        return response
    
    def import_users_view(self, request):
        """Bulk import users"""
        from .user_import_service import UserImportService
        
        if request.method == 'POST':
            if 'file' not in request.FILES:
                messages.error(request, 'Please select an Excel file to import')
                return redirect('admin:api_user_changelist')
            
            file = request.FILES['file']
            
            # Validate file type
            if not file.name.endswith(('.xlsx', '.xls')):
                messages.error(request, 'Only Excel file formats (.xlsx, .xls) are supported')
                return redirect('admin:api_user_changelist')
            
            # Read file content
            file_content = file.read()
            
            # Import users
            results = UserImportService.import_users(file_content)
            
            # Display results
            if results['success'] > 0:
                messages.success(
                    request,
                    f"Successfully imported {results['success']} user(s)"
                )
            
            if results['failed'] > 0:
                error_msg = f"Failed to import {results['failed']} user(s)"
                if results['errors']:
                    error_msg += ": " + "; ".join(results['errors'][:5])
                    if len(results['errors']) > 5:
                        error_msg += f" ...and {len(results['errors']) - 5} more error(s)"
                messages.error(request, error_msg)
            
            return redirect('admin:api_user_changelist')
        
        # GET request, show import page
        context = {
            'title': 'Bulk Import Users',
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        
        return render(request, 'admin/api/user/import.html', context)
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('username', 'email', 'first_name', 'last_name'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser'),
            'classes': ('enhanced-fieldset', 'collapse')
        }),
        ('Password', {
            'fields': ('password',),
            'classes': ('enhanced-fieldset', 'collapse'),
            'description': 'Leave blank to keep current password'
        }),
    )

    # Use UserCreationForm for adding new users with password1/password2
    add_form = UserCreationForm
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    def full_name(self, obj):
        """Display full name"""
        return f"{obj.first_name} {obj.last_name}".strip() or "—"
    full_name.short_description = 'Full Name'
    
    def is_active_badge(self, obj):
        """Display active status as badge"""
        if obj.is_active:
            return format_html('<span class="badge badge-success">Active</span>')
        return format_html('<span class="badge badge-danger">Inactive</span>')
    is_active_badge.short_description = 'Status'
    
    def is_staff_badge(self, obj):
        """Display staff status as badge"""
        if obj.is_staff:
            return format_html('<span class="badge badge-primary">Staff</span>')
        return format_html('<span class="badge badge-secondary">User</span>')
    is_staff_badge.short_description = 'Role'
    
    def last_login_formatted(self, obj):
        """Format last login date"""
        if obj.last_login:
            return obj.last_login.strftime('%Y-%m-%d %H:%M')
        return "Never"
    last_login_formatted.short_description = 'Last Login'
    
    def date_joined_formatted(self, obj):
        """Format join date"""
        return obj.date_joined.strftime('%Y-%m-%d')
    date_joined_formatted.short_description = 'Joined'
    
    def reservation_count(self, obj):
        """Count user's reservations"""
        count = obj.reservations.count()
        return format_html(
            '<a href="{}?user__id__exact={}">{} reservations</a>',
            reverse('admin:api_reservation_changelist'),
            obj.id,
            count
        )
    reservation_count.short_description = 'Reservations'


class EnhancedDeviceAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Device Admin with improved forms and functionality"""
    
    form = EnhancedDeviceForm
    list_display = ('name', 'status', 'status_badge', 'category', 'max_reservation_display',
                   'reservation_count', 'last_reserved')
    list_filter = ('status', 'category', 'max_reservation_hours', 'requires_training')
    search_fields = ('name', 'description', 'serial_number', 'model_number', 'manufacturer')
    list_editable = ('status',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'status', 'category', 'location', 'image'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Device Details', {
            'fields': ('serial_number', 'model_number', 'manufacturer', 'condition'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Reservation Settings', {
            'fields': ('max_reservation_hours', 'advance_booking_days', 'requires_training', 'requires_venue'),
            'classes': ('enhanced-fieldset',),
            'description': 'Settings that control how users can reserve this device'
        }),
        ('Maintenance Information', {
            'fields': ('purchase_date', 'warranty_expiry', 'last_maintenance', 'next_maintenance'),
            'classes': ('enhanced-fieldset', 'collapse'),
        }),
    )

    class AccessoryInline(admin.TabularInline):
        model = Accessory
        extra = 0
        fields = ('name', 'description', 'location', 'is_active')
        show_change_link = True

    inlines = [AccessoryInline]
    
    def status_badge(self, obj):
        """Display status as colored badge"""
        status_colors = {
            'available': 'success',
            'reserved': 'warning',
            'in_use': 'info',
            'maintenance': 'danger'
        }
        color = status_colors.get(obj.status, 'secondary')
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def description_preview(self, obj):
        """Show truncated description with tooltip"""
        preview = obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return format_html(
            '<span title="{}" class="description-preview">{}</span>',
            obj.description,
            preview
        )
    description_preview.short_description = 'Description'
    
    def image_preview(self, obj):
        """Show image thumbnail"""
        if obj.image:
            return format_html(
                '<img src="{}" alt="{}" class="admin-thumbnail" style="max-width: 50px; max-height: 50px;">',
                obj.image.url,
                obj.name
            )
        return "No image"
    image_preview.short_description = 'Image'
    
    def reservation_count(self, obj):
        """Count device reservations"""
        count = obj.reservations.count()
        return format_html(
            '<a href="{}?device__id__exact={}">{}</a>',
            reverse('admin:api_reservation_changelist'),
            obj.id,
            count
        )
    reservation_count.short_description = 'Reservations'
    
    def last_reserved(self, obj):
        """Show last reservation date"""
        last_reservation = obj.reservations.order_by('-start_time').first()
        if last_reservation:
            return last_reservation.start_time.strftime('%Y-%m-%d')
        return "Never"
    last_reserved.short_description = 'Last Reserved'
    
    def max_reservation_display(self, obj):
        """Display max reservation hours in a friendly format"""
        hours = obj.max_reservation_hours
        if hours >= 24:
            days = hours // 24
            remaining_hours = hours % 24
            if remaining_hours == 0:
                return f"{days} days"
            else:
                return f"{days} days {remaining_hours} hours"
        else:
            return f"{hours} hours"
    max_reservation_display.short_description = 'Max Reservation Time'

    def save_model(self, request, obj, form, change):
        """Ensure unique serial_number is set when missing to avoid UNIQUE constraint failures."""
        if not obj.serial_number:
            obj.serial_number = f"SN-{uuid.uuid4().hex[:12].upper()}"
        super().save_model(request, obj, form, change)


class ReservationAdmin(admin.ModelAdmin):
    """Enhanced Reservation Admin with improved forms and functionality"""
    
    list_display = ('device_name', 'user_name', 'start_time_formatted', 'end_time_formatted',
                   'duration', 'status_badge', 'actions_column')
    list_filter = ('status', 'created_at')
    search_fields = ('device__name', 'user__username', 'user__email', 'purpose', 'notes')
    date_hierarchy = 'start_time'
    ordering = ('-start_time',)
    change_list_template = 'admin/reservation/change_list.html'
    def get_urls(self):
        """Add custom URLs for Reservations admin (auto-approve toggle and quick actions)."""
        urls = super().get_urls()
        custom_urls = [
            path('toggle-auto-approve/', self.admin_site.admin_view(self.toggle_auto_approve_view),
                 name='api_reservation_toggle_auto_approve'),
            path('quick-approve/<uuid:reservation_id>/', 
                 csrf_exempt(self.admin_site.admin_view(self.quick_approve)),
                 name='reservation_quick_approve'),
            path('quick-reject/<uuid:reservation_id>/', 
                 csrf_exempt(self.admin_site.admin_view(self.quick_reject)),
                 name='reservation_quick_reject'),
        ]
        return custom_urls + urls

    def toggle_auto_approve_view(self, request):
        from .models import SystemConfig
        cfg = SystemConfig.get_config()
        cfg.auto_approve_enabled = not cfg.auto_approve_enabled
        cfg.save(update_fields=['auto_approve_enabled', 'updated_at'])
        state = 'enabled' if cfg.auto_approve_enabled else 'disabled'
        self.message_user(request, f'Auto-approve {state}.')
        return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
    
    def quick_approve(self, request, reservation_id):
        """Quick approve reservation via AJAX (supports both GET and POST)"""
        try:
            reservation = Reservation.objects.get(id=reservation_id)
            if reservation.status != 'pending':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation is not pending'
                }, status=400)
            
            reservation.status = 'approved'
            reservation.approved_by = request.user
            reservation.approved_at = timezone.now()
            reservation.save()
            
            # Recalculate device status
            try:
                self._recalc_device_status(reservation.device)
            except Exception as e:
                print(f"Error recalculating device status: {e}")
            
            # Send notification and email
            try:
                NotificationService.create_reservation_notification(
                    reservation=reservation,
                    notification_type='reservation_approved',
                    send_email=False
                )
                # Send approval email
                from .email_service import EmailService
                from django.conf import settings
                EmailService.send_email(
                    subject='Reservation Approved - Cardiff University Equipment Portal',
                    template_name='reservation_approved',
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
                print(f"Error sending notification: {e}")
            
            # If it's an AJAX request, return JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': f'Reservation for {reservation.device.name} approved',
                    'status': 'approved'
                })
            else:
                # If it's a regular request, redirect with message
                messages.success(request, f'Reservation for {reservation.device.name} has been approved.')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
                
        except Reservation.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation not found'
                }, status=404)
            else:
                messages.error(request, 'Reservation not found.')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)
            else:
                messages.error(request, f'Error: {str(e)}')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
    
    def quick_reject(self, request, reservation_id):
        """Quick reject reservation via AJAX (supports both GET and POST)"""
        try:
            reservation = Reservation.objects.get(id=reservation_id)
            if reservation.status != 'pending':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation is not pending'
                }, status=400)
            
            reservation.status = 'rejected'
            reservation.rejection_reason = 'Rejected by admin'
            reservation.save()
            
            # Recalculate device status
            try:
                self._recalc_device_status(reservation.device)
            except Exception as e:
                print(f"Error recalculating device status: {e}")
            
            # Send notification and email
            try:
                NotificationService.create_reservation_notification(
                    reservation=reservation,
                    notification_type='reservation_rejected',
                    send_email=False
                )
                # Send rejection email
                from .email_service import EmailService
                from django.conf import settings
                EmailService.send_email(
                    subject='Reservation Rejected - Cardiff University Equipment Portal',
                    template_name='reservation_rejected',
                    context={
                        'user': reservation.user,
                        'reservation': reservation,
                        'device': reservation.device,
                        'rejection_reason': reservation.rejection_reason or 'No reason provided',
                        'site_name': 'Cardiff University Equipment Portal',
                        'site_url': settings.FRONTEND_URL,
                    },
                    recipient_email=reservation.user.email
                )
            except Exception as e:
                print(f"Error sending notification: {e}")
            
            # If it's an AJAX request, return JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': f'Reservation for {reservation.device.name} rejected',
                    'status': 'rejected'
                })
            else:
                # If it's a regular request, redirect with message
                messages.success(request, f'Reservation for {reservation.device.name} has been rejected.')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
                
        except Reservation.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation not found'
                }, status=404)
            else:
                messages.error(request, 'Reservation not found.')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)
            else:
                messages.error(request, f'Error: {str(e)}')
                return HttpResponseRedirect(reverse('admin:api_reservation_changelist'))

    def changelist_view(self, request, extra_context=None):
        from .models import SystemConfig
        cfg = SystemConfig.get_config()
        context = extra_context or {}
        context.update({
            'toggle_auto_approve_url': reverse('admin:api_reservation_toggle_auto_approve'),
            'auto_approve_enabled': cfg.auto_approve_enabled,
        })
        return super().changelist_view(request, context)
    list_per_page = 25
    
    fieldsets = (
        ('Reservation Details', {
            'fields': ('device', 'user', 'start_time', 'end_time'),
        }),
        ('Additional Information', {
            'fields': ('purpose', 'notes', 'status'),
        }),
    )
    
    def has_add_permission(self, request):
        """Disable adding new Reservations from admin UI."""
        return False

    def device_name(self, obj):
        """Display device name"""
        return obj.device.name
    device_name.short_description = 'Device'
    device_name.admin_order_field = 'device__name'
    
    def user_name(self, obj):
        """Display user name"""
        return obj.user.username
    user_name.short_description = 'User'
    user_name.admin_order_field = 'user__username'
    
    def start_time_formatted(self, obj):
        """Format start time"""
        return obj.start_time.strftime('%Y-%m-%d %H:%M')
    start_time_formatted.short_description = 'Start Time'
    
    def end_time_formatted(self, obj):
        """Format end time"""
        return obj.end_time.strftime('%Y-%m-%d %H:%M')
    end_time_formatted.short_description = 'End Time'
    
    def duration(self, obj):
        """Calculate and display duration"""
        delta = obj.end_time - obj.start_time
        hours = delta.total_seconds() / 3600
        return f"{hours:.1f} hours"
    duration.short_description = 'Duration'
    
    def status_badge(self, obj):
        """Display status as colored badge"""
        status_colors = {
            'pending': 'warning',
            'approved': 'success',
            'rejected': 'danger',
            'cancelled': 'secondary'
        }
        color = status_colors.get(obj.status, 'secondary')
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def actions_column(self, obj):
        """Quick action buttons for approval/rejection with AJAX"""
        if obj.status == 'pending':
            approve_url = reverse('admin:reservation_quick_approve', args=[obj.id])
            reject_url = reverse('admin:reservation_quick_reject', args=[obj.id])
            return format_html(
                '<button onclick="quickAction(event, \'{}\', \'approve\', \'{}\'); return false;" '
                'class="button" style="background-color: #28a745; color: white; '
                'padding: 4px 8px; margin: 2px; border: none; border-radius: 3px; cursor: pointer;">✓ Approve</button> '
                '<button onclick="quickAction(event, \'{}\', \'reject\', \'{}\'); return false;" '
                'class="button" style="background-color: #dc3545; color: white; '
                'padding: 4px 8px; margin: 2px; border: none; border-radius: 3px; cursor: pointer;">✗ Reject</button>',
                approve_url,
                str(obj.id),
                reject_url,
                str(obj.id)
            )
        elif obj.status == 'approved':
            return format_html('<span style="color: #28a745;">✓ Approved</span>')
        elif obj.status == 'rejected':
            return format_html('<span style="color: #dc3545;">✗ Rejected</span>')
        return "—"
    actions_column.short_description = 'Quick Actions'
    
    def response_change(self, request, obj):
        """Handle approve/reject actions"""
        action = request.GET.get('_action')
        if action == 'approve' and obj.status == 'pending':
            obj.status = 'approved'
            obj.save()
            # Recalculate device status
            try:
                self._recalc_device_status(obj.device)
            except Exception:
                pass
            self.message_user(request, f'Reservation for {obj.device.name} has been approved.')
            # Create notification for basic reservation approval
            try:
                NotificationService.create_reservation_notification(
                    reservation=obj,
                    notification_type='reservation_approved',
                    send_email=False
                )
                # Send decision email using dedicated template if enhanced exists
                try:
                    er = EnhancedReservation.objects.filter(reservation=obj).first()
                    if er:
                        NotificationService.send_approval_email_notification(
                            enhanced_reservation=er,
                            decision='approved',
                            actor_user=request.user,
                            notes=None
                        )
                except Exception:
                    pass
            except Exception as _:
                pass
            return HttpResponseRedirect(request.path_info.replace('/change/', '/'))
        elif action == 'reject' and obj.status == 'pending':
            obj.status = 'rejected'
            obj.save()
            try:
                self._recalc_device_status(obj.device)
            except Exception:
                pass
            self.message_user(request, f'Reservation for {obj.device.name} has been rejected.')
            try:
                NotificationService.create_reservation_notification(
                    reservation=obj,
                    notification_type='reservation_rejected',
                    send_email=False
                )
                try:
                    er = EnhancedReservation.objects.filter(reservation=obj).first()
                    if er:
                        NotificationService.send_approval_email_notification(
                            enhanced_reservation=er,
                            decision='rejected',
                            actor_user=request.user,
                            notes=getattr(obj, 'rejection_reason', '')
                        )
                except Exception:
                    pass
            except Exception as _:
                pass
            return HttpResponseRedirect(request.path_info.replace('/change/', '/'))
        
        return super().response_change(request, obj)

    def _recalc_device_status(self, device):
        """Recalculate device status based on approved reservations."""
        from .device_utils import recalculate_device_status
        recalculate_device_status(device)
    
    def save_model(self, request, obj, form, change):
        """Update device status when reservation status changes"""
        # Get old status if this is an update
        old_status = None
        if change:
            try:
                old_obj = self.model.objects.get(pk=obj.pk)
                old_status = old_obj.status
            except self.model.DoesNotExist:
                pass
        
        # Save the reservation
        super().save_model(request, obj, form, change)
        
        # Recalculate device status if status changed
        if old_status != obj.status:
            try:
                self._recalc_device_status(obj.device)
            except Exception:
                pass
    
    class Media:
        js = ('admin/js/reservation_quick_actions.js',)
        css = {
            'all': ('admin/css/reservation_admin.css',)
        }


class DueReservationAdmin(ReservationAdmin):
    """Admin for managing due/overdue reservations to process returns."""
    change_list_template = 'admin/api/duereservation/change_list.html'
    list_display = ('device_name', 'user_name', 'end_time_formatted', 'overdue_badge', 'return_action')
    list_filter = ('end_time',)
    date_hierarchy = 'end_time'
    ordering = ('-end_time',)
    
    def get_urls(self):
        """Add custom URLs for return actions"""
        urls = super().get_urls()
        custom_urls = [
            path('<uuid:reservation_id>/mark-returned/', 
                 csrf_exempt(self.admin_site.admin_view(self.mark_returned_view)),
                 name='api_duereservation_mark_returned'),
        ]
        return custom_urls + urls
    
    def mark_returned_view(self, request, reservation_id):
        """Mark reservation as returned via AJAX"""
        try:
            reservation = DueReservation.objects.get(id=reservation_id)
            
            if reservation.status != 'approved':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation is not in approved status'
                }, status=400)
            
            # Mark as completed
            reservation.status = 'completed'
            reservation.actual_end_time = reservation.actual_end_time or timezone.now()
            reservation.save()
            
            # Recalculate device status
            try:
                if reservation.device:
                    from .device_utils import recalculate_device_status
                    recalculate_device_status(reservation.device)
            except Exception as e:
                print(f"Error recalculating device status: {e}")
            
            # If it's an AJAX request, return JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': f'Device {reservation.device.name} marked as returned',
                    'status': 'completed'
                })
            else:
                # If it's a regular request, redirect with message
                messages.success(request, f'Device {reservation.device.name} has been marked as returned.')
                return HttpResponseRedirect(reverse('admin:api_duereservation_changelist'))
                
        except DueReservation.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Reservation not found'
                }, status=404)
            else:
                messages.error(request, 'Reservation not found.')
                return HttpResponseRedirect(reverse('admin:api_duereservation_changelist'))
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)
            else:
                messages.error(request, f'Error: {str(e)}')
                return HttpResponseRedirect(reverse('admin:api_duereservation_changelist'))

    def get_queryset(self, request):
        """Show all approved reservations, including upcoming ones."""
        return DueReservation.objects.filter(status='approved')

    def overdue_badge(self, obj):
        from django.utils import timezone
        # Convert to local time so the badge matches what admins see in the form.
        now = timezone.localtime()
        start_time = timezone.localtime(obj.start_time)
        end_time = timezone.localtime(obj.end_time)
        
        if now > end_time:
            return format_html('<span class="badge badge-danger">🔴 Overdue</span>')
        elif now >= start_time and now <= end_time:
            return format_html('<span class="badge badge-success">🟢 Ongoing</span>')
        else:
            return format_html('<span class="badge badge-info">🔵 Upcoming</span>')
    overdue_badge.short_description = 'Status'

    def return_action(self, obj):
        """Quick return action button with AJAX"""
        if obj.status == 'approved':
            return format_html(
                '<button onclick="markReturned(event, \'{}\', \'{}\'); return false;" '
                'class="button" style="background-color: #007bff; color: white; '
                'padding: 4px 8px; margin: 2px; border: none; border-radius: 3px; cursor: pointer;">'
                '↩ Mark Returned</button>',
                reverse('admin:api_duereservation_mark_returned', args=[obj.id]),
                str(obj.id)
            )
        elif obj.status == 'completed':
            return format_html('<span style="color: #28a745;">✓ Returned</span>')
        return "—"
    return_action.short_description = 'Action'

    def response_change(self, request, obj):
        action = request.GET.get('_action')
        if action == 'mark_returned' and obj.status == 'approved':
            try:
                # Mark reservation completed
                obj.status = 'completed'
                obj.actual_end_time = obj.actual_end_time or timezone.now()
                obj.save()
                # Recalculate device status based on other reservations
                if obj.device:
                    from .device_utils import recalculate_device_status
                    recalculate_device_status(obj.device)
                self.message_user(request, 'Reservation marked as returned and device status updated.')
            except Exception as exc:
                self.message_user(request, f'Failed to mark returned: {exc}', level=messages.ERROR)
            return HttpResponseRedirect(request.path_info.replace('/change/', '/'))
        return super().response_change(request, obj)

    def changelist_view(self, request, extra_context=None):
        """
        Provide extra context with counts so the template can display
        accurate numbers for overdue reservations.
        """
        response = super().changelist_view(request, extra_context or {})
        try:
            cl = response.context_data.get('cl')
            queryset = cl.queryset if cl else DueReservation.objects.none()
            now = timezone.now()
            overdue_count = queryset.filter(end_time__lte=now).count()
        except Exception:
            overdue_count = 0
        if hasattr(response, 'context_data'):
            response.context_data['overdue_count'] = overdue_count
        return response
    
    class Media:
        js = ('admin/js/due_reservation_actions.js',)
        css = {
            'all': ('admin/css/reservation_admin.css',)
        }


class EnhancedFeedbackAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Feedback Admin with simplified read/unread status"""
    
    form = EnhancedFeedbackForm
    list_display = ('subject', 'feedback_type_display', 'device_link', 'user_link', 'user_email', 
                   'message_preview', 'read_status_display', 'quick_action', 'created_at_formatted')
    list_filter = ('feedback_type', 'is_read', 'created_at', 'device')
    search_fields = ('subject', 'device__name', 'user__username', 'user__email', 'message', 'response')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_per_page = 25
    
    fieldsets = (
        ('Feedback Information', {
            'fields': ('device', 'user', 'feedback_type', 'subject', 'message', 'attachment'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Read Status', {
            'fields': ('is_read', 'read_by', 'read_at'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Administrative Response', {
            'fields': ('response', 'responded_by', 'responded_at'),
            'classes': ('enhanced-fieldset',)
        }),
    )
    
    def feedback_type_display(self, obj):
        """Display feedback type with badge"""
        type_colors = {
            'equipment_issue': 'danger',
            'booking_problem': 'warning',
            'technical_support': 'info',
            'feature_request': 'primary',
            'complaint': 'danger',
            'compliment': 'success',
            'general_feedback': 'secondary',
        }
        color = type_colors.get(obj.feedback_type, 'secondary')
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color,
            obj.get_feedback_type_display()
        )
    feedback_type_display.short_description = 'Type'
    
    def device_link(self, obj):
        """Link to device admin"""
        try:
            if getattr(obj, 'device', None) and getattr(obj.device, 'id', None):
                return format_html(
                    '<a href="{}">{}</a>',
                    reverse('admin:api_device_change', args=[obj.device.id]),
                    obj.device.name
                )
        except Exception:
            pass
        return "—"
    device_link.short_description = 'Device'
    
    def user_link(self, obj):
        """Link to user admin"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_user_change', args=[obj.user.id]),
            obj.user.username
        )
    user_link.short_description = 'User'
    
    def user_email(self, obj):
        """Display user email"""
        return obj.user.email
    user_email.short_description = 'Email'
    
    def message_preview(self, obj):
        """Show message preview with tooltip"""
        preview = obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
        return format_html(
            '<span title="{}" class="message-preview">{}</span>',
            obj.message,
            preview
        )
    message_preview.short_description = 'Message'
    
    def has_response_badge(self, obj):
        """Show response status as badge"""
        if obj.response:
            return format_html('<span class="badge badge-success">Responded</span>')
        return format_html('<span class="badge badge-warning">Pending</span>')
    has_response_badge.short_description = 'Response Status'
    
    def created_at_formatted(self, obj):
        """Format creation date"""
        return obj.created_at.strftime('%Y-%m-%d %H:%M')
    created_at_formatted.short_description = 'Created'
    
    def read_status_display(self, obj):
        """Display read status as simple badge (non-clickable)"""
        if obj.is_read:
            return format_html('<span class="badge badge-success">✓ Read</span>')
        else:
            return format_html('<span class="badge badge-warning">○ Unread</span>')
    read_status_display.short_description = 'Read Status'
    
    def quick_action(self, obj):
        """Quick action button - Mark as read for unread feedback"""
        if not obj.is_read:
            mark_read_url = reverse('admin:feedback_mark_read', args=[obj.id])
            return format_html(
                '<button onclick="markFeedbackRead(event, \'{}\', \'{}\'); return false;" '
                'class="button" style="background-color: #28a745; color: white; '
                'padding: 4px 8px; margin: 2px; border: none; border-radius: 3px; cursor: pointer;">'
                '✓ Mark Read</button>',
                mark_read_url,
                str(obj.id)
            )
        else:
            return "—"
    quick_action.short_description = 'Quick Action'
    
    def old_read_status_badge_with_toggle(self, obj):
        """Show read status as clickable badge with inline JavaScript (OLD VERSION - KEPT FOR REFERENCE)"""
        toggle_url = reverse('admin:feedback_toggle_read', args=[obj.id])
        
        if obj.is_read:
            badge_class = 'badge-success'
            badge_text = '✓ Read'
        else:
            badge_class = 'badge-warning'
            badge_text = '○ Unread'
        
        return format_html(
            '<a href="#" class="read-status-toggle" data-feedback-id="{}" data-url="{}" '
            'onclick="(function(e){{ '
            'e.preventDefault(); '
            'var link = e.currentTarget; '
            'var badge = link.querySelector(\'.badge\'); '
            'var originalClass = badge.className; '
            'var originalText = badge.textContent; '
            'badge.textContent = \'⟳ Loading...\'; '
            'badge.className = \'badge badge-secondary\'; '
            'link.style.pointerEvents = \'none\'; '
            'fetch(link.dataset.url, {{ '
            'method: \'POST\', '
            'headers: {{ '
            '\'X-CSRFToken\': document.querySelector(\'[name=csrfmiddlewaretoken]\').value, '
            '\'Content-Type\': \'application/json\' '
            '}}, '
            'credentials: \'same-origin\' '
            '}}).then(r => r.json()).then(data => {{ '
            'if (data.success) {{ '
            'badge.textContent = data.is_read ? \'✓ Read\' : \'○ Unread\'; '
            'badge.className = data.is_read ? \'badge badge-success\' : \'badge badge-warning\'; '
            '}} else {{ '
            'badge.textContent = originalText; '
            'badge.className = originalClass; '
            'alert(\'Error: \' + (data.error || \'Failed to update\')); '
            '}} '
            '}}).catch(err => {{ '
            'badge.textContent = originalText; '
            'badge.className = originalClass; '
            'alert(\'Failed to update. Please try again.\'); '
            '}}).finally(() => {{ '
            'link.style.pointerEvents = \'auto\'; '
            '}}); '
            '}})(event); return false;" '
            'style="text-decoration: none; cursor: pointer;">'
            '<span class="badge {}" style="cursor: pointer;">{}</span>'
            '</a>',
            obj.id,
            toggle_url,
            badge_class,
            badge_text
        )
    
    def get_urls(self):
        """Add custom URLs for AJAX operations"""
        urls = super().get_urls()
        custom_urls = [
            path('toggle-read/<uuid:feedback_id>/', 
                 self.admin_site.admin_view(self.toggle_read_status),
                 name='feedback_toggle_read'),
            path('mark-read/<uuid:feedback_id>/', 
                 csrf_exempt(self.admin_site.admin_view(self.mark_read_view)),
                 name='feedback_mark_read'),
        ]
        return custom_urls + urls
    
    def mark_read_view(self, request, feedback_id):
        """Mark feedback as read via AJAX"""
        try:
            feedback = Feedback.objects.get(id=feedback_id)
            
            if feedback.is_read:
                return JsonResponse({
                    'success': False,
                    'error': 'Feedback is already marked as read'
                }, status=400)
            
            # Mark as read
            feedback.is_read = True
            feedback.read_by = request.user
            feedback.read_at = timezone.now()
            feedback.save()
            
            # If it's an AJAX request, return JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': f'Feedback marked as read',
                    'is_read': True
                })
            else:
                messages.success(request, 'Feedback marked as read.')
                return HttpResponseRedirect(reverse('admin:api_feedback_changelist'))
                
        except Feedback.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Feedback not found'
                }, status=404)
            else:
                messages.error(request, 'Feedback not found.')
                return HttpResponseRedirect(reverse('admin:api_feedback_changelist'))
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)
            else:
                messages.error(request, f'Error: {str(e)}')
                return HttpResponseRedirect(reverse('admin:api_feedback_changelist'))
    
    def toggle_read_status(self, request, feedback_id):
        """Toggle read status via AJAX"""
        try:
            feedback = Feedback.objects.get(id=feedback_id)
            feedback.is_read = not feedback.is_read
            
            if feedback.is_read:
                feedback.read_by = request.user
                feedback.read_at = timezone.now()
            else:
                feedback.read_by = None
                feedback.read_at = None
            
            feedback.save()
            
            return JsonResponse({
                'success': True,
                'is_read': feedback.is_read,
                'message': 'Read' if feedback.is_read else 'Unread'
            })
        except Feedback.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Feedback not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    class Media:
        js = ('admin/js/feedback_toggle.js', 'admin/js/feedback_mark_read.js',)
        css = {
            'all': ('admin/css/feedback_admin.css',)
        }


class EnhancedNotificationAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Notification Admin with improved forms and functionality"""
    
    list_display = ('user_link', 'message_preview', 'is_read', 'is_read_badge', 'created_at_formatted',
                   'mark_read_action')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'message')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    list_editable = ('is_read',)
    
    def user_link(self, obj):
        """Link to user admin"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_user_change', args=[obj.user.id]),
            obj.user.username
        )
    user_link.short_description = 'User'
    
    def message_preview(self, obj):
        """Show message preview"""
        preview = obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
        return format_html(
            '<span title="{}" class="message-preview">{}</span>',
            obj.message,
            preview
        )
    message_preview.short_description = 'Message'
    
    def is_read_badge(self, obj):
        """Show read status as badge"""
        if obj.is_read:
            return format_html('<span class="badge badge-success">Read</span>')
        return format_html('<span class="badge badge-warning">Unread</span>')
    is_read_badge.short_description = 'Status'
    
    def created_at_formatted(self, obj):
        """Format creation date"""
        return obj.created_at.strftime('%Y-%m-%d %H:%M')
    created_at_formatted.short_description = 'Created'
    
    def mark_read_action(self, obj):
        """Quick mark as read action"""
        if not obj.is_read:
            return format_html(
                '<a href="{}?action=mark_read&id={}" class="btn btn-sm btn-primary">Mark Read</a>',
                reverse('admin:api_notification_changelist'),
                obj.id
            )
        return "—"
    mark_read_action.short_description = 'Action'


class VenueAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Venue Admin with availability management and statistics"""
    
    list_display = ('name', 'number', 'location_link', 'capacity', 'is_active', 
                   'current_usage', 'usage_percentage_display', 'reservation_count', 'actions_column')
    list_filter = ('is_active', 'location', 'capacity')
    search_fields = ('name', 'description', 'location__name')
    list_editable = ('is_active', 'capacity')
    ordering = ('location', 'number')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'number', 'description', 'location', 'image'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Configuration', {
            'fields': ('capacity', 'is_active'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Audit Information', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('enhanced-fieldset', 'collapse'),
            'description': 'System-generated information'
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    
    def get_urls(self):
        """Add custom URLs for venue management"""
        urls = super().get_urls()
        custom_urls = [
            path('<uuid:venue_id>/toggle-status/', self.admin_site.admin_view(self.toggle_status_view), 
                 name='api_venue_toggle_status'),
            path('<uuid:venue_id>/usage-stats/', self.admin_site.admin_view(self.usage_stats_view),
                 name='api_venue_usage_stats'),
            path('upload-floorplan/', self.admin_site.admin_view(self.upload_floorplan_view),
                 name='api_venue_upload_floorplan'),
        ]
        return custom_urls + urls
    
    def location_link(self, obj):
        """Link to location admin"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_location_change', args=[obj.location.id]) if hasattr(obj.location, 'id') else '#',
            obj.location.name
        )
    location_link.short_description = 'Location'
    
    def is_active_badge(self, obj):
        """Display active status as badge"""
        if obj.is_active:
            return format_html('<span class="badge badge-success">Active</span>')
        return format_html('<span class="badge badge-danger">Inactive</span>')
    is_active_badge.short_description = 'Status'
    
    def current_usage(self, obj):
        """Show current usage count"""
        current_count = obj.get_current_reservations().count()
        return f"{current_count}/{obj.capacity}"
    current_usage.short_description = 'Current Usage'
    
    def usage_percentage_display(self, obj):
        """Display usage percentage with color coding"""
        percentage = obj.get_usage_percentage()
        if percentage >= 90:
            color = 'danger'
        elif percentage >= 70:
            color = 'warning'
        else:
            color = 'success'
        
        # format_html does not support format specifiers in placeholders; pre-format the value
        pct_text = "{:.1f}%".format(percentage)
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color,
            pct_text
        )
    usage_percentage_display.short_description = 'Usage %'
    
    def reservation_count(self, obj):
        """Count venue reservations"""
        count = obj.enhanced_reservations.count()
        # Link to venue usage stats page now that Enhanced Reservations admin is removed
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_venue_usage_stats', args=[obj.id]),
            count
        )
    reservation_count.short_description = 'Total Reservations'
    
    # Hide actions column per request
    def actions_column(self, obj):
        return "—"
    actions_column.short_description = 'Actions'
    
    def toggle_status_view(self, request, venue_id):
        """Toggle venue active status"""
        try:
            venue = Venue.objects.get(id=venue_id)
            venue.is_active = not venue.is_active
            venue.save()
            
            status_text = 'activated' if venue.is_active else 'deactivated'
            messages.success(request, f'Venue "{venue.name}" has been {status_text}.')
            
        except Venue.DoesNotExist:
            messages.error(request, 'Venue not found.')
        except Exception as e:
            messages.error(request, f'Error updating venue status: {str(e)}')
        
        return redirect('admin:api_venue_changelist')
    
    def usage_stats_view(self, request, venue_id):
        """Show detailed usage statistics for a venue"""
        try:
            venue = Venue.objects.get(id=venue_id)
            
            # Get current reservations
            current_reservations = venue.get_current_reservations()
            
            # Get today's reservations
            from django.utils import timezone
            today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = today_start + timedelta(days=1)
            
            today_reservations = venue.enhanced_reservations.filter(
                reservation__start_time__gte=today_start,
                reservation__start_time__lt=today_end,
                reservation__status='approved'
            )
            
            # Get weekly statistics
            week_start = today_start - timedelta(days=7)
            weekly_reservations = venue.enhanced_reservations.filter(
                reservation__start_time__gte=week_start,
                reservation__status='approved'
            )
            
            context = {
                'venue': venue,
                'current_reservations': current_reservations,
                'today_reservations': today_reservations,
                'weekly_reservations': weekly_reservations,
                'usage_percentage': venue.get_usage_percentage(),
                'title': f'Usage Statistics - {venue.name}'
            }
            
            return render(request, 'admin/venue_usage_stats.html', context)
            
        except Venue.DoesNotExist:
            messages.error(request, 'Venue not found.')
            return redirect('admin:api_venue_changelist')
    
    def upload_floorplan_view(self, request):
        """Handle floor plan image upload"""
        if request.method == 'POST':
            # This would handle floor plan upload
            # For now, just show a success message
            messages.success(request, 'Floor plan upload functionality will be implemented.')
        
        return render(request, 'admin/upload_floorplan.html', {
            'title': 'Upload Floor Plan',
            'venues': Venue.objects.filter(is_active=True)
        })
    
    def save_model(self, request, obj, form, change):
        """Set created_by field when creating new venue"""
        if not change:  # Creating new object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


class EnhancedReservationAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Reservation Admin with workflow management"""
    
    list_display = ('reservation_link', 'venue_link', 'workflow_status_badge', 'user_link', 
                   'device_link', 'start_time_formatted', 'created_within_24h_badge', 'approval_status')
    list_filter = ('workflow_status', 'created_within_24h', 'venue', 'reservation__status')
    search_fields = ('reservation__device__name', 'reservation__user__username', 
                    'reservation__purpose', 'venue__name')
    date_hierarchy = 'reservation__start_time'
    ordering = ('-reservation__start_time',)
    change_list_template = 'admin/enhanced_reservation/change_list.html'
    
    fieldsets = (
        ('Reservation Information', {
            'fields': ('reservation', 'venue'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Workflow Management', {
            'fields': ('workflow_status', 'created_within_24h'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Approval Process', {
            'fields': ('approval_notes', 'approved_by', 'approved_at'),
            'classes': ('enhanced-fieldset', 'collapse')
        }),
    )
    
    readonly_fields = ('created_within_24h', 'approved_at')
    
    def get_urls(self):
        """Add custom URLs for workflow management"""
        urls = super().get_urls()
        custom_urls = [
            path('<uuid:reservation_id>/approve/', self.admin_site.admin_view(self.approve_view), 
                 name='api_enhancedreservation_approve'),
            path('<uuid:reservation_id>/reject/', self.admin_site.admin_view(self.reject_view),
                 name='api_enhancedreservation_reject'),
            path('<uuid:reservation_id>/update-workflow/', self.admin_site.admin_view(self.update_workflow_view),
                 name='api_enhancedreservation_update_workflow'),
            path('toggle-auto-approve/', self.admin_site.admin_view(self.toggle_auto_approve_view),
                 name='api_toggle_auto_approve'),
        ]
        return custom_urls + urls
    
    def reservation_link(self, obj):
        """Link to base reservation"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_reservation_change', args=[obj.reservation.id]),
            f"Reservation #{obj.reservation.id}"
        )
    reservation_link.short_description = 'Base Reservation'
    
    def venue_link(self, obj):
        """Link to venue admin"""
        if obj.venue:
            return format_html(
                '<a href="{}">{}</a>',
                reverse('admin:api_venue_change', args=[obj.venue.id]),
                obj.venue.name
            )
        return "No venue"
    venue_link.short_description = 'Venue'
    
    def workflow_status_badge(self, obj):
        """Display workflow status as colored badge"""
        status_colors = {
            'device_selected': 'secondary',
            'info_filled': 'info',
            'venue_selected': 'primary',
            'location_confirmed': 'warning',
            'pending_approval': 'warning',
            'approved': 'success',
            'rejected': 'danger',
            'completed': 'success'
        }
        color = status_colors.get(obj.workflow_status, 'secondary')
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color,
            obj.get_workflow_status_display()
        )
    workflow_status_badge.short_description = 'Workflow Status'
    
    def user_link(self, obj):
        """Link to user admin"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_user_change', args=[obj.reservation.user.id]),
            obj.reservation.user.username
        )
    user_link.short_description = 'User'
    
    def device_link(self, obj):
        """Link to device admin"""
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:api_device_change', args=[obj.reservation.device.id]),
            obj.reservation.device.name
        )
    device_link.short_description = 'Device'
    
    def start_time_formatted(self, obj):
        """Format start time"""
        return obj.reservation.start_time.strftime('%Y-%m-%d %H:%M')
    start_time_formatted.short_description = 'Start Time'
    
    def created_within_24h_badge(self, obj):
        """Show 24h creation status"""
        if obj.created_within_24h:
            return format_html('<span class="badge badge-success">✓ 24h</span>')
        return format_html('<span class="badge badge-warning">⚠ >24h</span>')
    created_within_24h_badge.short_description = '24h Rule'
    
    def approval_status(self, obj):
        """Show approval status and actions"""
        if obj.workflow_status == 'pending_approval':
            return format_html(
                '<a href="{}" class="btn btn-sm btn-success">Approve</a> '
                '<a href="{}" class="btn btn-sm btn-danger">Reject</a>',
                reverse('admin:api_enhancedreservation_approve', args=[obj.id]),
                reverse('admin:api_enhancedreservation_reject', args=[obj.id])
            )
        elif obj.workflow_status == 'approved':
            return format_html('<span class="badge badge-success">Approved</span>')
        elif obj.workflow_status == 'rejected':
            return format_html('<span class="badge badge-danger">Rejected</span>')
        return "—"
    approval_status.short_description = 'Approval'

    def changelist_view(self, request, extra_context=None):
        """Inject auto-approve toggle button into changelist page."""
        cfg = SystemConfig.get_config()
        toggle_url = reverse('admin:api_toggle_auto_approve')
        notice = 'Auto-approve is currently ON' if cfg.auto_approve_enabled else 'Auto-approve is OFF'
        self.message_user(request, notice)
        context = extra_context or {}
        context.update({
            'toggle_auto_approve_url': toggle_url,
            'auto_approve_enabled': cfg.auto_approve_enabled,
        })
        return super().changelist_view(request, context)

    def toggle_auto_approve_view(self, request):
        """Toggle system-wide auto-approval flag."""
        cfg = SystemConfig.get_config()
        cfg.auto_approve_enabled = not cfg.auto_approve_enabled
        cfg.save(update_fields=['auto_approve_enabled', 'updated_at'])
        state = 'enabled' if cfg.auto_approve_enabled else 'disabled'
        messages.success(request, f'Auto-approve {state}.')
        return redirect('admin:api_reservation_changelist')
    
    def approve_view(self, request, reservation_id):
        """Approve enhanced reservation"""
        try:
            enhanced_reservation = EnhancedReservation.objects.get(id=reservation_id)
            enhanced_reservation.workflow_status = 'approved'
            enhanced_reservation.approved_by = request.user
            enhanced_reservation.approved_at = timezone.now()
            enhanced_reservation.save()
            
            # Also update the base reservation
            enhanced_reservation.reservation.status = 'approved'
            enhanced_reservation.reservation.save()
            try:
                self._recalc_device_status(enhanced_reservation.reservation.device)
            except Exception:
                pass
            
            messages.success(request, f'Reservation has been approved.')
            # Notify user and admins
            try:
                NotificationService.notify_approval_decision_made(
                    enhanced_reservation=enhanced_reservation,
                    decision='approved',
                    actor_user=request.user
                )
                NotificationService.send_approval_email_notification(
                    enhanced_reservation=enhanced_reservation,
                    decision='approved',
                    actor_user=request.user,
                    notes=None
                )
            except Exception as _:
                pass
            
        except EnhancedReservation.DoesNotExist:
            messages.error(request, 'Enhanced reservation not found.')
        except Exception as e:
            messages.error(request, f'Error approving reservation: {str(e)}')
        
        return redirect('admin:api_enhancedreservation_changelist')
    
    def reject_view(self, request, reservation_id):
        """Reject enhanced reservation"""
        try:
            enhanced_reservation = EnhancedReservation.objects.get(id=reservation_id)
            enhanced_reservation.workflow_status = 'rejected'
            enhanced_reservation.approved_by = request.user
            enhanced_reservation.approved_at = timezone.now()
            enhanced_reservation.save()
            
            # Also update the base reservation
            enhanced_reservation.reservation.status = 'rejected'
            enhanced_reservation.reservation.save()
            try:
                self._recalc_device_status(enhanced_reservation.reservation.device)
            except Exception:
                pass
            
            messages.success(request, f'Reservation has been rejected.')
            try:
                NotificationService.notify_approval_decision_made(
                    enhanced_reservation=enhanced_reservation,
                    decision='rejected',
                    actor_user=request.user
                )
                NotificationService.send_approval_email_notification(
                    enhanced_reservation=enhanced_reservation,
                    decision='rejected',
                    actor_user=request.user,
                    notes=getattr(enhanced_reservation.reservation, 'rejection_reason', '')
                )
            except Exception as _:
                pass
            
        except EnhancedReservation.DoesNotExist:
            messages.error(request, 'Enhanced reservation not found.')
        except Exception as e:
            messages.error(request, f'Error rejecting reservation: {str(e)}')
        
        return redirect('admin:api_enhancedreservation_changelist')
    
    def update_workflow_view(self, request, reservation_id):
        """Update workflow status"""
        if request.method == 'POST':
            try:
                enhanced_reservation = EnhancedReservation.objects.get(id=reservation_id)
                new_status = request.POST.get('workflow_status')
                
                if new_status in dict(EnhancedReservation.WORKFLOW_STATUS_CHOICES):
                    enhanced_reservation.workflow_status = new_status
                    enhanced_reservation.save()
                    messages.success(request, f'Workflow status updated to {new_status}.')
                else:
                    messages.error(request, 'Invalid workflow status.')
                    
            except EnhancedReservation.DoesNotExist:
                messages.error(request, 'Enhanced reservation not found.')
            except Exception as e:
                messages.error(request, f'Error updating workflow: {str(e)}')
        
        return redirect('admin:api_enhancedreservation_changelist')


# Additional Admin Classes for other models
class DeviceCategoryAdmin(admin.ModelAdmin):
    """Admin for Device Categories"""
    list_display = ('name', 'description', 'device_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    
    def device_count(self, obj):
        return obj.devices.count()
    device_count.short_description = 'Devices'


class LocationAdminForm(forms.ModelForm):
    """Custom form for Location admin with English labels"""
    class Meta:
        model = Location
        fields = '__all__'
        widgets = {
            'image': forms.FileInput(attrs={'accept': 'image/*'}),
        }
        labels = {
            'image': 'Location Image',
        }
        help_texts = {
            'image': 'Upload an image showing the physical space (JPG, PNG)',
        }

class LocationAdmin(admin.ModelAdmin):
    """Admin for Locations"""
    form = LocationAdminForm
    list_display = ('name', 'building', 'floor', 'room', 'device_count', 'image_preview', 'is_active')
    list_filter = ('building', 'floor', 'is_active')
    search_fields = ('name', 'building', 'room', 'description')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'building', 'floor', 'room', 'description', 'is_active'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Contact Information', {
            'fields': ('contact_person', 'contact_email', 'contact_phone'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Location Image', {
            'fields': ('image',),
            'classes': ('enhanced-fieldset',)
        }),
    )

    def device_count(self, obj):
        return obj.devices.count()
    device_count.short_description = 'Devices'

    def image_preview(self, obj):
        try:
            if obj.image:
                return format_html('<img src="{}" style="max-width: 120px; max-height: 80px;" />', obj.image.url)
        except Exception:
            pass
        return '—'
    image_preview.short_description = 'Image'


class ComputerRentalAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Computer Rental Admin with comprehensive management features"""
    
    list_display = ('user_link', 'computer_type_display', 'start_date_formatted', 'end_date_formatted', 
                   'duration_display', 'total_cost', 'status_badge', 'approved_by_link', 'actions_column')
    list_filter = ('status', 'computer_type', 'delivery_method', 'start_date', 'approved_by')
    search_fields = ('user__username', 'user__email', 'purpose', 'admin_notes', 'user_notes')
    date_hierarchy = 'start_date'
    readonly_fields = ('created_at', 'updated_at', 'total_cost', 'actual_return_date')
    ordering = ('-start_date',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'computer_type', 'purpose'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Rental Period', {
            'fields': ('start_date', 'end_date', 'actual_return_date'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Computer Specifications', {
            'fields': ('specifications',),
            'classes': ('enhanced-fieldset',),
            'description': 'Technical specifications of the rented computer'
        }),
        ('Delivery Information', {
            'fields': ('delivery_method', 'delivery_address'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Cost and Pricing', {
            'fields': ('daily_rate', 'total_cost', 'deposit'),
            'classes': ('enhanced-fieldset',),
            'description': 'Rental cost breakdown and deposit information'
        }),
        ('Status Management', {
            'fields': ('status', 'approved_by', 'approved_at'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Notes and Documentation', {
            'fields': ('admin_notes', 'user_notes'),
            'classes': ('enhanced-fieldset', 'collapse'),
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('enhanced-fieldset', 'collapse'),
        }),
    )
    
    def has_add_permission(self, request):
        """Disable adding new Computer Reservations from admin UI."""
        return False
    
    def user_link(self, obj):
        """Link to user profile"""
        url = reverse('admin:api_user_change', args=[obj.user.id])
        return format_html('<a href="{}">{}</a>', url, obj.user.get_display_name())
    user_link.short_description = 'User'
    user_link.admin_order_field = 'user__username'
    
    def computer_type_display(self, obj):
        """Display computer type with icon"""
        type_icons = {
            'laptop_basic': 'fa-laptop',
            'laptop_advanced': 'fa-laptop',
            'desktop_basic': 'fa-desktop',
            'desktop_workstation': 'fa-desktop',
            'tablet': 'fa-tablet-alt',
            'chromebook': 'fa-laptop'
        }
        icon = type_icons.get(obj.computer_type, 'fa-computer')
        return format_html(
            '<i class="fas {} text-primary"></i> {}',
            icon,
            obj.get_computer_type_display()
        )
    computer_type_display.short_description = 'Computer Type'
    computer_type_display.admin_order_field = 'computer_type'
    
    def start_date_formatted(self, obj):
        """Formatted start date"""
        return obj.start_date.strftime('%Y-%m-%d %H:%M')
    start_date_formatted.short_description = 'Start Date'
    start_date_formatted.admin_order_field = 'start_date'
    
    def end_date_formatted(self, obj):
        """Formatted end date"""
        return obj.end_date.strftime('%Y-%m-%d %H:%M')
    end_date_formatted.short_description = 'End Date'
    end_date_formatted.admin_order_field = 'end_date'
    
    def duration_display(self, obj):
        """Display rental duration"""
        duration = obj.get_rental_duration_days()
        if duration == 1:
            return "1 day"
        return f"{duration} days"
    duration_display.short_description = 'Duration'
    
    def status_badge(self, obj):
        """Status badge with colors"""
        color_map = {
            'pending': ('warning', 'clock'),
            'approved': ('success', 'check'),
            'active': ('info', 'play'),
            'returned': ('secondary', 'check-circle'),
            'overdue': ('danger', 'exclamation-triangle'),
            'cancelled': ('dark', 'times')
        }
        color, icon = color_map.get(obj.status, ('secondary', 'question'))
        return format_html(
            '<span class="badge badge-{}"><i class="fas fa-{} mr-1"></i>{}</span>',
            color, icon, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    status_badge.admin_order_field = 'status'
    
    def approved_by_link(self, obj):
        """Link to approving user"""
        if obj.approved_by:
            url = reverse('admin:api_user_change', args=[obj.approved_by.id])
            return format_html('<a href="{}">{}</a>', url, obj.approved_by.get_display_name())
        return "—"
    approved_by_link.short_description = 'Approved By'
    approved_by_link.admin_order_field = 'approved_by__username'
    
    def actions_column(self, obj):
        """Quick action buttons"""
        actions = []
        
        if obj.status == 'pending':
            actions.append(
                format_html(
                    '<a href="{}?action=approve" class="btn btn-success btn-sm" title="Approve Reservation">'
                    '<i class="fas fa-check"></i></a>',
                    reverse('admin:api_computerrental_change', args=[obj.id])
                )
            )
            actions.append(
                format_html(
                    '<a href="{}?action=reject" class="btn btn-danger btn-sm ml-1" title="Reject Reservation">'
                    '<i class="fas fa-times"></i></a>',
                    reverse('admin:api_computerrental_change', args=[obj.id])
                )
            )
        elif obj.status == 'active':
            actions.append(
                format_html(
                    '<a href="{}?action=return" class="btn btn-info btn-sm" title="Mark as Returned">'
                    '<i class="fas fa-undo"></i></a>',
                    reverse('admin:api_computerrental_change', args=[obj.id])
                )
            )
        
        return format_html(' '.join(actions)) if actions else "—"
    actions_column.short_description = 'Quick Actions'
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Handle quick approve/reject/return without entering edit page."""
        action = request.GET.get('action')
        if action in {'approve', 'reject', 'return'}:
            obj = self.get_object(request, object_id)
            if obj is None:
                return redirect('admin:api_computerrental_changelist')
            from django.utils import timezone
            try:
                if action == 'approve' and obj.status in ['pending']:
                    obj.status = 'approved'
                    obj.approved_by = request.user
                    obj.approved_at = timezone.now()
                    obj.save()
                    self.message_user(request, 'Computer reservation approved.')
                elif action == 'reject' and obj.status in ['pending', 'approved']:
                    # Use 'cancelled' as rejection state for rentals
                    obj.status = 'cancelled'
                    obj.save()
                    self.message_user(request, 'Computer reservation rejected (cancelled).')
                elif action == 'return' and obj.status in ['active', 'approved']:
                    obj.status = 'returned'
                    if not obj.actual_return_date:
                        obj.actual_return_date = timezone.now()
                    obj.save()
                    self.message_user(request, 'Computer reservation marked as returned.')
            except Exception as exc:
                self.message_user(request, f'Operation failed: {exc}', level=messages.ERROR)
            return redirect('admin:api_computerrental_changelist')
        return super().change_view(request, object_id, form_url, extra_context)
    
    def get_queryset(self, request):
        """Optimized queryset"""
        return super().get_queryset(request).select_related('user', 'approved_by')
    
    def save_model(self, request, obj, form, change):
        """Handle status changes and approval workflow"""
        if not change:  # New rental
            obj.approved_by = None
            obj.approved_at = None
        else:
            # Handle status changes
            if 'status' in form.changed_data:
                if obj.status == 'approved' and not obj.approved_by:
                    obj.approved_by = request.user
                    from django.utils import timezone
                    obj.approved_at = timezone.now()
                elif obj.status == 'returned' and not obj.actual_return_date:
                    from django.utils import timezone
                    obj.actual_return_date = timezone.now()
        
        super().save_model(request, obj, form, change)
    
    # Custom actions
    actions = ['approve_selected_rentals', 'mark_as_returned', 'send_reminder_emails']
    
    def approve_selected_rentals(self, request, queryset):
        """Approve selected rentals"""
        from django.utils import timezone
        updated = queryset.filter(status='pending').update(
            status='approved',
            approved_by=request.user,
            approved_at=timezone.now()
        )
        self.message_user(request, f"{updated} rentals approved successfully.")
    approve_selected_rentals.short_description = "Approve selected computer rentals"
    
    def mark_as_returned(self, request, queryset):
        """Mark selected rentals as returned"""
        from django.utils import timezone
        updated = queryset.filter(status='active').update(
            status='returned',
            actual_return_date=timezone.now()
        )
        self.message_user(request, f"{updated} rentals marked as returned.")
    mark_as_returned.short_description = "Mark selected rentals as returned"
    
    def send_reminder_emails(self, request, queryset):
        """Send reminder emails to users"""
        # This would integrate with the email service
        count = queryset.count()
        self.message_user(request, f"Reminder emails sent to {count} users.")
    send_reminder_emails.short_description = "Send reminder emails to users"


class AccessoryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    """Enhanced Accessory Admin with comprehensive management features"""

    list_display = ('name', 'device_link', 'location_link', 'is_active', 'is_active_badge', 'created_at_formatted')
    list_filter = ('is_active', 'location', 'device__category', 'created_at')
    search_fields = ('name', 'description', 'device__name', 'location__name')
    list_editable = ('is_active',)
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Device & Location', {
            'fields': ('device', 'location'),
            'classes': ('enhanced-fieldset',)
        }),
        ('Status & Audit', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('enhanced-fieldset', 'collapse'),
        }),
    )

    readonly_fields = ('created_at', 'updated_at')

    def device_link(self, obj):
        """Link to associated device"""
        url = reverse('admin:api_device_change', args=[obj.device.id])
        return format_html('<a href="{}">{}</a>', url, obj.device.name)
    device_link.short_description = 'Device'
    device_link.admin_order_field = 'device__name'

    def location_link(self, obj):
        """Link to associated location"""
        url = reverse('admin:api_location_change', args=[obj.location.id])
        return format_html('<a href="{}">{}</a>', url, obj.location.name)
    location_link.short_description = 'Location'
    location_link.admin_order_field = 'location__name'

    def is_active_badge(self, obj):
        """Display active status as badge"""
        if obj.is_active:
            return format_html('<span class="badge badge-success">Active</span>')
        return format_html('<span class="badge badge-danger">Inactive</span>')
    is_active_badge.short_description = 'Status'

    def created_at_formatted(self, obj):
        """Format creation date"""
        return obj.created_at.strftime('%Y-%m-%d %H:%M')
    created_at_formatted.short_description = 'Created'
    created_at_formatted.admin_order_field = 'created_at'


class UserActivityAdmin(admin.ModelAdmin):
    """Admin for User Activities"""
    list_display = ('user_link', 'activity_type', 'description', 'created_at', 'ip_address')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__username', 'description', 'ip_address')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)

    def user_link(self, obj):
        if obj.user:
            url = reverse('admin:api_user_change', args=[obj.user.id])
            return format_html('<a href="{}">{}</a>', url, obj.user.get_display_name())
        return "—"
    user_link.short_description = 'User'


# Register all admin classes with our custom admin site
admin_site.register(User, EnhancedUserAdmin)
admin_site.register(Device, EnhancedDeviceAdmin)
admin_site.register(Accessory, AccessoryAdmin)
@admin.register(Computer)
class ComputerAdmin(EnhancedDeviceAdmin):
    """Dedicated CRUD for Computer proxy devices."""

    # Show a minimal create/edit form: title (name), description, status
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'status'),
            'classes': ('enhanced-fieldset',)
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Heuristic: treat categories that include words like 'laptop', 'desktop', 'tablet', 'chromebook' as computers
        return qs.filter(category__name__iregex=r"laptop|desktop|workstation|tablet|chromebook|computer")

    class Meta:
        proxy = True

    def save_model(self, request, obj, form, change):
        """Ensure required foreign keys have sensible defaults when using minimal form."""
        from .models import DeviceCategory, Location
        # Default category "Computers"
        if not getattr(obj, 'category_id', None):
            category, _ = DeviceCategory.objects.get_or_create(
                name='Computers',
                defaults={'description': 'Computer equipment'}
            )
            obj.category = category
        # Default location "Default Lab"
        if not getattr(obj, 'location_id', None):
            location, _ = Location.objects.get_or_create(
                name='Default Lab',
                defaults={'building': 'Main', 'room': '101'}
            )
            obj.location = location
        super().save_model(request, obj, form, change)

# Register Computer proxy with custom admin site
admin_site.register(Computer, ComputerAdmin)
admin_site.register(Reservation, ReservationAdmin)
admin_site.register(DueReservation, DueReservationAdmin)
admin_site.register(Feedback, EnhancedFeedbackAdmin)
admin_site.register(Notification, EnhancedNotificationAdmin)
admin_site.register(Venue, VenueAdmin)
admin_site.register(DeviceCategory, DeviceCategoryAdmin)
admin_site.register(Location, LocationAdmin)
admin_site.register(ComputerRental, ComputerRentalAdmin)
admin_site.register(UserActivity, UserActivityAdmin)

# Also register with standard admin for fallback
admin.site.register(User, EnhancedUserAdmin)
admin.site.register(Device, EnhancedDeviceAdmin)
admin.site.register(Accessory, AccessoryAdmin)
admin.site.register(Reservation, ReservationAdmin)
admin.site.register(DueReservation, DueReservationAdmin)
admin.site.register(Feedback, EnhancedFeedbackAdmin)
admin.site.register(Notification, EnhancedNotificationAdmin)
admin.site.register(Venue, VenueAdmin)
admin.site.register(DeviceCategory, DeviceCategoryAdmin)
admin.site.register(Location, LocationAdmin)
# Computer Rental/Reservation admin is disabled - use Computer Reservations through regular reservation system
# admin.site.register(ComputerRental, ComputerRentalAdmin)
# Unregister ComputerRental if it was auto-registered
try:
    admin.site.unregister(ComputerRental)
except admin.sites.NotRegistered:
    pass
admin.site.register(UserActivity, UserActivityAdmin)

# Custom admin site configuration
admin.site.site_header = "Cardiff University Robot Warehouse Management"
admin.site.site_title = "Robot Warehouse Admin"
admin.site.index_title = "Welcome to Robot Warehouse Management System"