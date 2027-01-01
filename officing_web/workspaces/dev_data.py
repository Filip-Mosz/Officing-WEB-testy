from django.conf import settings

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace


def create_dev_data():
    if not settings.DEBUG:
        return

    owner, _ = Owner.objects.get_or_create(
        name="Tove Jansson"
    )

    Workspace.objects.get_or_create(
        owner=owner,
        city="Gdynia",
        street="Świętojańska",
        street_number="10",
        postal_code="81-001",
        defaults={
            "daily_rate": "150.00",
            "deposit": "300.00",
            "is_available": True,
            "is_deleted": False,
        },
    )