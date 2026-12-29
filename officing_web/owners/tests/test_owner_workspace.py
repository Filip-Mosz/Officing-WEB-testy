
from decimal import Decimal

from django.db.models.deletion import ProtectedError
from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace


class OwnerWorkspaceTests(TestCase):

    def setUp(self):
        self.owner = Owner.objects.create(
            name="Jan Kowalski"
        )

    def create_workspace(self, street_number):
        return Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number=street_number,
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            owner=self.owner
        )

    def test_owner_can_have_multiple_workspaces(self):
        workspace1 = self.create_workspace("54")
        workspace2 = self.create_workspace("55")

        self.assertEqual(self.owner.workspaces.count(), 2)
        self.assertIn(workspace1, self.owner.workspaces.all())
        self.assertIn(workspace2, self.owner.workspaces.all())

    def test_workspace_has_correct_owner(self):
        workspace = self.create_workspace("54")

        self.assertEqual(workspace.owner, self.owner)

    def test_owner_cannot_be_deleted_with_workspaces(self):
        self.create_workspace("54")

        with self.assertRaises(ProtectedError):
            self.owner.delete()

        self.assertTrue(
            Owner.objects.filter(pk=self.owner.pk).exists()
        )
