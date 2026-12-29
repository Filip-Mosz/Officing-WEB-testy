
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

