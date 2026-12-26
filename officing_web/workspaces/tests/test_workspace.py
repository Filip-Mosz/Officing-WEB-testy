from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.core.exceptions import ValidationError
from officing_web.workspaces.models import Workspace
from officing_web.owners.models import Owner


class WorkspaceTests(TestCase):

    def setUp(self):
        self.owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        self.workspace1 = Workspace(
            city="Gdynia",
            street="Świętojańska",
            street_number = '54',
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            owner= self.owner
            ## deposit=0,           by default
            ## is_available=True,   by default
            ## is_deleted=False     by default
        )


    def test_create_workplace(self): ##checks if workspace can be created without issues
        self.workspace1.save()

        self.assertIsNotNone(self.workspace1.pk)
        self.assertEqual(self.workspace1.city, "Gdynia")
        self.assertEqual(self.workspace1.street, "Świętojańska")
        self.assertEqual(self.workspace1.street_number, "54")
        self.assertEqual(self.workspace1.postal_code, "81-393")
        self.assertEqual(self.workspace1.daily_rate, Decimal("200.00"))
        self.assertEqual(self.workspace1.owner, self.owner)

    def test_workspace_with_default_values(self): ##checks if default values are assigned correctly
        self.assertEqual(self.workspace1.deposit, Decimal("0.00"))
        self.assertTrue(self.workspace1.is_available)
        self.assertFalse(self.workspace1.is_deleted)

    def test_deposit_cannot_be_negative(self): ## checks if error is thrown on negative value of deposit
        self.workspace1.deposit = -1
        with self.assertRaises(ValidationError):
            self.workspace1.full_clean()

    def test_workspace_owner_relationship(self): ##checks relation workspace - owner
        self.workspace1.save()

        # Workspace -> Owner
        self.assertEqual(self.workspace1.owner, self.owner)

        # Owner -> Workspace
        self.assertIn(self.workspace1, self.owner.workspaces.all()
        )

    def test_database_rejects_zero_daily_rate(self):
        workspace = Workspace(
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("0.00"),
            deposit=Decimal("0.00"),
            owner=self.owner,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                workspace.save()

    def test_workspace_cannot_have_nonexistent_owner(self): ##checks if error occurs when workspace owned by nonexistent owner
        nonexistent_owner = self.owner.pk + 10000

        self.assertFalse(Owner.objects.filter(pk=nonexistent_owner).exists())

        workspace = Workspace(
            city="Gdynia",
            street="Wrocławska",
            street_number="103",
            postal_code="81-530",
            daily_rate=Decimal("150.00"),
            owner_id=nonexistent_owner,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                workspace.save()
                from django.db import connection
                connection.check_constraints()

    def test_workspace_soft_delete(self):  ##checks if solt delete works
        self.workspace1.save()

        self.workspace1.is_deleted = True
        self.workspace1.save(update_fields=["is_deleted"])

        workspace_from_db = Workspace.objects.get(pk=self.workspace1.pk)

        self.assertTrue(workspace_from_db.is_deleted)
        self.assertTrue(Workspace.objects.filter(pk=self.workspace1.pk).exists())

    def test_daily_rate_must_be_greater_than_zero(self):
        workspace = Workspace(
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("0.00"),
            deposit=Decimal("0.00"),
            owner=self.owner,
        )

        with self.assertRaises(ValidationError):
            workspace.full_clean()