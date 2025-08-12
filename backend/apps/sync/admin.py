from django.contrib import admin
from .models import SyncSession, AnonymizedData, GlobalThreat, DeviceThreat, AnonymousStatistic

@admin.register(SyncSession)
class SyncSessionAdmin(admin.ModelAdmin):
    """Admin interface for SyncSession model."""
    
    list_display = ['device', 'started_at', 'completed_at', 'success', 'session_type']
    search_fields = ['device__device_id']
    list_filter = ['success', 'session_type', 'started_at', 'completed_at']
    ordering = ['-started_at']

@admin.register(AnonymizedData)
class AnonymizedDataAdmin(admin.ModelAdmin):
    """Admin interface for AnonymizedData model."""
    
    list_display = ['device', 'data_type', 'created_at', 'is_processed']
    search_fields = ['device__device_id', 'data_type']
    list_filter = ['data_type', 'is_processed', 'created_at']
    ordering = ['-created_at']

@admin.register(GlobalThreat)
class GlobalThreatAdmin(admin.ModelAdmin):
    """Admin interface for GlobalThreat model."""
    
    list_display = ['threat_name', 'threat_type', 'risk_level', 'confidence_score', 'detection_count', 'last_seen']
    search_fields = ['threat_name', 'threat_signature']
    list_filter = ['risk_level', 'threat_type', 'confidence_score', 'last_seen']
    ordering = ['-last_seen']

@admin.register(DeviceThreat)
class DeviceThreatAdmin(admin.ModelAdmin):
    """Admin interface for DeviceThreat model."""
    
    list_display = ['device', 'global_threat', 'detected_at', 'is_acknowledged']
    search_fields = ['device__device_id', 'global_threat__threat_name']
    list_filter = ['is_acknowledged', 'detected_at']
    ordering = ['-detected_at']

@admin.register(AnonymousStatistic)
class AnonymousStatisticAdmin(admin.ModelAdmin):
    """Admin interface for AnonymousStatistic model."""
    
    list_display = ['stat_type', 'category', 'value', 'timestamp', 'country_code']
    search_fields = ['stat_type', 'category', 'country_code']
    list_filter = ['stat_type', 'category', 'timestamp', 'country_code']
    ordering = ['-timestamp']