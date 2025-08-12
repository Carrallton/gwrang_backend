from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Device, UserProfile

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin interface for User model."""
    
    list_display = ['email', 'username', 'is_active', 'is_verified', 'date_joined']
    search_fields = ['email', 'username']
    list_filter = ['is_active', 'is_verified', 'date_joined']
    ordering = ['-date_joined']

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    """Admin interface for Device model."""
    
    list_display = ['device_id', 'user', 'first_seen', 'last_seen', 'is_active', 'sync_enabled']
    search_fields = ['device_id', 'user__email']
    list_filter = ['is_active', 'sync_enabled', 'first_seen', 'last_seen']
    ordering = ['-last_seen']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for UserProfile model."""
    
    list_display = ['user', 'preferred_language', 'timezone']
    search_fields = ['user__email']
    list_filter = ['preferred_language', 'timezone']