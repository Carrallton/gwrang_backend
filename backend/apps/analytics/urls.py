from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnalyticsViewSet

router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/', AnalyticsViewSet.as_view({'get': 'dashboard_stats'}), name='dashboard-stats'),
    path('threats/', AnalyticsViewSet.as_view({'get': 'threat_statistics'}), name='threat-statistics'),
    path('devices/', AnalyticsViewSet.as_view({'get': 'device_statistics'}), name='device-statistics'),
    path('intelligence/', AnalyticsViewSet.as_view({'get': 'collective_intelligence'}), name='collective-intelligence'),
    path('realtime/', AnalyticsViewSet.as_view({'get': 'real_time_data'}), name='real-time-data'),
    path('feedback/', AnalyticsViewSet.as_view({'post': 'submit_feedback'}), name='submit-feedback'),
    path('global/', AnalyticsViewSet.as_view({'get': 'get_global_statistics'}), name='global-statistics'),
]