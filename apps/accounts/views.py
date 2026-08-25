"""
Authentication and user management views.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .models import User
from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    RegisterSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


@extend_schema(
    tags=['Auth'],
    summary='Register a new user',
    description='Create a new Customer or Provider account. ADMIN role cannot be assigned via registration.',
    responses={201: UserSerializer},
)
class RegisterView(generics.CreateAPIView):
    """Register a new user account."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        user_data = UserSerializer(user).data

        return Response(
            {
                'success': True,
                'message': 'Registration successful.',
                'data': {
                    'user': user_data,
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh),
                    },
                },
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(
    tags=['Auth'],
    summary='Login',
    description='Authenticate with email and password. Returns JWT access and refresh tokens.',
)
class LoginView(APIView):
    """Authenticate user and return JWT tokens."""

    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        user_data = UserSerializer(user).data

        return Response(
            {
                'success': True,
                'message': 'Login successful.',
                'data': {
                    'user': user_data,
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh),
                    },
                },
            },
            status=status.HTTP_200_OK,
        )


@extend_schema_view(
    get=extend_schema(
        tags=['Auth'],
        summary='Get current user profile',
        description='Returns the authenticated user\'s profile information.',
    ),
    patch=extend_schema(
        tags=['Auth'],
        summary='Update current user profile',
        description='Update the authenticated user\'s first name, last name, or phone number.',
    ),
)
class MeView(generics.RetrieveUpdateAPIView):
    """Get or update the current user's profile."""

    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return UserUpdateSerializer
        return UserSerializer

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return Response({
            'success': True,
            'data': serializer.data,
        })

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        serializer = self.get_serializer(
            self.get_object(), data=request.data, partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        user_data = UserSerializer(self.get_object()).data
        return Response({
            'success': True,
            'message': 'Profile updated successfully.',
            'data': user_data,
        })


@extend_schema(
    tags=['Auth'],
    summary='Logout',
    description='Blacklist the refresh token to logout the user.',
)
class LogoutView(APIView):
    """Logout by blacklisting the refresh token."""

    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response(
                {'success': False, 'message': 'Refresh token is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response(
                {'success': False, 'message': 'Invalid or expired token.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {'success': True, 'message': 'Logout successful.'},
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=['Auth'],
    summary='Refresh JWT token',
    description='Get a new access token using a valid refresh token.',
)
class CustomTokenRefreshView(TokenRefreshView):
    """Custom token refresh view with consistent response format."""
    pass
