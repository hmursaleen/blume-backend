from django.urls import path
from .views import UserAdminView

urlpatterns = [
    path('users/', UserAdminView.as_view(), name='admin-user-list'),
    # path('users/<int:pk>/', UserAdminDetailView.as_view(), name='admin-user-detail'), # Future detail view
]
