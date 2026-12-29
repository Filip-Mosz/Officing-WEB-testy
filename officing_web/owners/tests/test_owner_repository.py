
from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.owners.repositories import DjangoOwnerRepository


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


