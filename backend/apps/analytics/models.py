from django.db import models
import uuid
from apps.users.models import Device

class NetworkTraffic(models.Model):
    """Store network traffic analytics."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='network_traffic')
    timestamp = models.DateTimeField(db_index=True)
    bytes_sent = models.BigIntegerField(default=0)
    bytes_received = models.BigIntegerField(default=0)
    packets_sent = models.IntegerField(default=0)
    packets_received = models.IntegerField(default=0)
    connections_count = models.IntegerField(default=0)
    unique_ips = models.IntegerField(default=0)
    protocols = models.JSONField(default=dict)  # {'tcp': 100, 'udp': 50, 'icmp': 10}
    ports = models.JSONField(default=dict)     # {'80': 150, '443': 100, '53': 25}
    
    class Meta:
        db_table = 'network_traffic'
        verbose_name = 'Network Traffic'
        verbose_name_plural = 'Network Traffic'
        indexes = [
            models.Index(fields=['device', '-timestamp']),
            models.Index(fields=['-timestamp']),
        ]
    
    def __str__(self):
        return f"Traffic for {self.device.device_id} at {self.timestamp}"

class ProcessActivity(models.Model):
    """Track process network activity."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='process_activities')
    timestamp = models.DateTimeField(db_index=True)
    process_name = models.CharField(max_length=255)
    process_path = models.TextField(blank=True)
    bytes_sent = models.BigIntegerField(default=0)
    bytes_received = models.BigIntegerField(default=0)
    connections_count = models.IntegerField(default=0)
    is_suspicious = models.BooleanField(default=False)
    suspicious_score = models.FloatField(default=0.0)
    threat_indicators = models.JSONField(default=list, blank=True)
    
    class Meta:
        db_table = 'process_activities'
        verbose_name = 'Process Activity'
        verbose_name_plural = 'Process Activities'
        indexes = [
            models.Index(fields=['device', '-timestamp']),
            models.Index(fields=['process_name']),
            models.Index(fields=['is_suspicious']),
        ]
    
    def __str__(self):
        return f"{self.process_name} activity on {self.device.device_id}"

class SecurityEvent(models.Model):
    """Security events detected by devices."""
    
    EVENT_TYPES = [
        ('threat_detected', 'Threat Detected'),
        ('suspicious_activity', 'Suspicious Activity'),
        ('policy_violation', 'Policy Violation'),
        ('system_alert', 'System Alert'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='security_events')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='medium')
    timestamp = models.DateTimeField(db_index=True)
    description = models.TextField()
    details = models.JSONField(null=True, blank=True)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'security_events'
        verbose_name = 'Security Event'
        verbose_name_plural = 'Security Events'
        indexes = [
            models.Index(fields=['device', '-timestamp']),
            models.Index(fields=['event_type', 'severity']),
            models.Index(fields=['resolved', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.event_type} ({self.severity}) on {self.device.device_id}"

class AnonymizedReport(models.Model):
    """Store anonymized reports from devices."""
    
    REPORT_TYPES = [
        ('daily', 'Daily Report'),
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('incident', 'Incident Report'),
        ('custom', 'Custom Report'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    generated_at = models.DateTimeField()
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    anonymized_data = models.JSONField()
    summary = models.JSONField(default=dict)
    threat_summary = models.JSONField(default=dict)
    performance_metrics = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'anonymized_reports'
        verbose_name = 'Anonymized Report'
        verbose_name_plural = 'Anonymized Reports'
        indexes = [
            models.Index(fields=['device', '-generated_at']),
            models.Index(fields=['report_type', '-generated_at']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.report_type} report from {self.device.device_id}"

class CollectiveIntelligence(models.Model):
    """Collective intelligence from multiple devices."""
    
    INTELLIGENCE_TYPES = [
        ('malware_signature', 'Malware Signature'),
        ('suspicious_ip', 'Suspicious IP Address'),
        ('suspicious_domain', 'Suspicious Domain'),
        ('network_behavior', 'Network Behavior Pattern'),
        ('process_behavior', 'Process Behavior Pattern'),
    ]
    
    CONFIDENCE_LEVELS = [
        ('low', 'Low (0-30%)'),
        ('medium', 'Medium (31-70%)'),
        ('high', 'High (71-100%)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    intelligence_type = models.CharField(max_length=30, choices=INTELLIGENCE_TYPES)
    signature = models.CharField(max_length=255, unique=True)  # Unique identifier
    description = models.TextField()
    confidence_level = models.CharField(max_length=10, choices=CONFIDENCE_LEVELS)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    detection_count = models.IntegerField(default=1)
    affected_devices = models.IntegerField(default=1)
    countries = models.JSONField(default=list)  # Countries where detected
    platforms = models.JSONField(default=list)  # Platforms where detected
    risk_score = models.FloatField(default=0.0)  # Calculated risk score
    verified = models.BooleanField(default=False)  # Verified by system admins
    mitigation_advice = models.TextField(blank=True)
    additional_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'collective_intelligence'
        verbose_name = 'Collective Intelligence'
        verbose_name_plural = 'Collective Intelligence'
        indexes = [
            models.Index(fields=['intelligence_type', '-last_seen']),
            models.Index(fields=['confidence_level']),
            models.Index(fields=['verified', '-last_seen']),
        ]
    
    def __str__(self):
        return f"{self.intelligence_type}: {self.signature}"

class DeviceIntelligence(models.Model):
    """Link between devices and collective intelligence."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='intelligence_links')
    collective_intelligence = models.ForeignKey(CollectiveIntelligence, on_delete=models.CASCADE)
    detected_at = models.DateTimeField(auto_now_add=True)
    local_context = models.JSONField(default=dict, blank=True)  # Local data about detection
    action_taken = models.CharField(max_length=50, blank=True)  # What was done locally
    feedback_score = models.FloatField(null=True, blank=True)  # User feedback on accuracy
    
    class Meta:
        db_table = 'device_intelligence'
        verbose_name = 'Device Intelligence'
        verbose_name_plural = 'Device Intelligence'
        unique_together = ('device', 'collective_intelligence', 'detected_at')
        indexes = [
            models.Index(fields=['device', '-detected_at']),
            models.Index(fields=['collective_intelligence', '-detected_at']),
        ]
    
    def __str__(self):
        return f"{self.collective_intelligence.signature} on {self.device.device_id}"