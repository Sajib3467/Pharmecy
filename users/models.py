from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
import random
import string


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=50, blank=True, default='Bangladesh')
    date_of_birth = models.DateField(blank=True, null=True)
    
    # Email verification fields
    email_verified = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username
    
    def generate_otp(self):
        """Generate a 6-digit OTP code"""
        self.otp_code = ''.join(random.choices(string.digits, k=6))
        self.otp_created_at = timezone.now()
        self.save()
        return self.otp_code
    
    def is_otp_valid(self, otp_code):
        """Check if provided OTP is valid and not expired"""
        if not self.otp_code or not self.otp_created_at:
            return False
        
        # Check if OTP matches
        if self.otp_code != otp_code:
            return False
        
        # Check if OTP is not expired (10 minutes)
        from django.conf import settings
        expiry_minutes = getattr(settings, 'OTP_EXPIRY_MINUTES', 10)
        expiry_time = self.otp_created_at + timezone.timedelta(minutes=expiry_minutes)
        
        return timezone.now() <= expiry_time
    
    def verify_email(self, otp_code):
        """Verify email with OTP code"""
        if self.is_otp_valid(otp_code):
            self.email_verified = True
            self.otp_code = None
            self.otp_created_at = None
            self.user.is_active = True  # Activate user account
            self.user.save()
            self.save()
            return True
        return False


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a UserProfile when a User is created"""
    if created:
        # For superusers and staff, automatically verify email
        email_verified = instance.is_superuser or instance.is_staff
        UserProfile.objects.create(user=instance, email_verified=email_verified)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the UserProfile when the User is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
