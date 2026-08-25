"""
Tests for services app — CRUD, permissions, filtering.
"""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.categories.models import Category
from apps.providers.models import ProviderProfile
from apps.services.models import PriceType, Service


class ServiceTests(TestCase):
    """Test service CRUD and permissions."""

    def setUp(self):
        self.client = APIClient()

        # Create category
        self.category = Category.objects.create(
            name='IT Services', slug='it-services',
        )

        # Create provider
        self.provider_user = User.objects.create_user(
            email='provider@test.com',
            password='TestPass123!',
            first_name='Provider',
            last_name='User',
            role=UserRole.PROVIDER,
        )
        self.provider_profile = ProviderProfile.objects.get(user=self.provider_user)

        # Create customer
        self.customer_user = User.objects.create_user(
            email='customer@test.com',
            password='TestPass123!',
            first_name='Customer',
            last_name='User',
            role=UserRole.CUSTOMER,
        )

        # Login provider
        response = self.client.post(
            reverse('accounts:login'),
            {'email': 'provider@test.com', 'password': 'TestPass123!'},
            format='json',
        )
        self.provider_token = response.data['data']['tokens']['access']

        # Login customer
        response = self.client.post(
            reverse('accounts:login'),
            {'email': 'customer@test.com', 'password': 'TestPass123!'},
            format='json',
        )
        self.customer_token = response.data['data']['tokens']['access']

    def test_provider_create_service(self):
        """Test provider can create a service."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.provider_token}')
        data = {
            'category': self.category.id,
            'title': 'Test Service',
            'description': 'Test description',
            'price': '100000',
            'price_type': PriceType.FIXED,
            'location': 'Toshkent',
        }
        response = self.client.post(reverse('services:service-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_customer_cannot_create_service(self):
        """Test customer cannot create a service."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.customer_token}')
        data = {
            'category': self.category.id,
            'title': 'Test Service',
            'price': '100000',
            'price_type': PriceType.FIXED,
        }
        response = self.client.post(reverse('services:service-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_list_services(self):
        """Test anyone can list active services."""
        Service.objects.create(
            provider=self.provider_profile,
            category=self.category,
            title='Public Service',
            price=Decimal('100000'),
        )
        response = self.client.get(reverse('services:service-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_search_services(self):
        """Test search by title."""
        Service.objects.create(
            provider=self.provider_profile,
            category=self.category,
            title='Computer Repair',
            price=Decimal('100000'),
        )
        Service.objects.create(
            provider=self.provider_profile,
            category=self.category,
            title='Math Tutoring',
            price=Decimal('50000'),
        )
        response = self.client.get(
            reverse('services:service-list'), {'search': 'computer'},
        )
        self.assertEqual(response.data['count'], 1)

    def test_filter_by_price_range(self):
        """Test filtering by min and max price."""
        Service.objects.create(
            provider=self.provider_profile,
            category=self.category,
            title='Cheap Service',
            price=Decimal('50000'),
        )
        Service.objects.create(
            provider=self.provider_profile,
            category=self.category,
            title='Expensive Service',
            price=Decimal('500000'),
        )
        response = self.client.get(
            reverse('services:service-list'),
            {'min_price': 100000, 'max_price': 600000},
        )
        self.assertEqual(response.data['count'], 1)
