from rest_framework import serializers
from .models import (
    NetworkTraffic,
    ProcessActivity,
    SecurityEvent,
    AnonymizedReport,
    CollectiveIntelligence,
    DeviceIntelligence
)

class NetworkTrafficSerializer(serializers.ModelSerializer):
    """Serializer for NetworkTraffic model."""
    
    class Meta:
        model = NetworkTraffic
        fields = [
            'id', 'device', 'timestamp', 'bytes_sent', 'bytes_received',
            'packets_sent', 'packets_received', 'connections_count',
            'unique_ips', 'protocols', 'ports'
        ]

class ProcessActivitySerializer(serializers.ModelSerializer):
    """Serializer for ProcessActivity model."""
    
    class Meta:
        model = ProcessActivity
        fields = [
            'id', 'device', 'timestamp', 'process_name', 'process_path',
            'bytes_sent', 'bytes_received', 'connections_count',
            'is_suspicious', 'suspicious_score', 'threat_indicators'
        ]

class SecurityEventSerializer(serializers.ModelSerializer):
    """Serializer for SecurityEvent model."""
    
    class Meta:
        model = SecurityEvent
        fields = [
            'id', 'device', 'event_type', 'severity', 'timestamp',
            'description', 'details', 'resolved', 'resolved_at', 'resolution_notes'
        ]

class AnonymizedReportSerializer(serializers.ModelSerializer):
    """Serializer for AnonymizedReport model."""
    
    class Meta:
        model = AnonymizedReport
        fields = [
            'id', 'device', 'report_type', 'generated_at', 'period_start',
            'period_end', 'anonymized_data', 'summary', 'threat_summary',
            'performance_metrics', 'created_at'
        ]

class CollectiveIntelligenceSerializer(serializers.ModelSerializer):
    """Serializer for CollectiveIntelligence model."""
    
    class Meta:
        model = CollectiveIntelligence
        fields = [
            'id', 'intelligence_type', 'signature', 'description',
            'confidence_level', 'first_seen', 'last_seen', 'detection_count',
            'affected_devices', 'countries', 'platforms', 'risk_score',
            'verified', 'mitigation_advice', 'additional_data'
        ]

class DeviceIntelligenceSerializer(serializers.ModelSerializer):
    """Serializer for DeviceIntelligence model."""
    
    class Meta:
        model = DeviceIntelligence
        fields = [
            'id', 'device', 'collective_intelligence', 'detected_at',
            'local_context', 'action_taken', 'feedback_score'
        ]