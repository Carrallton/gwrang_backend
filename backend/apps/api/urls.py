from django.urls import path
from .views import (
    health_check,
    server_info,
    anonymous_ping,
    get_threat_database_info,
    get_intelligence_info,
    privacy_policy_summary,
    compliance_info,
    anonymous_statistics
)

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('info/', server_info, name='server-info'),
    path('ping/', anonymous_ping, name='anonymous-ping'),
    path('threats/info/', get_threat_database_info, name='threat-database-info'),
    path('intelligence/info/', get_intelligence_info, name='intelligence-info'),
    path('privacy/', privacy_policy_summary, name='privacy-policy'),
    path('compliance/', compliance_info, name='compliance-info'),
    path('statistics/', anonymous_statistics, name='anonymous-statistics'),
]