from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import date # for dob validation
from apps.profiles.models import ParentProfile # Import ParentProfile to access its fields


User = get_user_model()


class OTPSerializer(serializers.Serializer):
    """
    Serializer for requesting an OTP for sign-up.
    Validates that the email is provided and in a valid format.
    """
    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        """
        Check if a user with this email already exists.
        Business logic: a user cannot sign up if their email is already registered.
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value


class SignupSerializer(serializers.Serializer):
    """
    Serializer for verifying OTP and completing user sign-up.
    Validates all data required to create a User and ParentProfile.
    """
    email = serializers.EmailField(required=True)
    otp = serializers.CharField(
        required=True,
        min_length=6,
        max_length=6,
        validators=[RegexValidator(regex=r'^\d{6}$', message='OTP must be a 6-digit number.')]
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8, # Enforce a minimum password length
    )
    password2 = serializers.CharField(write_only=True, required=True)

    # ParentProfile fields
    first_name = serializers.CharField(max_length=255, required=True)
    last_name = serializers.CharField(max_length=255, required=True)
    dob = serializers.DateField(required=False, allow_null=True)
    phone = serializers.CharField(max_length=20, required=False, allow_null=True, allow_blank=True)

    def validate(self, data):
        """
        Custom validation to check if password and password2 match.
        """
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        
        if data.get('dob') and data['dob'] > date.today():
            raise serializers.ValidationError({"dob": "Date of birth cannot be in the future."})
        
        return data


class UserAdminSerializer(serializers.ModelSerializer):
    """
    Serializer for displaying user data in the admin panel's user listing.
    Leverages properties on the User model for derived fields.
    """
    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'role', 'date_joined', 'status')