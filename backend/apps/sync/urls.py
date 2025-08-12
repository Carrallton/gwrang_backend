from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SyncViewSet

router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
    path('sessions/', SyncViewSet.as_view({'post': 'start_session'}), name='start-session'),
    path('upload/', SyncViewSet.as_view({'post': 'upload_data'}), name='upload-data'),
    path('download/', SyncViewSet.as_view({'post': 'download_data'}), name='download-data'),
    path('end/', SyncViewSet.as_view({'post': 'end_session'}), name='end-session'),
]