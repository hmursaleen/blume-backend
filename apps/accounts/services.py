from django.db import transaction
from django.contrib.auth import get_user_model
from .models import OTP
from apps.profiles.models import ParentProfile

User = get_user_model()

def send_signup_otp(email: str) -> None:
    """
    Generates and "sends" an OTP for a given email for sign-up verification.
    In a real app, this would trigger an email or SMS.
    """
    # The serializer has already validated that a user with this email does not exist.
    otp_obj = OTP.objects.generate_otp(email=email, purpose='signup')
    
    # --- REAL SENDING LOGIC WOULD GO HERE ---
    # e.g., send_email(email, f"Your verification code is {otp_obj.code}")
    print(f"--- OTP for {email}: {otp_obj.code} ---") # For development purposes





@transaction.atomic
def create_user_and_profile(validated_data: dict) -> User:
    """
    Verifies OTP and creates a new User and their associated ParentProfile.
    This function is wrapped in a transaction to ensure atomicity.
    """
    email = validated_data['email']
    otp_code = validated_data['otp']

    # 1. Verify the OTP
    is_valid = OTP.objects.verify_otp(email, otp_code, purpose='signup')
    if not is_valid:
        # The view will catch this exception and return a 400 response.
        raise ValueError("Invalid or expired OTP.")

    # 2. Create the User
    user = User.objects.create_user(
        email=email,
        password=validated_data['password']
    )

    # 3. Create the ParentProfile
    ParentProfile.objects.create(
        user=user,
        first_name=validated_data['first_name'],
        last_name=validated_data['last_name'],
        dob=validated_data.get('dob'),
        #gender=validated_data.get('gender', ''),
        phone=validated_data.get('phone', '')
    )

    return user
