from django.urls import path
from apps.authentication.views import AdminLoginView

"""
URL patterns for authentication endpoints

This URL is prefixed with /api/admin/ from the main urls.py

Example full URL:
- POST /api/admin/login
"""

urlpatterns = [
    path('login', AdminLoginView.as_view(), name='admin-login'),
]