"""
Custom exception handler for consistent API error responses.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that wraps all error responses in a consistent format:

    {
        "success": false,
        "message": "Error description",
        "errors": { ... }
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        errors = {}
        message = 'An error occurred.'

        if isinstance(response.data, dict):
            # Extract 'detail' if present
            if 'detail' in response.data:
                message = str(response.data['detail'])
            else:
                errors = response.data
                message = 'Validation error.' if response.status_code == 400 else 'An error occurred.'
        elif isinstance(response.data, list):
            message = response.data[0] if response.data else 'An error occurred.'
            errors = {'non_field_errors': response.data}

        # Map status codes to human-readable messages
        status_messages = {
            400: 'Bad request.',
            401: 'Authentication required.',
            403: 'Permission denied.',
            404: 'Not found.',
            405: 'Method not allowed.',
            409: 'Conflict.',
            429: 'Too many requests.',
            500: 'Internal server error.',
        }

        if message == 'An error occurred.':
            message = status_messages.get(response.status_code, message)

        response.data = {
            'success': False,
            'message': message,
            'errors': errors,
        }

    return response
