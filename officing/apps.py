from django.apps import AppConfig
from django.db.models.signals import post_migrate


class OfficingConfig(AppConfig):
    name = 'officing'

    def ready(self):
        from officing_web.workspaces.dev_data import create_dev_data

        post_migrate.connect(
            lambda **kwargs: create_dev_data(),
            sender=self,
            dispatch_uid="officing_create_dev_data",
        )