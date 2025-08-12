from rest_framework import serializers
from .models import (
    SyncSession, 
    AnonymizedData, 
    GlobalThreat, 
    DeviceThreat, 
    AnonymousStatistic
)

class SyncSessionSerializer(serializers.ModelSerializer):
    """Serializer for SyncSession model."""
    
    class Meta:
        model = SyncSession
        fields = [
            'id', 'device', 'started_at', 'completed_at', 'duration_seconds',
            'data_sent_bytes', 'data_received_bytes', 'records_sent', 
            'records_received', 'success', 'error_message', 'session_type'
        ]

class AnonymizedDataSerializer(serializers.ModelSerializer):
    """Serializer for AnonymizedData model."""
    
    class Meta:
        model = AnonymizedData
        fields = [
            'id', 'device', 'created_at', 'data_type', 'anonymized_json',
            'original_hash', 'is_processed', 'processed_at', 'processing_result'
        ]

class GlobalThreatSerializer(serializers.ModelSerializer):
    """Serializer for GlobalThreat model."""
    
    class Meta:
        model = GlobalThreat
        fields = [
            'id', 'threat_signature', 'threat_name', 'threat_type',
            'first_seen', 'last_seen', 'detection_count', 'affected_devices',
            'confidence_score', 'risk_level', 'description', 'mitigation_steps'
        ]

class DeviceThreatSerializer(serializers.ModelSerializer):
    """Serializer for DeviceThreat model."""
    
    class Meta:
        model = DeviceThreat
        fields = [
            'id', 'device', 'global_threat', 'detected_at',
            'local_data', 'is_acknowledged', 'acknowledged_at', 'action_taken'
        ]

class AnonymousStatisticSerializer(serializers.ModelSerializer):
    """Serializer for AnonymousStatistic model."""
    
    class Meta:
        model = AnonymousStatistic
        fields = [
            'id', 'stat_type', 'category', 'value', 'count',
            'timestamp', 'country_code', 'region'
        ]