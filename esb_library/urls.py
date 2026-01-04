"""
URL configuration for esb_library project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic.base import RedirectView

from rest_framework.authtoken.views import obtain_auth_token
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from .views import api_root


schema_view = get_schema_view(
    openapi.Info(
        title="Library Management System API",
        default_version='v0',
        description="API documentation for the Library Management System",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="contact@library.local"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Redirect root URL to API root
    path('', RedirectView.as_view(url='/api/', permanent=True)),

    # API Root
    path('api/', api_root, name='api-root'),

    # Admin
    path('admin/', admin.site.urls),

    # Authentication
    path('api/auth/token/', obtain_auth_token, name='api-token-auth'),

    # API modules
    path('api/users/', include('users.urls')),
    path('api/books/', include('books.urls')),
    path('api/loans/', include('loans.urls')),
    path('api/reservations/', include('reservations.urls')),

    # API documentation
    path('swagger<format>/', schema_view.without_ui(cache_timeout=-1), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=-1), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=-1), name='schema-redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
