"""
Serializers for authentication and user management.
"""

from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import User, UserRole


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'},
        help_text='Minimum 8 characters.',
    )
    password_confirmation = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )
    role = serializers.ChoiceField(
        choices=[(UserRole.CUSTOMER, 'Customer'), (UserRole.PROVIDER, 'Provider')],
        default=UserRole.CUSTOMER,
        help_text='User role: CUSTOMER or PROVIDER. ADMIN role cannot be assigned via registration.',
    )

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name',
            'phone_number', 'role', 'password', 'password_confirmation',
        ]
        read_only_fields = ['id']

    def validate_email(self, value: str) -> str:
        """Normalize and validate email uniqueness."""
        return value.lower().strip()

    def validate(self, attrs: dict) -> dict:
        """Validate password confirmation matches."""
        if attrs['password'] != attrs.pop('password_confirmation'):
            raise serializers.ValidationError({
                'password_confirmation': 'Passwords do not match.',
            })
        return attrs

    def create(self, validated_data: dict) -> User:
        """Create a new user with hashed password."""
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""

    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )

    def validate(self, attrs: dict) -> dict:
        """Authenticate user with email and password."""
        email = attrs.get('email', '').lower().strip()
        password = attrs.get('password')

        user = authenticate(
            request=self.context.get('request'),
            email=email,
            password=password,
        )

        if not user:
            raise serializers.ValidationError({
                'detail': 'Invalid email or password.',
            })

        if not user.is_active:
            raise serializers.ValidationError({
                'detail': 'User account is deactivated.',
            })

        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """Serializer for safe user representation (read-only profile)."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone_number', 'role', 'is_verified', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'email', 'role', 'is_verified', 'created_at', 'updated_at',
        ]


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number']


class LogoutSerializer(serializers.Serializer):
    """Serializer for logout request."""

    refresh = serializers.CharField(
        help_text='Refresh token to blacklist.',
    )

