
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
