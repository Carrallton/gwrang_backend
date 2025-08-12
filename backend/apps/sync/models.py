from django.db import models
import uuid
from apps.users.models import Device

class SyncSession(models.Model):
    """Track synchronization sessions."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='sync_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    data_sent_bytes = models.BigIntegerField(default=0)
    data_received_bytes = models.BigIntegerField(default=0)
    records_sent = models.IntegerField(default=0)
    records_received = models.IntegerField(default=0)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    session_type = models.CharField(max_length=50, default='manual')  # auto, manual, scheduled
    
    class Meta:
        db_table = 'sync_sessions'
        verbose_name = 'Sync Session'
        verbose_name_plural = 'Sync Sessions'
        indexes = [
            models.Index(fields=['device', '-started_at']),
            models.Index(fields=['-started_at']),
            models.Index(fields=['success']),
        ]
    
    def __str__(self):
        return f"Sync {self.session_type} for {self.device.device_id}"

class AnonymizedData(models.Model):
    """Store anonymized data for collective intelligence."""
    
    DATA_TYPES = [
        ('analytics', 'Analytics Data'),
        ('threats', 'Threats Data'),
        ('reports', 'Reports Data'),
        ('statistics', 'Statistics Data'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    data_type = models.CharField(max_length=20, choices=DATA_TYPES)
    anonymized_json = models.JSONField()
    original_hash = models.CharField(max_length=64)  # SHA256 hash of original data
    is_processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)
    processing_result = models.JSONField(null=True, blank=True)
    
    class Meta:
        db_table = 'anonymized_data'
        verbose_name = 'Anonymized Data'
        verbose_name_plural = 'Anonymized Data'
        indexes = [
            models.Index(fields=['data_type', '-created_at']),
            models.Index(fields=['is_processed']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.data_type} data from {self.created_at.strftime('%Y-%m-%d')}"

class GlobalThreat(models.Model):
    """Global threat intelligence database."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    threat_signature = models.CharField(max_length=255, unique=True)  # Hash-based signature
    threat_name = models.CharField(max_length=255)
    threat_type = models.CharField(max_length=100)
    first_seen = models.DateTimeField()
    last_seen = models.DateTimeField()
    detection_count = models.IntegerField(default=1)
    affected_devices = models.IntegerField(default=1)
    confidence_score = models.FloatField(default=0.5)  # 0.0 - 1.0
    risk_level = models.CharField(max_length=20, default='medium')  # low, medium, high, critical
    description = models.TextField(blank=True)
    mitigation_steps = models.TextField(blank=True)
    
    class Meta:
        db_table = 'global_threats'
        verbose_name = 'Global Threat'
        verbose_name_plural = 'Global Threats'
        indexes = [
            models.Index(fields=['threat_type', '-last_seen']),
            models.Index(fields=['risk_level']),
            models.Index(fields=['confidence_score']),
        ]
    
    def __str__(self):
        return f"{self.threat_name} ({self.risk_level})"

class DeviceThreat(models.Model):
    """Track threats detected by specific devices."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='detected_threats')
    global_threat = models.ForeignKey(GlobalThreat, on_delete=models.CASCADE)
    detected_at = models.DateTimeField(auto_now_add=True)
    local_data = models.JSONField(null=True, blank=True)  # Additional local context
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    action_taken = models.CharField(max_length=100, blank=True)  # blocked, allowed, ignored
    
    class Meta:
        db_table = 'device_threats'
        verbose_name = 'Device Threat'
        verbose_name_plural = 'Device Threats'
        unique_together = ('device', 'global_threat', 'detected_at')
        indexes = [
            models.Index(fields=['device', '-detected_at']),
            models.Index(fields=['global_threat', '-detected_at']),
            models.Index(fields=['is_acknowledged']),
        ]
    
    def __str__(self):
        return f"{self.global_threat.threat_name} on {self.device.device_id}"

class AnonymousStatistic(models.Model):
    """Collect anonymous statistics for collective intelligence."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    stat_type = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    value = models.FloatField()
    count = models.IntegerField(default=1)
    timestamp = models.DateTimeField(auto_now_add=True)
    country_code = models.CharField(max_length=3, blank=True)
    region = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'anonymous_statistics'
        verbose_name = 'Anonymous Statistic'
        verbose_name_plural = 'Anonymous Statistics'
        indexes = [
            models.Index(fields=['stat_type', 'category']),
            models.Index(fields=['-timestamp']),
            models.Index(fields=['country_code']),
        ]
    
    def __str__(self):
        return f"{self.stat_type}: {self.category} = {self.value}"