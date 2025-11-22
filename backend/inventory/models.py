from django.db import models
from django.utils import timezone
from django.db import transaction

class Product(models.Model):
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=100, unique=True, null=True, blank=True)

    unit_size = models.PositiveIntegerField(default=1)  # ex: pack de 12
    unit_name = models.CharField(max_length=50, default="unidade")

    stock_units = models.IntegerField(default=0)  # sempre em unidades básicas

    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class StockMovement(models.Model):
    KIND_CHOICES = [
        ("IN", "Entrada"),
        ("OUT", "Saída"),
        ("ADJ", "Ajuste"),
        ("SALE", "Venda"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    units = models.IntegerField()  # positivo ou negativo
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]


def change_stock(product: Product, units_delta: int, kind="ADJ", reason=""):
    with transaction.atomic():
        p = Product.objects.select_for_update().get(pk=product.pk)

        new_stock = p.stock_units + units_delta
        if new_stock < 0:
            raise ValueError("Estoque insuficiente")

        p.stock_units = new_stock
        p.save()

        StockMovement.objects.create(
            product=p,
            kind=kind,
            units=units_delta,
            reason=reason
        )

        return p
