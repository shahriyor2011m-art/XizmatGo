"""
Common views: health check, etc.
"""

from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """System health check endpoint."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=['Health'],
        summary='Health Check',
        description='Check if the API server and database are running.',
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'status': {'type': 'string', 'example': 'ok'},
                    'database': {'type': 'string', 'example': 'ok'},
                },
            }
        },
    )
    def get(self, request):
        # Check database connection
        db_status = 'ok'
        try:
            connection.ensure_connection()
        except Exception:
            db_status = 'error'

        overall_status = 'ok' if db_status == 'ok' else 'degraded'

        return Response({
            'status': overall_status,
            'database': db_status,
        })
