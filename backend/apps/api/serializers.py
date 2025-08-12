from rest_framework import serializers

class HealthCheckSerializer(serializers.Serializer):
    """Serializer for health check response."""
    
    status = serializers.CharField()
    timestamp = serializers.DateTimeField()
    version = serializers.CharField()

class ServerInfoSerializer(serializers.Serializer):
    """Serializer for server info response."""
    
    name = serializers.CharField()
    version = serializers.CharField()
    environment = serializers.CharField()
    uptime = serializers.CharField()
    statistics = serializers.DictField()
    features = serializers.ListField(child=serializers.CharField())
    privacy_compliance = serializers.DictField()

class DevicePingSerializer(serializers.Serializer):
    """Serializer for device ping."""
    
    device_id = serializers.CharField(required=False)
    status = serializers.CharField()
    last_seen = serializers.DateTimeField(required=False)
    created = serializers.BooleanField(required=False)

class ThreatDatabaseInfoSerializer(serializers.Serializer):
    """Serializer for threat database info."""
    
    database_info = serializers.DictField()

class IntelligenceInfoSerializer(serializers.Serializer):
    """Serializer for intelligence info."""
    
    intelligence_info = serializers.DictField()

class PrivacyPolicySerializer(serializers.Serializer):
    """Serializer for privacy policy."""
    
    privacy_policy = serializers.DictField()

class ComplianceInfoSerializer(serializers.Serializer):
    """Serializer for compliance info."""
    
    compliance = serializers.DictField()

class AnonymousStatisticsSerializer(serializers.Serializer):
    """Serializer for anonymous statistics."""
    
    anonymous_statistics = serializers.DictField()
    timestamp = serializers.DateTimeField()
    note = serializers.CharField()