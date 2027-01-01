from decimal import Decimal

from rest_framework import serializers
from officing_web.workspaces.models import Workspace
from officing_web.owners.serializers import OwnerResponseSerializer

class CreateWorkspaceSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=100)
    street = serializers.CharField(max_length=150)
    street_number = serializers.CharField(max_length=20)
    postal_code = serializers.RegexField(
        regex=r"^\d{2}-\d{3}$",
        error_messages={
            "invalid": "Postal code must have format NN-NNN."
        }
    )

    daily_rate = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    deposit = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )

    owner_id = serializers.IntegerField(min_value=1)

    is_available = serializers.BooleanField(
        required=False,
        default=True,
    )

class UpdateWorkspaceSerializer(serializers.Serializer):
    daily_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    is_available = serializers.BooleanField()


class WorkspaceResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()

    address = serializers.SerializerMethodField()

    daily_rate = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
    )

    deposit = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
    )

    is_available = serializers.BooleanField()

    owner  = OwnerResponseSerializer(read_only=True)

    def get_address(self, workspace):
        return (
            f"{workspace.city}, "
            f"{workspace.street} {workspace.street_number}, "
            f"{workspace.postal_code}"
        )

class PaginationQuerySerializer(serializers.Serializer):
    page = serializers.IntegerField(
        min_value=1,
        required=False,
        default=1,
    )

    page_size = serializers.IntegerField(
        min_value=1,
        max_value=100,
        required=False,
        default=10,
    )

class WorkspaceListResponseSerializer(serializers.Serializer):
    workspaces = WorkspaceResponseSerializer(many=True)
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    total_results = serializers.IntegerField()
    has_next = serializers.BooleanField()