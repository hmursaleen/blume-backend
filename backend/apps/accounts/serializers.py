from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import date # for dob validation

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
        # Add more password validators here if needed, e.g., using Django's built-in validators
    )
    password2 = serializers.CharField(write_only=True, required=True)

    # ParentProfile fields
    first_name = serializers.CharField(max_length=255, required=True)
    last_name = serializers.CharField(max_length=255, required=True)
    dob = serializers.DateField(required=False, allow_null=True) # Matches model blank=True, null=True

    '''
    gender = serializers.ChoiceField(
        choices=[('male', 'Man'), ('female', 'Woman')],
        required=False, # Matches model, or make required if PRD implies
        allow_blank=True # Allows empty string if not required
    )
    # Gender field has been decided to remove
    '''

    phone = serializers.CharField(max_length=20, required=False, allow_null=True, allow_blank=True)

    def validate(self, data):
        """
        Custom validation to check if password and password2 match.
        """
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords do not match.")
        
        # You might want to add more validation for DOB, e.g., age checks
        if data.get('dob'):
            if data['dob'] > date.today():
                raise serializers.ValidationError("Date of birth cannot be in the future.")
        
        return data
