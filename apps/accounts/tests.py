"""
Tests for accounts app — registration, login, JWT, permissions.
"""

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole


class RegistrationTests(TestCase):
    """Test user registration endpoint."""

    def setUp(self):
        self.client = APIClient()
        self.url = reverse('accounts:register')

    def test_register_customer_success(self):
        """Test successful customer registration."""
        data = {
            'email': 'customer@test.com',
            'first_name': 'Test',
            'last_name': 'Customer',
            'phone_number': '+998901234567',
            'password': 'TestPass123!',
            'password_confirmation': 'TestPass123!',
            'role': 'CUSTOMER',
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertIn('tokens', response.data['data'])
        self.assertEqual(response.data['data']['user']['role'], 'CUSTOMER')

    def test_register_provider_success(self):
        """Test successful provider registration."""
        data = {
            'email': 'provider@test.com',
            'first_name': 'Test',
            'last_name': 'Provider',
            'phone_number': '+998901234568',
            'password': 'TestPass123!',
            'password_confirmation': 'TestPass123!',
            'role': 'PROVIDER',
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['user']['role'], 'PROVIDER')

    def test_register_admin_blocked(self):
        """Test that ADMIN role cannot be assigned via registration."""
        data = {
            'email': 'admin@test.com',
            'first_name': 'Test',
            'last_name': 'Admin',
            'password': 'TestPass123!',
            'password_confirmation': 'TestPass123!',
            'role': 'ADMIN',
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email(self):
        """Test registration with existing email fails."""
        User.objects.create_user(
            email='existing@test.com',
            password='TestPass123!',
            first_name='Existing',
            last_name='User',
        )
        data = {
            'email': 'existing@test.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password': 'TestPass123!',
            'password_confirmation': 'TestPass123!',
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_password_mismatch(self):
        """Test registration with mismatched passwords fails."""
        data = {
            'email': 'test@test.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password': 'TestPass123!',
            'password_confirmation': 'DifferentPass!',
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(TestCase):
    """Test login endpoint."""

    def setUp(self):
        self.client = APIClient()
        self.url = reverse('accounts:login')
        self.user = User.objects.create_user(
            email='test@test.com',
            password='TestPass123!',
            first_name='Test',
            last_name='User',
        )

    def test_login_success(self):
        """Test successful login returns JWT tokens."""
        data = {'email': 'test@test.com', 'password': 'TestPass123!'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('access', response.data['data']['tokens'])
        self.assertIn('refresh', response.data['data']['tokens'])

    def test_login_invalid_credentials(self):
        """Test login with wrong password fails."""
        data = {'email': 'test@test.com', 'password': 'WrongPass!'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class JWTTests(TestCase):
    """Test JWT authentication flow."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='test@test.com',
            password='TestPass123!',
            first_name='Test',
            last_name='User',
        )
        # Login to get tokens
        response = self.client.post(
            reverse('accounts:login'),
            {'email': 'test@test.com', 'password': 'TestPass123!'},
            format='json',
        )
        self.tokens = response.data['data']['tokens']

    def test_access_protected_endpoint(self):
        """Test accessing protected endpoint with valid token."""
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.tokens['access']}")
        response = self.client.get(reverse('accounts:me'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_access_protected_without_token(self):
        """Test accessing protected endpoint without token fails."""
        response = self.client.get(reverse('accounts:me'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        """Test refreshing access token."""
        response = self.client.post(
            reverse('accounts:token-refresh'),
            {'refresh': self.tokens['refresh']},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
