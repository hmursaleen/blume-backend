from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny # Import AllowAny

from .serializers import OTPSerializer, SignupSerializer
from . import services


class OTPView(APIView):
    """
    View to handle the request for sending a sign-up OTP.
    Orchestrates the validation and OTP sending process.
    """
    permission_classes = [AllowAny] # Explicitly make this view public

    def post(self, request, *args, **kwargs):
        serializer = OTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        
        # Call the service function to handle the business logic
        services.send_signup_otp(email=email)
        
        return Response(
            {"message": f"An OTP has been sent to {email}."},
            status=status.HTTP_200_OK
        )


class SignupView(APIView):
    """
    View to handle user sign-up with OTP verification.
    Orchestrates validation and user creation.
    """
    permission_classes = [AllowAny] # Explicitly make this view public

    def post(self, request, *args, **kwargs):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            # Call the service function to handle the business logic
            services.create_user_and_profile(validated_data=serializer.validated_data)
        except ValueError as e:
            # Catch specific errors from the service layer and return a 400 response
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            
        return Response(
            {"message": "User successfully registered."},
            status=status.HTTP_201_CREATED
        )