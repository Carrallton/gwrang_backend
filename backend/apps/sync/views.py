from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
import json
import hashlib
import logging

from .models import (
    SyncSession, 
    AnonymizedData, 
    GlobalThreat, 
    DeviceThreat, 
    AnonymousStatistic
)
from .serializers import (
    SyncSessionSerializer,
    AnonymizedDataSerializer,
    GlobalThreatSerializer,
    DeviceThreatSerializer,
    AnonymousStatisticSerializer
)
from apps.users.models import Device

logger = logging.getLogger(__name__)

class SyncViewSet(viewsets.ViewSet):
    """Sync management endpoints."""
    
    permission_classes = [AllowAny]  # Allow anonymous sync
    
    @action(detail=False, methods=['post'])
    def start_session(self, request):
        """Start a new sync session."""
        device_id = request.data.get('device_id')
        session_type = request.data.get('session_type', 'manual')
        
        if not device_id:
            return Response({'error': 'device_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Get or create device
            device, created = Device.objects.get_or_create(device_id=device_id)
            if created:
                logger.info(f"New device created during sync: {device_id}")
            
            # Update device info
            device.last_seen = timezone.now()
            device.ip_address = request.META.get('REMOTE_ADDR')
            device.user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
            device.save()
            
            # Create sync session
            sync_session = SyncSession.objects.create(
                device=device,
                session_type=session_type
            )
            
            return Response({
                'session_id': str(sync_session.id),
                'device_id': device_id,
                'started_at': sync_session.started_at,
                'created': created
            })
            
        except Exception as e:
            logger.error(f"Error starting sync session: {e}")
            return Response({'error': 'Failed to start session'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def upload_data(self, request):
        """Upload anonymized data from device."""
        session_id = request.data.get('session_id')
        device_id = request.data.get('device_id')
        data = request.data.get('data')
        data_type = request.data.get('data_type', 'analytics')
        
        if not session_id or not device_id or not data:
            return Response({'error': 'session_id, device_id, and data required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Validate session
            sync_session = SyncSession.objects.get(id=session_id, device__device_id=device_id)
            
            # Get device
            device = Device.objects.get(device_id=device_id)
            
            # Create anonymized data record
            original_hash = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
            
            anonymized_data = AnonymizedData.objects.create(
                device=device,
                data_type=data_type,
                anonymized_json=data,
                original_hash=original_hash
            )
            
            # Update session stats
            sync_session.records_sent += 1
            sync_session.data_sent_bytes += len(str(data))
            sync_session.save()
            
            # Process data based on type
            self._process_anonymized_data(anonymized_data, data_type, data)
            
            logger.info(f"Data uploaded: {data_type} from {device_id}")
            
            return Response({
                'data_id': str(anonymized_data.id),
                'processed': True
            })
            
        except SyncSession.DoesNotExist:
            return Response({'error': 'Invalid session'}, status=status.HTTP_400_BAD_REQUEST)
        except Device.DoesNotExist:
            return Response({'error': 'Invalid device'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error uploading data: {e}")
            return Response({'error': 'Failed to upload data'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def download_data(self, request):
        """Download data for device."""
        session_id = request.data.get('session_id')
        device_id = request.data.get('device_id')
        requested_types = request.data.get('requested_types', ['threats'])
        
        if not session_id or not device_id:
            return Response({'error': 'session_id and device_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Validate session
            sync_session = SyncSession.objects.get(id=session_id, device__device_id=device_id)
            
            # Get device
            device = Device.objects.get(device_id=device_id)
            
            # Prepare response data
            response_data = {}
            
            # Add global threats if requested
            if 'threats' in requested_types:
                global_threats = GlobalThreat.objects.filter(
                    last_seen__gte=timezone.now() - timezone.timedelta(days=30)
                ).order_by('-last_seen')[:100]
                
                response_data['global_threats'] = GlobalThreatSerializer(global_threats, many=True).data
            
            # Add collective intelligence if requested
            if 'intelligence' in requested_types:
                # This would be implemented later
                pass
            
            # Add anonymous statistics if requested
            if 'statistics' in requested_types:
                stats = AnonymousStatistic.objects.filter(
                    timestamp__gte=timezone.now() - timezone.timedelta(days=7)
                ).order_by('-timestamp')[:50]
                
                response_data['statistics'] = AnonymousStatisticSerializer(stats, many=True).data
            
            # Update session stats
            sync_session.records_received += len(response_data)
            sync_session.save()
            
            logger.info(f"Data downloaded: {list(response_data.keys())} to {device_id}")
            
            return Response(response_data)
            
        except SyncSession.DoesNotExist:
            return Response({'error': 'Invalid session'}, status=status.HTTP_400_BAD_REQUEST)
        except Device.DoesNotExist:
            return Response({'error': 'Invalid device'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error downloading data: {e}")
            return Response({'error': 'Failed to download data'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def end_session(self, request):
        """End sync session."""
        session_id = request.data.get('session_id')
        device_id = request.data.get('device_id')
        success = request.data.get('success', True)
        error_message = request.data.get('error_message', '')
        
        if not session_id or not device_id:
            return Response({'error': 'session_id and device_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Validate session
            sync_session = SyncSession.objects.get(id=session_id, device__device_id=device_id)
            
            # Complete session
            sync_session.completed_at = timezone.now()
            sync_session.duration_seconds = (sync_session.completed_at - sync_session.started_at).total_seconds()
            sync_session.success = success
            if error_message:
                sync_session.error_message = error_message[:500]  # Limit length
            sync_session.save()
            
            logger.info(f"Sync session ended: {session_id} for {device_id}")
            
            return Response({
                'message': 'Session ended successfully',
                'duration': sync_session.duration_seconds,
                'records_sent': sync_session.records_sent,
                'records_received': sync_session.records_received
            })
            
        except SyncSession.DoesNotExist:
            return Response({'error': 'Invalid session'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error ending session: {e}")
            return Response({'error': 'Failed to end session'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _process_anonymized_data(self, anonymized_data, data_type, data):
        """Process anonymized data based on its type."""
        try:
            if data_type == 'analytics':
                self._process_analytics_data(anonymized_data, data)
            elif data_type == 'threats':
                self._process_threats_data(anonymized_data, data)
            elif data_type == 'reports':
                self._process_reports_data(anonymized_data, data)
            elif data_type == 'statistics':
                self._process_statistics_data(anonymized_data, data)
        except Exception as e:
            logger.error(f"Error processing {data_type} data: {e}")
            anonymized_data.processing_result = {'error': str(e)}
            anonymized_data.save()
    
    def _process_analytics_data(self, anonymized_data, data):
        """Process analytics data."""
        try:
            # Extract and store anonymous statistics
            if 'network_usage' in data:
                for usage_record in data['network_usage']:
                    AnonymousStatistic.objects.create(
                        stat_type='network_usage',
                        category='bandwidth',
                        value=usage_record.get('bytes_sent', 0) + usage_record.get('bytes_received', 0),
                        timestamp=timezone.now()
                    )
            
            anonymized_data.is_processed = True
            anonymized_data.processed_at = timezone.now()
            anonymized_data.processing_result = {'status': 'processed'}
            anonymized_data.save()
            
        except Exception as e:
            logger.error(f"Error processing analytics data: {e}")
            anonymized_data.processing_result = {'error': str(e)}
            anonymized_data.save()
    
    def _process_threats_data(self, anonymized_data, data):
        """Process threats data."""
        try:
            # Extract threat information
            if 'threats' in data:
                for threat_record in data['threats']:
                    # Create or update global threat
                    threat_signature = hashlib.sha256(
                        f"{threat_record.get('threat_name', '')}_{threat_record.get('process_name', '')}".encode()
                    ).hexdigest()[:64]
                    
                    global_threat, created = GlobalThreat.objects.get_or_create(
                        threat_signature=threat_signature,
                        defaults={
                            'threat_name': threat_record.get('threat_name', 'Unknown Threat'),
                            'threat_type': threat_record.get('threat_type', 'unknown'),
                            'first_seen': timezone.now(),
                            'last_seen': timezone.now(),
                            'description': threat_record.get('description', ''),
                            'confidence_score': threat_record.get('confidence_score', 0.5),
                            'risk_level': threat_record.get('risk_level', 'medium')
                        }
                    )
                    
                    if not created:
                        # Update existing threat
                        global_threat.last_seen = timezone.now()
                        global_threat.detection_count += 1
                        global_threat.save()
            
            anonymized_data.is_processed = True
            anonymized_data.processed_at = timezone.now()
            anonymized_data.processing_result = {'status': 'processed', 'threats_processed': len(data.get('threats', []))}
            anonymized_data.save()
            
        except Exception as e:
            logger.error(f"Error processing threats data: {e}")
            anonymized_data.processing_result = {'error': str(e)}
            anonymized_data.save()
    
    def _process_reports_data(self, anonymized_data, data):
        """Process reports data."""
        try:
            # Store report metadata
            anonymized_data.is_processed = True
            anonymized_data.processed_at = timezone.now()
            anonymized_data.processing_result = {'status': 'processed'}
            anonymized_data.save()
            
        except Exception as e:
            logger.error(f"Error processing reports data: {e}")
            anonymized_data.processing_result = {'error': str(e)}
            anonymized_data.save()
    
    def _process_statistics_data(self, anonymized_data, data):
        """Process statistics data."""
        try:
            # Store anonymous statistics
            anonymized_data.is_processed = True
            anonymized_data.processed_at = timezone.now()
            anonymized_data.processing_result = {'status': 'processed'}
            anonymized_data.save()
            
        except Exception as e:
            logger.error(f"Error processing statistics data: {e}")
            anonymized_data.processing_result = {'error': str(e)}
            anonymized_data.save()