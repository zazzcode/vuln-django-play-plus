from django.db import models


class ShelfItem(models.Model):
    sku = models.CharField(max_length=64, unique=True)
    cents = models.PositiveIntegerField()

    def __str__(self):
        return self.sku
