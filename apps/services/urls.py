"""
URL configuration for services app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ServiceViewSet

router = DefaultRouter()
router.register('', ServiceViewSet, basename='service')

app_name = 'services'

urlpatterns = [
    path('', include(router.urls)),
]
