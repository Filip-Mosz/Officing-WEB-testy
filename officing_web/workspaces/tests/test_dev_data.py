from decimal import Decimal

from django.test import TestCase, override_settings

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace
from officing_web.workspaces.dev_data import create_dev_data


class DevDataTests(TestCase):

    @override_settings(DEBUG=True)
    def test_creates_development_owner_and_workspace(self):
        create_dev_data()

        owner = Owner.objects.get(name="Tove Jansson")
        workspace = Workspace.objects.get(owner=owner)

        self.assertEqual(workspace.city, "Gdynia")
        self.assertEqual(workspace.street, "Świętojańska")
        self.assertEqual(workspace.street_number, "10")
        self.assertEqual(workspace.postal_code, "81-001")
        self.assertEqual(workspace.daily_rate, Decimal("150.00"))
        self.assertEqual(workspace.deposit, Decimal("300.00"))
        self.assertTrue(workspace.is_available)
        self.assertFalse(workspace.is_deleted)

    @override_settings(DEBUG=True)
    def test_does_not_create_duplicates(self):
        create_dev_data()
        create_dev_data()

        self.assertEqual(Owner.objects.filter(name="Tove Jansson").count(), 1)
        self.assertEqual(Workspace.objects.count(), 1)

    @override_settings(DEBUG=False)
    def test_does_not_create_data_when_debug_is_false(self):
        create_dev_data()

        self.assertEqual(Owner.objects.count(), 0)
        self.assertEqual(Workspace.objects.count(), 0)