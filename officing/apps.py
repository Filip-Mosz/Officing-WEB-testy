from django.apps import AppConfig
from django.db.models.signals import post_migrate


class OfficingConfig(AppConfig):
    name = 'officing'

    def ready(self):
        from officing_web.workspaces.dev_data import create_dev_data

        def create_dev_data_on_migrate(**kwargs):
            create_dev_data()

        post_migrate.connect(
            create_dev_data_on_migrate,
            dispatch_uid="officing_create_dev_data",
            weak=False,
        )