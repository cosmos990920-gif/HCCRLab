# api/dev_auth.py

from django.contrib.auth import get_user_model
from rest_framework import authentication
from rest_framework import exceptions

User = get_user_model()

class DevAuthentication(authentication.BaseAuthentication):
    """
    Custom authentication backend for local development.

    Authenticates a user by a special header `X-Dev-Login-As`.
    This should ONLY be enabled when DEBUG is True.
    """
    def authenticate(self, request):
        header = request.headers.get('X-Dev-Login-As')

        if not header:
            return None

        try:
            user = User.objects.get(username=header)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed(f'Development user "{header}" not found.')

        return (user, None)
