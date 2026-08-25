"""
Tests for orders app — creation, permissions, status transitions.
"""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.categories.models import Category
from apps.orders.models import Order, OrderStatus
from apps.providers.models import ProviderProfile
from apps.services.models import Service


class OrderTests(TestCase):
    """Test order creation and status transitions."""

    def setUp(self):
        self.client = APIClient()

        # Create category and provider
        self.category = Category.objects.create(name='IT', slug='it')
        self.provider_user = User.objects.create_user(
            email='provider@test.com', password='TestPass123!',
            first_name='Provider', last_name='User', role=UserRole.PROVIDER,
        )
        self.provider_profile = ProviderProfile.objects.get(user=self.provider_user)
        self.service = Service.objects.create(
            provider=self.provider_profile, category=self.category,
            title='Test Service', price=Decimal('100000'),
        )

        # Create customers
        self.customer1 = User.objects.create_user(
            email='customer1@test.com', password='TestPass123!',
            first_name='Customer1', last_name='User', role=UserRole.CUSTOMER,
        )
        self.customer2 = User.objects.create_user(
            email='customer2@test.com', password='TestPass123!',
            first_name='Customer2', last_name='User', role=UserRole.CUSTOMER,
        )

        # Get tokens
        self.customer1_token = self._login('customer1@test.com')
        self.customer2_token = self._login('customer2@test.com')
        self.provider_token = self._login('provider@test.com')

    def _login(self, email):
        response = self.client.post(
            reverse('accounts:login'),
            {'email': email, 'password': 'TestPass123!'},
            format='json',
        )
        return response.data['data']['tokens']['access']

    def test_customer_create_order(self):
        """Test customer can create an order."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.customer1_token}')
        data = {
            'service': self.service.id,
            'description': 'Need computer repair',
            'address': 'Toshkent, Chilanzar',
        }
        response = self.client.post(reverse('orders:order-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['status'], OrderStatus.PENDING)

    def test_customer_cannot_see_other_orders(self):
        """Test customer can only see their own orders."""
        # Create order for customer1
        order = Order.objects.create(
            customer=self.customer1, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
        )
        # Try to list as customer2
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.customer2_token}')
        response = self.client.get(reverse('orders:order-list'))
        self.assertEqual(response.data['count'], 0)

    def test_provider_accept_order(self):
        """Test provider can accept a pending order."""
        order = Order.objects.create(
            customer=self.customer1, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
        )
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.provider_token}')
        response = self.client.post(
            reverse('orders:order-accept', kwargs={'pk': order.pk}),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['status'], OrderStatus.ACCEPTED)

    def test_invalid_status_transition(self):
        """Test that invalid status transitions are rejected."""
        order = Order.objects.create(
            customer=self.customer1, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
            status=OrderStatus.COMPLETED,
        )
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.provider_token}')
        response = self.client.post(
            reverse('orders:order-accept', kwargs={'pk': order.pk}),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_full_order_workflow(self):
        """Test complete order workflow: PENDING → ACCEPTED → IN_PROGRESS → COMPLETED."""
        order = Order.objects.create(
            customer=self.customer1, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
        )
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.provider_token}')

        # Accept
        response = self.client.post(reverse('orders:order-accept', kwargs={'pk': order.pk}))
        self.assertEqual(response.data['data']['status'], OrderStatus.ACCEPTED)

        # Start
        response = self.client.post(reverse('orders:order-start', kwargs={'pk': order.pk}))
        self.assertEqual(response.data['data']['status'], OrderStatus.IN_PROGRESS)

        # Complete
        response = self.client.post(reverse('orders:order-complete', kwargs={'pk': order.pk}))
        self.assertEqual(response.data['data']['status'], OrderStatus.COMPLETED)

    def test_customer_cancel_pending(self):
        """Test customer can cancel a pending order."""
        order = Order.objects.create(
            customer=self.customer1, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
        )
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.customer1_token}')
        response = self.client.post(
            reverse('orders:order-cancel', kwargs={'pk': order.pk}),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['status'], OrderStatus.CANCELLED)

    def test_inactive_service_order_blocked(self):
        """Test ordering an inactive service is blocked."""
        self.service.is_active = False
        self.service.save()

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.customer1_token}')
        data = {'service': self.service.id, 'address': 'Test'}
        response = self.client.post(reverse('orders:order-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
