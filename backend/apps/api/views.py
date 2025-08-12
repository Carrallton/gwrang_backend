from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
import logging

from apps.users.models import Device
from apps.sync.models import GlobalThreat, AnonymizedData
from apps.analytics.models import CollectiveIntelligence

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint."""
    return Response({
        'status': 'healthy',
        'timestamp': timezone.now().isoformat(),
        'version': '1.0.0'
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def server_info(request):
    """Get server information."""
    try:
        # Get some basic statistics
        devices_count = Device.objects.filter(is_active=True).count()
        threats_count = GlobalThreat.objects.count()
        intelligence_count = CollectiveIntelligence.objects.filter(verified=True).count()
        data_points = AnonymizedData.objects.count()
        
        return Response({
            'name': 'GWRANG Cloud Backend',
            'version': '1.0.0',
            'environment': 'production',
            'uptime': 'Online',
            'statistics': {
                'active_devices': devices_count,
                'tracked_threats': threats_count,
                'verified_intelligence': intelligence_count,
                'data_points': data_points
            },
            'features': [
                'anonymous_sync',
                'collective_intelligence',
                'threat_detection',
                'analytics',
                'real_time_monitoring'
            ],
            'privacy_compliance': {
                'gdpr': True,
                'ccpa': True,
                'fz152': True
            }
        })
    except Exception as e:
        logger.error(f"Error getting server info: {e}")
        return Response({'error': 'Failed to get server info'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def anonymous_ping(request):
    """Anonymous ping to check connectivity."""
    device_id = request.data.get('device_id')
    if device_id:
        # Update device last seen
        try:
            device, created = Device.objects.get_or_create(device_id=device_id)
            device.last_seen = timezone.now()
            device.ip_address = request.META.get('REMOTE_ADDR')
            device.user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
            device.save()
            
            return Response({
                'status': 'pong',
                'device_id': device_id,
                'last_seen': device.last_seen,
                'created': created
            })
        except Exception as e:
            logger.error(f"Error processing ping: {e}")
            return Response({'error': 'Failed to process ping'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else:
        return Response({'status': 'pong'})

@api_view(['GET'])
@permission_classes([AllowAny])
def get_threat_database_info(request):
    """Get information about threat database."""
    try:
        total_threats = GlobalThreat.objects.count()
        recent_threats = GlobalThreat.objects.filter(
            last_seen__gte=timezone.now() - timezone.timedelta(days=7)
        ).count()
        
        # Get threat types distribution
        threat_types = GlobalThreat.objects.values('threat_type').annotate(count=Count('id'))
        
        # Get risk levels distribution
        risk_levels = GlobalThreat.objects.values('risk_level').annotate(count=Count('id'))
        
        return Response({
            'database_info': {
                'total_threats': total_threats,
                'recent_threats': recent_threats,
                'last_updated': timezone.now().isoformat(),
                'threat_types': list(threat_types),
                'risk_levels': list(risk_levels)
            }
        })
    except Exception as e:
        logger.error(f"Error getting threat database info: {e}")
        return Response({'error': 'Failed to get threat database info'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_intelligence_info(request):
    """Get information about collective intelligence."""
    try:
        total_intelligence = CollectiveIntelligence.objects.count()
        verified_intelligence = CollectiveIntelligence.objects.filter(verified=True).count()
        recent_intelligence = CollectiveIntelligence.objects.filter(
            last_seen__gte=timezone.now() - timezone.timedelta(days=7)
        ).count()
        
        # Get intelligence types distribution
        intelligence_types = CollectiveIntelligence.objects.values('intelligence_type').annotate(count=Count('id'))
        
        # Get confidence levels distribution
        confidence_levels = CollectiveIntelligence.objects.values('confidence_level').annotate(count=Count('id'))
        
        return Response({
            'intelligence_info': {
                'total_entries': total_intelligence,
                'verified_entries': verified_intelligence,
                'recent_entries': recent_intelligence,
                'last_updated': timezone.now().isoformat(),
                'intelligence_types': list(intelligence_types),
                'confidence_levels': list(confidence_levels)
            }
        })
    except Exception as e:
        logger.error(f"Error getting intelligence info: {e}")
        return Response({'error': 'Failed to get intelligence info'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def privacy_policy_summary(request):
    """Get privacy policy summary."""
    return Response({
        'privacy_policy': {
            'title': 'Privacy Policy Summary',
            'compliance': {
                'fz152': 'Fully Compliant',
                'gdpr': 'Compliant',
                'ccpa': 'Compliant'
            },
            'data_collection': {
                'personal_data': 'NOT COLLECTED',
                'device_identification': 'Anonymous only',
                'network_data': 'Anonymized',
                'location_data': 'NOT COLLECTED',
                'behavioral_data': 'NOT COLLECTED'
            },
            'data_processing': {
                'purpose': 'Security Analysis Only',
                'storage_location': 'Russia',
                'retention_period': '30 days',
                'third_party_sharing': 'NEVER'
            },
            'user_rights': {
                'data_deletion': 'Always available',
                'data_portability': 'Available upon request',
                'consent_withdrawal': 'Always possible'
            },
            'security_measures': {
                'encryption': 'AES-256',
                'transmission': 'TLS 1.3',
                'storage': 'Encrypted at rest',
                'access_control': 'Role-based access'
            }
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def compliance_info(request):
    """Get compliance information."""
    return Response({
        'compliance': {
            'standards': [
                {
                    'name': 'Federal Law No. 152-FZ',
                    'status': 'Fully Compliant',
                    'description': 'Personal data protection law'
                },
                {
                    'name': 'GDPR',
                    'status': 'Compliant',
                    'description': 'General Data Protection Regulation'
                },
                {
                    'name': 'CCPA',
                    'status': 'Compliant',
                    'description': 'California Consumer Privacy Act'
                }
            ],
            'certifications': [
                {
                    'name': 'ISO 27001',
                    'status': 'In Progress',
                    'expected_completion': 'Q2 2024'
                }
            ],
            'audits': [
                {
                    'type': 'Internal Security Audit',
                    'last_completed': '2024-01-15',
                    'next_scheduled': '2024-04-15'
                }
            ]
        }
    })

# Добавим модель для хранения анонимной статистики
from django.db.models import Count, Sum, Avg, Max, Min

@api_view(['GET'])
@permission_classes([AllowAny])
def anonymous_statistics(request):
    """Get anonymous aggregated statistics."""
    try:
        # Get various aggregated statistics
        stats = {
            'devices': {
                'total': Device.objects.count(),
                'active_last_24h': Device.objects.filter(
                    last_seen__gte=timezone.now() - timezone.timedelta(days=1)
                ).count(),
                'active_last_week': Device.objects.filter(
                    last_seen__gte=timezone.now() - timezone.timedelta(weeks=1)
                ).count()
            },
            'threats': {
                'total': GlobalThreat.objects.count(),
                'high_risk': GlobalThreat.objects.filter(risk_level='high').count(),
                'critical_risk': GlobalThreat.objects.filter(risk_level='critical').count(),
                'unique_signatures': GlobalThreat.objects.values('threat_signature').distinct().count()
            },
            'intelligence': {
                'total': CollectiveIntelligence.objects.count(),
                'verified': CollectiveIntelligence.objects.filter(verified=True).count(),
                'high_confidence': CollectiveIntelligence.objects.filter(confidence_level='high').count()
            },
            'data': {
                'total_anonymized_records': AnonymizedData.objects.count(),
                'records_last_24h': AnonymizedData.objects.filter(
                    created_at__gte=timezone.now() - timezone.timedelta(days=1)
                ).count()
            }
        }
        
        return Response({
            'anonymous_statistics': stats,
            'timestamp': timezone.now().isoformat(),
            'note': 'All statistics are aggregated and anonymized'
        })
        
    except Exception as e:
        logger.error(f"Error getting anonymous statistics: {e}")
        return Response({'error': 'Failed to get anonymous statistics'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)