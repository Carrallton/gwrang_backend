from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import make_password
import logging

from .models import User, Device, UserProfile
from .serializers import (
    UserSerializer, 
    DeviceSerializer, 
    UserProfileSerializer,
    RegisterSerializer,
    LoginSerializer 
)

logger = logging.getLogger(__name__)

class UserViewSet(viewsets.ModelViewSet):
    """User management endpoints."""
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new user."""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        """Login endpoint."""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )
            if user:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                    'user': UserSerializer(user).data
                })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user info."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

class DeviceViewSet(viewsets.ModelViewSet):
    """Device management endpoints."""
    
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter devices for current user or all for admin."""
        if self.request.user.is_staff:
            return Device.objects.all()
        return Device.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register_device(self, request):
        """Register a new anonymous device."""
        device_id = request.data.get('device_id')
        if not device_id:
            return Response({'error': 'device_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create or get device
        device, created = Device.objects.get_or_create(
            device_id=device_id,
            defaults={
                'ip_address': request.META.get('REMOTE_ADDR'),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            }
        )
        
        if created:
            logger.info(f"New device registered: {device_id}")
        else:
            # Update last seen
            device.last_seen = timezone.now()
            device.ip_address = request.META.get('REMOTE_ADDR')
            device.user_agent = request.META.get('HTTP_USER_AGENT', '')
            device.save()
            logger.info(f"Device updated: {device_id}")
        
        serializer = DeviceSerializer(device)
        return Response({
            'device': serializer.data,
            'created': created
        })
    
    @action(detail=True, methods=['post'])
    def link_user(self, request, pk=None):
        """Link device to user account."""
        device = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(id=user_id)
            device.user = user
            device.save()
            
            logger.info(f"Device {device.device_id} linked to user {user.email}")
            return Response({'message': 'Device linked successfully'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def my_devices(self, request):
        """Get all devices for current user."""
        devices = Device.objects.filter(user=request.user)
        serializer = DeviceSerializer(devices, many=True)
        return Response(serializer.data)

class UserProfileViewSet(viewsets.ModelViewSet):
    """User profile management endpoints."""
    
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter profiles for current user or all for admin."""
        if self.request.user.is_staff:
            return UserProfile.objects.all()
        return UserProfile.objects.filter(user=self.request.user)