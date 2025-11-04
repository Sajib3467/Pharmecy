from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Q


class EmailOrUsernameModelBackend(ModelBackend):
    """
    Custom authentication backend that allows login with either username or email
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
            
        try:
            # Try to find user by username first, then email
            user = None
            
            # First try exact username match
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                # Then try email match
                try:
                    user = User.objects.get(email__iexact=username)
                except User.DoesNotExist:
                    return None
            except User.MultipleObjectsReturned:
                # If multiple users found, return None for security
                return None
                
        except Exception:
            return None
                
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        """
        Reject users with is_active=False. Custom user models that don't have
        an is_active field are allowed.
        Also check email verification for regular users (bypass for superusers and staff).
        """
        is_active = getattr(user, 'is_active', True)
        
        # Always allow superusers and staff to login regardless of email verification
        if user.is_superuser or user.is_staff:
            return is_active
        
        # For regular users, check both active status and email verification
        if hasattr(user, 'profile') and user.profile:
            email_verified = user.profile.email_verified
            return is_active and email_verified
        
        # If no profile exists, allow login (fallback for existing users)
        return is_active

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None