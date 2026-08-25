"""
Order model with validated status transitions.
"""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from apps.providers.models import ProviderProfile
from apps.services.models import Service


class OrderStatus(models.TextChoices):
    """Order status choices with defined workflow."""
    PENDING = 'PENDING', 'Pending'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    REJECTED = 'REJECTED', 'Rejected'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'


# Valid status transitions map
VALID_TRANSITIONS = {
    OrderStatus.PENDING: [
        OrderStatus.ACCEPTED,
        OrderStatus.REJECTED,
        OrderStatus.CANCELLED,
    ],
    OrderStatus.ACCEPTED: [
        OrderStatus.IN_PROGRESS,
        OrderStatus.CANCELLED,
    ],
    OrderStatus.IN_PROGRESS: [
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    ],
    OrderStatus.REJECTED: [],      # Terminal state
    OrderStatus.COMPLETED: [],     # Terminal state
    OrderStatus.CANCELLED: [],     # Terminal state
}


class Order(models.Model):
    """
    An order/booking for a service.

    Workflow: PENDING → ACCEPTED → IN_PROGRESS → COMPLETED
    Customer can CANCEL from PENDING/ACCEPTED/IN_PROGRESS.
    Provider can REJECT from PENDING.
    """

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_orders',
        help_text='Customer who placed the order.',
    )
    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='provider_orders',
        help_text='Provider receiving the order.',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
        help_text='Service being ordered.',
    )
    description = models.TextField(
        blank=True,
        default='',
        help_text='Additional details from the customer.',
    )
    scheduled_date = models.DateField(
        null=True,
        blank=True,
        help_text='Preferred date for the service.',
    )
    scheduled_time = models.TimeField(
        null=True,
        blank=True,
        help_text='Preferred time for the service.',
    )
    address = models.CharField(
        max_length=300,
        blank=True,
        default='',
        help_text='Address where the service should be performed.',
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        help_text='Agreed price for the service.',
    )
    status = models.CharField(
        max_length=15,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', 'status']),
            models.Index(fields=['provider', 'status']),
        ]

    def __str__(self) -> str:
        service_title = self.service.title if self.service else 'Deleted Service'
        return f'Order #{self.pk} — {service_title} ({self.status})'

    def transition_status(self, new_status: str) -> None:
        """
        Validate and perform a status transition.

        Raises ValidationError if the transition is not allowed.
        """
        allowed = VALID_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValidationError(
                f'Cannot transition from {self.status} to {new_status}. '
                f'Allowed transitions: {", ".join(allowed) or "none (terminal state)"}.'
            )
        self.status = new_status
        self.save(update_fields=['status', 'updated_at'])
