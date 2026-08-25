"""
URL configuration for providers app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProviderMeView, ProviderViewSet

router = DefaultRouter()
router.register('', ProviderViewSet, basename='provider')

app_name = 'providers'

urlpatterns = [
    path('me/', ProviderMeView.as_view(), name='provider-me'),
    path('', include(router.urls)),
]
