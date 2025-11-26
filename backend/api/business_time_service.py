"""
Business time rule management services
"""
from django.utils import timezone
from datetime import datetime, date, time
from .models import BusinessTimeRule, TimeRuleException


class BusinessTimeRuleService:
    """Service for managing business time rules"""
    
    def get_applicable_rules(self, datetime_obj, device=None, venue=None):
        """
        Get all applicable business time rules for a given datetime and resources
        """
        rules = BusinessTimeRule.objects.filter(is_active=True).order_by('priority')
        
        applicable_rules = []
        for rule in rules:
            if self._is_rule_applicable(rule, datetime_obj, device, venue):
                applicable_rules.append(rule)
        
        return applicable_rules
    
    def get_effective_rules(self, datetime_obj, device=None, venue=None):
        """
        Get effective rules after considering exceptions
        """
        base_rules = self.get_applicable_rules(datetime_obj, device, venue)
        active_exceptions = self.get_active_exceptions(datetime_obj)
        
        # Apply exceptions to modify or override base rules
        effective_rules = []
        for rule in base_rules:
            # Check if any exception overrides this rule
            overridden = False
            for exception in active_exceptions:
                if exception.overrides_rule == rule:
                    overridden = True
                    break
            
            if not overridden:
                effective_rules.append(rule)
        
        return effective_rules
    
    def get_active_exceptions(self, datetime_obj):
        """
        Get active time rule exceptions for a given datetime
        """
        return TimeRuleException.objects.filter(
            is_active=True,
            start_datetime__lte=datetime_obj,
            end_datetime__gte=datetime_obj
        ).order_by('start_datetime')
    
    def is_time_allowed(self, datetime_obj, device=None, venue=None):
        """
        Check if reservations are allowed at the given time
        """
        effective_rules = self.get_effective_rules(datetime_obj, device, venue)
        active_exceptions = self.get_active_exceptions(datetime_obj)
        
        # Check exceptions first (they have higher priority)
        for exception in active_exceptions:
            return exception.allows_reservations
        
        # Check effective rules
        for rule in effective_rules:
            if not rule.allows_reservations:
                return False
        
        # If no rules explicitly forbid, allow by default
        return True
    
    def get_max_reservation_hours(self, datetime_obj, device=None, venue=None):
        """
        Get the maximum allowed reservation hours for the given time
        """
        effective_rules = self.get_effective_rules(datetime_obj, device, venue)
        active_exceptions = self.get_active_exceptions(datetime_obj)
        
        # Check exceptions first
        for exception in active_exceptions:
            if exception.max_reservation_hours:
                return exception.max_reservation_hours
        
        # Check rules
        min_hours = None
        for rule in effective_rules:
            if rule.max_reservation_hours:
                if min_hours is None or rule.max_reservation_hours < min_hours:
                    min_hours = rule.max_reservation_hours
        
        return min_hours or 24  # Default to 24 hours
    
    def _is_rule_applicable(self, rule, datetime_obj, device=None, venue=None):
        """
        Check if a rule is applicable for the given parameters
        """
        # Check date applicability
        if not rule.is_applicable_on_date(datetime_obj.date()):
            return False
        
        # Check time applicability
        if not rule.is_applicable_at_time(datetime_obj.time()):
            return False
        
        # Check device applicability
        if device and not rule.is_applicable_for_device(device):
            return False
        
        # Check venue applicability
        if venue and not rule.is_applicable_for_venue(venue):
            return False
        
        return True


class WorkingHoursManager:
    """Manager for working hours rules"""
    
    def __init__(self):
        self.service = BusinessTimeRuleService()
    
    def is_within_working_hours(self, datetime_obj):
        """
        Check if the given datetime is within working hours
        """
        working_hours_rules = BusinessTimeRule.objects.filter(
            rule_type='working_hours',
            is_active=True
        )
        
        for rule in working_hours_rules:
            if rule.is_applicable_on_date(datetime_obj.date()):
                if rule.is_applicable_at_time(datetime_obj.time()):
                    return rule.allows_reservations
        
        # If no working hours rules apply, assume it's working hours
        return True
    
    def get_working_hours_for_date(self, date_obj):
        """
        Get working hours for a specific date
        """
        working_hours_rules = BusinessTimeRule.objects.filter(
            rule_type='working_hours',
            is_active=True
        )
        
        applicable_rules = []
        for rule in working_hours_rules:
            if rule.is_applicable_on_date(date_obj):
                applicable_rules.append({
                    'name': rule.name,
                    'start_time': rule.start_time,
                    'end_time': rule.end_time,
                    'allows_reservations': rule.allows_reservations
                })
        
        return applicable_rules
    
    def get_next_working_day(self, start_date=None):
        """
        Get the next working day after the given date
        """
        if not start_date:
            start_date = date.today()
        
        current_date = start_date
        max_days = 14  # Prevent infinite loop
        
        for _ in range(max_days):
            current_date += timezone.timedelta(days=1)
            
            # Check if this date has working hours
            working_hours = self.get_working_hours_for_date(current_date)
            if any(wh['allows_reservations'] for wh in working_hours):
                return current_date
        
        return None


class HolidayManager:
    """Manager for holiday rules"""
    
    def is_holiday(self, date_obj):
        """
        Check if the given date is a holiday
        """
        holiday_rules = BusinessTimeRule.objects.filter(
            rule_type='holiday',
            is_active=True
        )
        
        for rule in holiday_rules:
            if rule.is_applicable_on_date(date_obj):
                return not rule.allows_reservations
        
        return False
    
    def get_holidays_in_range(self, start_date, end_date):
        """
        Get all holidays within the given date range
        """
        holiday_rules = BusinessTimeRule.objects.filter(
            rule_type='holiday',
            is_active=True
        )
        
        holidays = []
        for rule in holiday_rules:
            # Check if rule overlaps with the date range
            if rule.start_date and rule.end_date:
                if (rule.start_date <= end_date and rule.end_date >= start_date):
                    holidays.append(rule)
            elif rule.is_recurring:
                # For recurring holidays, check each date in range
                current_date = start_date
                while current_date <= end_date:
                    if rule.is_applicable_on_date(current_date):
                        holidays.append(rule)
                        break
                    current_date += timezone.timedelta(days=1)
        
        return holidays
    
    def get_next_holiday(self, start_date=None):
        """
        Get the next holiday after the given date
        """
        if not start_date:
            start_date = date.today()
        
        # Look ahead up to 1 year
        end_date = start_date + timezone.timedelta(days=365)
        holidays = self.get_holidays_in_range(start_date, end_date)
        
        # Find the earliest holiday
        next_holiday = None
        for holiday in holidays:
            if holiday.start_date and holiday.start_date > start_date:
                if not next_holiday or holiday.start_date < next_holiday.start_date:
                    next_holiday = holiday
        
        return next_holiday