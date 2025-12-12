"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from config.views import frontend_view  # ADD THIS

def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        "status": "healthy",
        "service": "Organization Management API",
        "version": "1.0.0"
    })

def api_root(request):
    """API root endpoint"""
    return JsonResponse({
        "message": "Organization Management API",
        "version": "1.0.0",
        "endpoints": {
            "organizations": "/api/org/",
            "authentication": "/api/admin/",
            "health": "/health/",
            "frontend": "/"
        }
    })

urlpatterns = [
    path('', frontend_view, name='frontend'),  # ADD THIS - Serves frontend
    path('admin/', admin.site.urls),
    path('api/', api_root, name='api-root'),  # CHANGED - Added /api/ prefix
    path('health/', health_check, name='health-check'),
    path('api/org/', include('apps.organizations.urls')),  # CHANGED - Added /api/ prefix
    path('api/admin/', include('apps.authentication.urls')),  # CHANGED - Added /api/ prefix
]