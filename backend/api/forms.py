"""
Django Admin Form Definitions
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User, Device, Reservation, Feedback, Notification

class EnhancedUserForm(UserChangeForm):
    """Enhanced user form"""
    
    class Meta:
        model = User
        fields = '__all__'
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }
        js = ('admin/js/enhanced-forms.js',)

class EnhancedDeviceForm(forms.ModelForm):
    """Enhanced device form"""
    
    class Meta:
        model = Device
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'specifications': forms.Textarea(attrs={'rows': 6}),
            'manual_url': forms.URLInput(attrs={'placeholder': 'https://...'}),
        }
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }
        js = ('admin/js/enhanced-forms.js',)

class EnhancedReservationForm(forms.ModelForm):
    """Enhanced reservation form"""
    
    class Meta:
        model = Reservation
        fields = '__all__'
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'purpose': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }
        js = ('admin/js/enhanced-forms.js',)

class EnhancedFeedbackForm(forms.ModelForm):
    """Enhanced feedback form"""
    
    class Meta:
        model = Feedback
        fields = '__all__'
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
            'response': forms.Textarea(attrs={'rows': 4}),
        }
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }
        js = ('admin/js/enhanced-forms.js',)

class EnhancedNotificationForm(forms.ModelForm):
    """Enhanced notification form"""
    
    class Meta:
        model = Notification
        fields = '__all__'
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }
        js = ('admin/js/enhanced-forms.js',)

class BulkActionForm(forms.Form):
    """Bulk action form"""
    
    ACTION_CHOICES = [
        ('delete', 'Delete'),
        ('activate', 'Activate'),
        ('deactivate', 'Deactivate'),
        ('approve', 'Approve'),
        ('reject', 'Reject'),
        ('mark_read', 'Mark as Read'),
    ]
    
    action = forms.ChoiceField(choices=ACTION_CHOICES, label='Action')
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }

class AdvancedSearchForm(forms.Form):
    """Advanced search form"""
    
    search_query = forms.CharField(max_length=200, required=False, label='Search Keywords')
    date_from = forms.DateField(required=False, label='Start Date', widget=forms.DateInput(attrs={'type': 'date'}))
    date_to = forms.DateField(required=False, label='End Date', widget=forms.DateInput(attrs={'type': 'date'}))
    
    def __init__(self, *args, **kwargs):
        model_class = kwargs.pop('model_class', None)
        super().__init__(*args, **kwargs)
        
        if model_class and hasattr(model_class, 'status'):
            # Dynamically add status filter
            status_choices = getattr(model_class, 'STATUS_CHOICES', [])
            if status_choices:
                self.fields['status_filter'] = forms.MultipleChoiceField(
                    choices=status_choices,
                    required=False,
                    label='Status',
                    widget=forms.CheckboxSelectMultiple
                )
    
    class Media:
        css = {
            'all': ('admin/css/enhanced-forms.css',)
        }