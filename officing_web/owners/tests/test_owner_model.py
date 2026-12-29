
from django.test import TestCase
from django.core.exceptions import ValidationError

from officing_web.owners.models import Owner


class OwnerModelTests(TestCase):

    def test_create_owner(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        self.assertIsNotNone(owner.pk)
        self.assertEqual(owner.name, "Jan Kowalski")
        
        
    def test_owner_str(self):
        owner = Owner.objects.create(
            name="Jan Kowalski"
        )

        self.assertEqual(str(owner), "Jan Kowalski")

    def test_owner_name_max_length(self):
        owner = Owner(name="A" * 101)

        with self.assertRaises(ValidationError):
            owner.full_clean()

    def test_owner_name_cannot_be_empty(self):
        owner = Owner(name="")

        with self.assertRaises(ValidationError):
            owner.full_clean()

