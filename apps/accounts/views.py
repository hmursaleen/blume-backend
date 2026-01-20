from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated # Import IsAuthenticated
from django.db.models import Q # For OR queries in search

from .serializers import OTPSerializer, SignupSerializer, UserAdminSerializer # Import UserAdminSerializer
from . import services
from django.contrib.auth import get_user_model
from common.pagination import CustomPageNumberPagination

User = get_user_model()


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


class UserAdminView(APIView):
    """
    Admin-only view to handle CRUD operations for users.
    Requires 'is_staff' or 'is_superuser' status.
    GET: List, filter, search, and paginate users.
    POST: (Future) Create a new user.
    PATCH: (Future) Update a user's status or details.
    """
    permission_classes = [IsAdminUser] # Only admin users can access
    pagination_class = CustomPageNumberPagination

    def get(self, request, *args, **kwargs):
        queryset = User.objects.all().select_related('parent_profile').order_by('id')

        # Filtering by Status
        status_param = request.query_params.get('status')
        if status_param and status_param != 'All Users':
            if status_param == 'Active':
                queryset = queryset.filter(is_active=True)
            elif status_param in ['Deactivated', 'Suspended']:
                # For now, both "Deactivated" and "Suspended" map to is_active=False.
                # A separate `is_suspended` field would be needed for true distinction.
                queryset = queryset.filter(is_active=False)

        # Searching by Name or Email
        search_query = request.query_params.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(email__icontains=search_query) |
                Q(parent_profile__first_name__icontains=search_query) |
                Q(parent_profile__last_name__icontains=search_query)
            )

        # Apply Pagination before serialization
        paginator = self.pagination_class()
        paginated_queryset = paginator.paginate_queryset(queryset, request, view=self)
        
        serializer = UserAdminSerializer(paginated_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)


class UserDetailView(APIView):
    """
    Retrieve details of the currently authenticated user.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        serializer = UserAdminSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

