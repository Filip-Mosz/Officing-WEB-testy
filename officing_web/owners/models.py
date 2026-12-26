from django.db import models

class Owner(models.Model): ## Not ready will require change!!!
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name