from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
   openapi.Info(
      title="GWRANG Cloud API",
      default_version='v1',
      description="API for GWRANG network monitoring service",
      terms_of_service="https://www.google.com/policies/terms/",
      contact=openapi.Contact(email="contact@gwrang.ru"),
      license=openapi.License(name="BSD License"),
   ),
   public=True,
   permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
    path('api/sync/', include('apps.sync.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/', include('apps.api.urls')),
    
    # Swagger documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
