from django.contrib import admin
from .models import (
    NetworkTraffic,
    ProcessActivity,
    SecurityEvent,
    AnonymizedReport,
    CollectiveIntelligence,
    DeviceIntelligence
)

@admin.register(NetworkTraffic)
class NetworkTrafficAdmin(admin.ModelAdmin):
    """Admin interface for NetworkTraffic model."""
    
    list_display = ['device', 'timestamp', 'bytes_sent', 'bytes_received', 'connections_count']
    search_fields = ['device__device_id']
    list_filter = ['timestamp']
    ordering = ['-timestamp']

@admin.register(ProcessActivity)
class ProcessActivityAdmin(admin.ModelAdmin):
    """Admin interface for ProcessActivity model."""
    
    list_display = ['device', 'process_name', 'timestamp', 'is_suspicious', 'suspicious_score']
    search_fields = ['device__device_id', 'process_name']
    list_filter = ['is_suspicious', 'timestamp']
    ordering = ['-timestamp']

@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    """Admin interface for SecurityEvent model."""
    
    list_display = ['device', 'event_type', 'severity', 'timestamp', 'resolved']
    search_fields = ['device__device_id', 'description']
    list_filter = ['event_type', 'severity', 'resolved', 'timestamp']
    ordering = ['-timestamp']

@admin.register(AnonymizedReport)
class AnonymizedReportAdmin(admin.ModelAdmin):
    """Admin interface for AnonymizedReport model."""
    
    list_display = ['device', 'report_type', 'generated_at', 'created_at']
    search_fields = ['device__device_id', 'report_type']
    list_filter = ['report_type', 'generated_at', 'created_at']
    ordering = ['-created_at']

@admin.register(CollectiveIntelligence)
class CollectiveIntelligenceAdmin(admin.ModelAdmin):
    """Admin interface for CollectiveIntelligence model."""
    
    list_display = ['intelligence_type', 'signature', 'confidence_level', 'verified', 'last_seen']
    search_fields = ['signature', 'description']
    list_filter = ['intelligence_type', 'confidence_level', 'verified', 'last_seen']
    ordering = ['-last_seen']

@admin.register(DeviceIntelligence)
class DeviceIntelligenceAdmin(admin.ModelAdmin):
    """Admin interface for DeviceIntelligence model."""
    
    list_display = ['device', 'collective_intelligence', 'detected_at', 'feedback_score']
    search_fields = ['device__device_id', 'collective_intelligence__signature']
    list_filter = ['detected_at', 'feedback_score']
    ordering = ['-detected_at']