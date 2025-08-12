from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from django.db.models import Count, Sum, Avg
import json
import logging

from .models import (
    NetworkTraffic,
    ProcessActivity,
    SecurityEvent,
    AnonymizedReport,
    CollectiveIntelligence,
    DeviceIntelligence
)
from .serializers import (
    NetworkTrafficSerializer,
    ProcessActivitySerializer,
    SecurityEventSerializer,
    AnonymizedReportSerializer,
    CollectiveIntelligenceSerializer,
    DeviceIntelligenceSerializer
)
from apps.users.models import Device
from apps.sync.models import GlobalThreat

logger = logging.getLogger(__name__)

class AnalyticsViewSet(viewsets.ViewSet):
    """Analytics endpoints."""
    
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics."""
        try:
            # Get basic statistics
            total_devices = Device.objects.filter(is_active=True).count()
            active_devices = Device.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(hours=1)
            ).count()
            
            total_threats = GlobalThreat.objects.count()
            active_threats = GlobalThreat.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(days=1)
            ).count()
            
            total_events = SecurityEvent.objects.count()
            recent_events = SecurityEvent.objects.filter(
                timestamp__gte=timezone.now() - timezone.timedelta(hours=24)
            ).count()
            
            # Get top threats
            top_threats = GlobalThreat.objects.order_by('-detection_count')[:5]
            
            # Get recent statistics
            recent_stats = CollectiveIntelligence.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(days=7)
            ).aggregate(
                total_intelligence=Count('id'),
                avg_confidence=Avg('confidence_level')
            )
            
            return Response({
                'devices': {
                    'total': total_devices,
                    'active': active_devices,
                    'online_percentage': round((active_devices / total_devices * 100) if total_devices > 0 else 0, 2)
                },
                'threats': {
                    'total': total_threats,
                    'active': active_threats,
                    'recent_events': recent_events,
                    'top_threats': [
                        {
                            'name': threat.threat_name,
                            'count': threat.detection_count,
                            'risk': threat.risk_level
                        } for threat in top_threats
                    ]
                },
                'intelligence': {
                    'total': recent_stats.get('total_intelligence', 0),
                    'avg_confidence': round(recent_stats.get('avg_confidence', 0) or 0, 2)
                }
            })
            
        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            return Response({'error': 'Failed to get statistics'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def threat_statistics(self, request):
        """Get threat statistics."""
        try:
            # Get threats by risk level
            threats_by_risk = GlobalThreat.objects.values('risk_level').annotate(count=Count('id'))
            
            # Get threats by type
            threats_by_type = GlobalThreat.objects.values('threat_type').annotate(count=Count('id'))[:10]
            
            # Get recent threats trend
            recent_threats = GlobalThreat.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(days=30)
            ).extra(select={'date': 'date(last_seen)'}).values('date').annotate(count=Count('id')).order_by('date')
            
            return Response({
                'by_risk': list(threats_by_risk),
                'by_type': list(threats_by_type),
                'trend': list(recent_threats)
            })
            
        except Exception as e:
            logger.error(f"Error getting threat statistics: {e}")
            return Response({'error': 'Failed to get threat statistics'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def device_statistics(self, request):
        """Get device statistics."""
        try:
            # Get devices by platform
            devices_by_platform = Device.objects.values('user_agent').annotate(count=Count('id'))[:10]
            
            # Get active devices trend
            active_devices_trend = Device.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(days=30)
            ).extra(select={'date': 'date(last_seen)'}).values('date').annotate(count=Count('id')).order_by('date')
            
            # Get sync statistics
            sync_stats = {
                'total_syncs': 0,  # Will implement later
                'successful_syncs': 0,
                'failed_syncs': 0
            }
            
            return Response({
                'devices_by_platform': list(devices_by_platform),
                'active_trend': list(active_devices_trend),
                'sync_statistics': sync_stats
            })
            
        except Exception as e:
            logger.error(f"Error getting device statistics: {e}")
            return Response({'error': 'Failed to get device statistics'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def collective_intelligence(self, request):
        """Get collective intelligence data."""
        try:
            # Get intelligence by type
            intelligence_by_type = CollectiveIntelligence.objects.values('intelligence_type').annotate(
                count=Count('id'),
                avg_confidence=Avg('confidence_level')
            )
            
            # Get verified intelligence
            verified_intelligence = CollectiveIntelligence.objects.filter(verified=True).count()
            
            # Get recent intelligence
            recent_intelligence = CollectiveIntelligence.objects.filter(
                last_seen__gte=timezone.now() - timezone.timedelta(days=7)
            ).order_by('-last_seen')[:20]
            
            return Response({
                'by_type': list(intelligence_by_type),
                'verified_count': verified_intelligence,
                'recent': CollectiveIntelligenceSerializer(recent_intelligence, many=True).data
            })
            
        except Exception as e:
            logger.error(f"Error getting collective intelligence: {e}")
            return Response({'error': 'Failed to get collective intelligence'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def real_time_data(self, request):
        """Get real-time analytics data."""
        try:
            # Get recent data (last hour)
            one_hour_ago = timezone.now() - timezone.timedelta(hours=1)
            
            # Get recent events
            recent_events = SecurityEvent.objects.filter(timestamp__gte=one_hour_ago).count()
            
            # Get active devices
            active_devices = Device.objects.filter(last_seen__gte=one_hour_ago).count()
            
            # Get recent threats
            recent_threats = GlobalThreat.objects.filter(last_seen__gte=one_hour_ago).count()
            
            # Get collective intelligence updates
            recent_intelligence = CollectiveIntelligence.objects.filter(last_seen__gte=one_hour_ago).count()
            
            return Response({
                'events': recent_events,
                'active_devices': active_devices,
                'threats': recent_threats,
                'intelligence_updates': recent_intelligence,
                'timestamp': timezone.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error getting real-time data: {e}")
            return Response({'error': 'Failed to get real-time data'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def submit_feedback(self, request):
        """Submit user feedback on intelligence."""
        try:
            intelligence_id = request.data.get('intelligence_id')
            feedback_score = request.data.get('feedback_score')
            comments = request.data.get('comments', '')
            
            if not intelligence_id or feedback_score is None:
                return Response({'error': 'intelligence_id and feedback_score required'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Update device intelligence feedback
            # This would be implemented later when we have device-intelligence linking
            
            return Response({'message': 'Feedback submitted successfully'})
            
        except Exception as e:
            logger.error(f"Error submitting feedback: {e}")
            return Response({'error': 'Failed to submit feedback'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def get_global_statistics(self, request):
        """Get global statistics for dashboard."""
        try:
            # Calculate various global statistics
            stats = {
                'devices': {
                    'total': Device.objects.count(),
                    'active_today': Device.objects.filter(
                        last_seen__gte=timezone.now() - timezone.timedelta(days=1)
                    ).count(),
                    'active_this_week': Device.objects.filter(
                        last_seen__gte=timezone.now() - timezone.timedelta(weeks=1)
                    ).count()
                },
                'threats': {
                    'total': GlobalThreat.objects.count(),
                    'active_today': GlobalThreat.objects.filter(
                        last_seen__gte=timezone.now() - timezone.timedelta(days=1)
                    ).count(),
                    'high_risk': GlobalThreat.objects.filter(risk_level='high').count(),
                    'critical_risk': GlobalThreat.objects.filter(risk_level='critical').count()
                },
                'intelligence': {
                    'total': CollectiveIntelligence.objects.count(),
                    'verified': CollectiveIntelligence.objects.filter(verified=True).count(),
                    'high_confidence': CollectiveIntelligence.objects.filter(confidence_level='high').count()
                },
                'events': {
                    'total': SecurityEvent.objects.count(),
                    'today': SecurityEvent.objects.filter(
                        timestamp__gte=timezone.now().date()
                    ).count(),
                    'this_week': SecurityEvent.objects.filter(
                        timestamp__gte=timezone.now() - timezone.timedelta(weeks=1)
                    ).count()
                }
            }
            
            return Response(stats)
            
        except Exception as e:
            logger.error(f"Error getting global statistics: {e}")
            return Response({'error': 'Failed to get global statistics'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)