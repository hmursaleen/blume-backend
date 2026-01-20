from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.utils import timezone
import random
from datetime import timedelta
from common.models import CreatedUpdatedModel # Import the shared base model

OTP_EXPIRATION_MINUTES = 10 # OTP valid for 10 minutes

class UserManager(BaseUserManager):
    """
    Custom manager for the User model.
    Handles user creation where email is the unique identifier.
    """

    def create_user(self, email, password=None, **extra_fields):
        """Creates and saves a regular User with the given email and password."""
        if not email:
            raise ValueError("Users must have an email address")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Creates and saves a superuser with the given email and password."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model supporting email instead of username.
    """

    email = models.EmailField(unique=True)
    is_staff = models.BooleanField(
        default=False,
        help_text="Designates whether the user can log into this admin site.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text=(
            "Designates whether this user should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )
    date_joined = models.DateTimeField(default=timezone.now)

    # Use the custom manager.
    objects = UserManager()

    # Set email as the main identifier.
    USERNAME_FIELD = "email"
    # No other fields are required for createsuperuser besides email and password.
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        if hasattr(self, 'parent_profile') and self.parent_profile:
            return self.parent_profile.full_name
        return self.email

    @property
    def role(self):
        if self.is_superuser:
            return "Super Admin"
        if self.is_staff:
            return "Admin"
        if hasattr(self, 'parent_profile') and self.parent_profile:
            return "Parent"
        return "User"

    @property
    def status(self):
        if self.is_active:
            return "Active"
        return "Deactivated"


class OTPManager(models.Manager):
    """
    Custom manager for the OTP model.
    Provides utility methods for creating and validating OTPs.
    """
    def generate_otp(self, email, purpose='signup'):
        # Invalidate any existing unused OTPs for this email and purpose
        self.filter(email=email, purpose=purpose, is_used=False, expires_at__gt=timezone.now()).update(is_used=True)

        code = str(random.randint(100000, 999999)) # 6-digit OTP
        expires_at = timezone.now() + timedelta(minutes=OTP_EXPIRATION_MINUTES)
        otp = self.create(email=email, code=code, expires_at=expires_at, purpose=purpose)
        return otp

    def verify_otp(self, email, code, purpose='signup'):
        try:
            otp = self.get(email=email, code=code, purpose=purpose, is_used=False, expires_at__gt=timezone.now())
            otp.is_used = True
            otp.save()
            return True
        except OTP.DoesNotExist:
            return False


class OTP(CreatedUpdatedModel):
    """
    Model to store One-Time Passwords for verification.
    """
    PURPOSE_CHOICES = [
        ('signup', 'Sign Up Verification'),
        ('password_reset', 'Password Reset'),
    ]

    email = models.EmailField()
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='signup')
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    objects = OTPManager()

    class Meta:
        verbose_name = 'OTP'
        verbose_name_plural = 'OTPs'
        ordering = ['-created_at']

    def __str__(self):
        return f"OTP for {self.email} ({self.purpose})"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at
