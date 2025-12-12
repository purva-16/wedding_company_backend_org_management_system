from django.urls import path
from apps.organizations.views import (
    OrganizationCreateView,
    OrganizationGetView,
    OrganizationUpdateView,
    OrganizationDeleteView
)

"""
URL patterns for organization endpoints

These URLs are prefixed with /api/org/ from the main urls.py

Example full URLs:
- POST   /api/org/create
- GET    /api/org/get
- PUT    /api/org/update
- DELETE /api/org/delete
"""

urlpatterns = [
    path('create', OrganizationCreateView.as_view(), name='org-create'),
    path('get', OrganizationGetView.as_view(), name='org-get'),
    path('update', OrganizationUpdateView.as_view(), name='org-update'),
    path('delete', OrganizationDeleteView.as_view(), name='org-delete'),
]