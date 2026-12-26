from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db.models import Q
from django.db import models

from officing_web.owners.models import Owner


class Workspace(models.Model):
    city = models.CharField(max_length=100)
    street = models.CharField(max_length=150)
    street_number = models.CharField(max_length=20) ## char for every number-letter combinations
    postal_code = models.CharField(max_length=10)
    daily_rate = models.DecimalField(max_digits=7, decimal_places=2,
                                     validators=[MinValueValidator(Decimal('0.00'))])
    deposit = models.DecimalField(max_digits=8, decimal_places=2,default=Decimal("0.00"),
                                  validators=[MinValueValidator(Decimal('0.00'))])
    is_available = models.BooleanField(default=True)
    owner = models.ForeignKey(Owner, on_delete=models.PROTECT, related_name='workspaces')
    is_deleted = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(daily_rate__gte=0),
                name='workspace_daily_rate_nonnegative'
            ),
            models.CheckConstraint(
                condition=Q(deposit__gte=0),
                name='workspace_deposit_nonnegative'
            )
        ]
    def __str__(self):
        return (
            f"{self.city}, "
            f"{self.street} {self.street_number}"
        )
