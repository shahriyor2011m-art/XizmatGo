"""
Tests for reviews app — review creation, validation, rating calculation.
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


class ReviewTests(TestCase):
    """Test review creation, validation, and rating calculation."""

    def setUp(self):
        self.client = APIClient()

        # Setup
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
        self.customer = User.objects.create_user(
            email='customer@test.com', password='TestPass123!',
            first_name='Customer', last_name='User', role=UserRole.CUSTOMER,
        )

        # Create completed order
        self.completed_order = Order.objects.create(
            customer=self.customer, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
            status=OrderStatus.COMPLETED,
        )

        # Create pending order
        self.pending_order = Order.objects.create(
            customer=self.customer, provider=self.provider_profile,
            service=self.service, price=Decimal('100000'),
            status=OrderStatus.PENDING,
        )

        # Get token
        response = self.client.post(
            reverse('accounts:login'),
            {'email': 'customer@test.com', 'password': 'TestPass123!'},
            format='json',
        )
        self.token = response.data['data']['tokens']['access']

    def test_review_completed_order(self):
        """Test customer can review a completed order."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        data = {
            'order': self.completed_order.id,
            'rating': 5,
            'comment': 'Excellent service!',
        }
        response = self.client.post(reverse('reviews:review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_review_non_completed_order_blocked(self):
        """Test reviewing a non-completed order is blocked."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        data = {
            'order': self.pending_order.id,
            'rating': 3,
            'comment': 'Trying to review pending order',
        }
        response = self.client.post(reverse('reviews:review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_review_prevented(self):
        """Test that a second review for the same order is blocked."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        data = {
            'order': self.completed_order.id,
            'rating': 5,
            'comment': 'First review',
        }
        self.client.post(reverse('reviews:review-list'), data, format='json')

        # Try second review
        data['comment'] = 'Second review attempt'
        response = self.client.post(reverse('reviews:review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rating_auto_calculation(self):
        """Test provider rating is automatically updated after review."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        data = {
            'order': self.completed_order.id,
            'rating': 4,
            'comment': 'Good service',
        }
        self.client.post(reverse('reviews:review-list'), data, format='json')

        # Refresh provider profile
        self.provider_profile.refresh_from_db()
        self.assertEqual(self.provider_profile.rating, Decimal('4.00'))
        self.assertEqual(self.provider_profile.total_reviews, 1)

    def test_provider_cannot_review(self):
        """Test that providers cannot create reviews."""
        # Login as provider
        response = self.client.post(
            reverse('accounts:login'),
            {'email': 'provider@test.com', 'password': 'TestPass123!'},
            format='json',
        )
        provider_token = response.data['data']['tokens']['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {provider_token}')
        data = {
            'order': self.completed_order.id,
            'rating': 5,
            'comment': 'Self review attempt',
        }
        response = self.client.post(reverse('reviews:review-list'), data, format='json')
        # Provider is not the customer on this order, so should fail
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
