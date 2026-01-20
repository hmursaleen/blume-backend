from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import OTPView, SignupView, UserDetailView # Import UserDetailView

urlpatterns = [
    # Signup endpoints
    path('signup/request-otp/', OTPView.as_view(), name='signup-request-otp'),
    path('signup/verify/', SignupView.as_view(), name='signup-verify'),

    # Simple JWT token endpoints
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # User details endpoint
    path('me/', UserDetailView.as_view(), name='user-detail'),
]
