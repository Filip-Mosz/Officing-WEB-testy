from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.owners.repositories import DjangoOwnerRepository
from officing_web.workspaces.models import Workspace


class OwnerRepositoryTests(TestCase):

    def setUp(self):
        self.repository = DjangoOwnerRepository()

    def test_create_owner(self):
        owner = self.repository.create({
            "name": "Jan Kowalski"
        })

        self.assertIsNotNone(owner.pk)
        self.assertEqual(owner.name, "Jan Kowalski")

        self.assertTrue(
            Owner.objects.filter(pk=owner.pk).exists()
        )

    def test_get_owner_by_id(self):
        created_owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        owner = self.repository.get_by_id(created_owner.pk)

        self.assertIsNotNone(owner)
        self.assertEqual(owner.pk, created_owner.pk)
        self.assertEqual(owner.name, "Jan Kowalski")        
        
    def test_get_owner_by_id_returns_none_when_not_found(self):
        owner = self.repository.get_by_id(99999)

        self.assertIsNone(owner)        
        
    def test_get_all_owners(self):
        owner1 = Owner.objects.create(name="Jan Kowalski")
        owner2 = Owner.objects.create(name="Anna Nowak")
        owner3 = Owner.objects.create(name="Piotr Wiśniewski")

        owners = self.repository.get_all()

        self.assertEqual(len(owners), 3)
        self.assertEqual(
            owners,
            [owner1, owner2, owner3]
        )
        
    def test_update_owner(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        updated_owner = self.repository.update(
            owner,
            {"name": "Jan Nowak"}
        )

        self.assertIsNotNone(updated_owner)
        self.assertEqual(updated_owner.name, "Jan Nowak")

        owner_from_db = Owner.objects.get(pk=owner.pk)
        self.assertEqual(owner_from_db.name, "Jan Nowak")

    def test_update_owner_with_empty_data(self):
        owner = Owner.objects.create(name="Jan Kowalski")

        updated_owner = self.repository.update(owner, {})

        self.assertEqual(updated_owner.name, "Jan Kowalski")
        self.assertEqual(updated_owner.pk, owner.pk)

    def test_update_owner_with_invalid_field(self):
        owner = Owner.objects.create(name="Jan Kowalski")

        with self.assertRaises(ValidationError):
            self.repository.update(
                owner,
                {"id": 123}
            )

    def test_update_unsaved_owner(self):
        owner = Owner(name="Jan Kowalski")

        result = self.repository.update(
            owner,
            {"name": "Jan Nowak"}
        )

        self.assertIsNone(result)

    def test_delete_owner(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        result = self.repository.delete(owner.pk)

        self.assertTrue(result)
        self.assertFalse(
            Owner.objects.filter(pk=owner.pk).exists()
        )

    def test_delete_nonexistent_owner(self):
        result = self.repository.delete(99999)

        self.assertFalse(result)


    def test_delete_owner_with_workspaces_raises_protected_error(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            owner=owner
        )

        with self.assertRaises(ProtectedError):
            self.repository.delete(owner.pk)

        self.assertTrue(
            Owner.objects.filter(pk=owner.pk).exists()
        )

    def test_update_owner_with_invalid_name(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        with self.assertRaises(ValidationError):
            self.repository.update(
                owner,
                {"name": ""}
            )

        owner.refresh_from_db()

        self.assertEqual(owner.name, "Jan Kowalski")


