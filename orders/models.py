from django.db import models


class UserModel(models.Model):
    class Meta:
        db_table = "users"

    def __str__(self) -> str:
        return f"User #{self.pk}"


class CategoryModel(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        db_table = "categories"

    def __str__(self) -> str:
        return self.name


class GoodModel(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.ForeignKey(CategoryModel, on_delete=models.PROTECT, related_name="goods")
    exclude_from_promotions = models.BooleanField(default=False)

    class Meta:
        db_table = "goods"

    def __str__(self) -> str:
        return self.name


class PromoCodeModel(models.Model):
    code = models.CharField(max_length=64, unique=True)
    discount = models.DecimalField(max_digits=5, decimal_places=4)
    expires_at = models.DateTimeField()
    max_uses = models.PositiveIntegerField()
    category = models.ForeignKey(
        CategoryModel,
        on_delete=models.PROTECT,
        related_name="promo_codes",
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "promo_codes"

    def __str__(self) -> str:
        return self.code


class PromoCodeUsageModel(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="promo_code_usages")
    promo_code = models.ForeignKey(PromoCodeModel, on_delete=models.CASCADE, related_name="usages")

    class Meta:
        db_table = "promo_code_usages"
        constraints = [
            models.UniqueConstraint(fields=["user", "promo_code"], name="unique_user_promo_code"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} -> promo #{self.promo_code_id}"


class OrderModel(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.PROTECT, related_name="orders")
    price = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=4)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "orders"

    def __str__(self) -> str:
        return f"Order #{self.pk}"


class OrderItemModel(models.Model):
    order = models.ForeignKey(OrderModel, on_delete=models.CASCADE, related_name="items")
    good = models.ForeignKey(GoodModel, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=5, decimal_places=4)
    total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = "order_items"

    def __str__(self) -> str:
        return f"Order #{self.order_id} / good #{self.good_id}"
