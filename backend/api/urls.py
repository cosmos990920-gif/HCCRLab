from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DeviceViewSet, DeviceCategoryViewSet, LocationViewSet,
    ReservationViewSet, FeedbackViewSet, NotificationViewSet,
    # Enhanced Reservation System ViewSets
    VenueViewSet, EnhancedReservationViewSet,
    # Computer inventory management
    ComputerInventoryViewSet,
    # Accessory management
    AccessoryViewSet,
)
from .authentication import (
    CustomTokenObtainPairView, CustomTokenRefreshView, StandardLoginView,
    RegisterView, EmailVerificationView, PasswordResetRequestView, PasswordResetConfirmView, LogoutView, 
    UserProfileView, ProfileUpdateView, ChangePasswordView, UserActivityView, SessionManagementView,
    change_password, user_info, password_reset_request, password_reset_confirm, verify_reset_token, revoke_all_tokens
)
from .health_check import health_check, simple_health_check, readiness_check, liveness_check
from .documentation_views import (
    api_documentation_overview, api_testing_playground, api_docs_interface
)
from .enhanced_api_docs import enhanced_api_documentation, enhanced_api_docs_html, api_status


router = DefaultRouter()
router.register(r'devices', DeviceViewSet)
router.register(r'device-categories', DeviceCategoryViewSet)
router.register(r'locations', LocationViewSet)
router.register(r'reservations', ReservationViewSet)
router.register(r'feedback', FeedbackViewSet)
router.register(r'notifications', NotificationViewSet)

# Enhanced Reservation System Routes
router.register(r'venues', VenueViewSet)
router.register(r'enhanced-reservations', EnhancedReservationViewSet)
# Computer rentals have been removed - use regular reservation system instead
# router.register(r'computer-rentals', ComputerRentalViewSet)
router.register(r'computer-inventory', ComputerInventoryViewSet, basename='computer-inventory')
router.register(r'accessories', AccessoryViewSet)

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
    
    # Authentication endpoints
    path('auth/login/', StandardLoginView.as_view(), name='standard_login'),
    path('auth/login/jwt/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/verify-email/', EmailVerificationView.as_view(), name='verify_email'),
    path('auth/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),

    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/user/', user_info, name='user_info'),
    path('auth/change-password/', change_password, name='change_password'),
    path('auth/password-reset/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('auth/password-reset/verify/', verify_reset_token, name='verify_reset_token'),
    
    # User profile endpoints
    path('users/profile/', UserProfileView.as_view(), name='user_profile'),
    path('users/profile/update/', ProfileUpdateView.as_view(), name='profile_update'),
    path('users/change-password/', ChangePasswordView.as_view(), name='change_password_class'),
    path('users/activity/', UserActivityView.as_view(), name='user_activity'),
    path('users/sessions/', SessionManagementView.as_view(), name='user_sessions'),
    
    # Enhanced security endpoints
    path('auth/revoke-all-tokens/', revoke_all_tokens, name='revoke_all_tokens'),
    

    
    # System health check endpoints
    path('health/', health_check, name='health_check'),
    path('health/simple/', simple_health_check, name='simple_health_check'),
    path('health/ready/', readiness_check, name='readiness_check'),
    path('health/live/', liveness_check, name='liveness_check'),
    
    # Basic documentation endpoints
    path('docs/overview/', api_documentation_overview, name='api_documentation_overview'),
    path('docs/interface/', api_docs_interface, name='api_docs_interface'),
    path('testing/playground/', api_testing_playground, name='api_testing_playground'),
    
    # Enhanced Reservation System Documentation
    path('docs/enhanced/', enhanced_api_documentation, name='enhanced_api_documentation'),
    path('docs/enhanced/html/', enhanced_api_docs_html, name='enhanced_api_docs_html'),
    path('status/', api_status, name='api_status'),
    

]
