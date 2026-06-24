from decimal import Decimal

from rest_framework import serializers


class AmountField(serializers.Field):
    def to_representation(self, value: object) -> int | str:
        amount = Decimal(str(value))
        if amount == amount.to_integral_value():
            return int(amount)
        return format(amount, "f")


class DiscountField(serializers.Field):
    def to_representation(self, value: object) -> str:
        discount = Decimal(str(value)).normalize()
        text = format(discount, "f")
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text


class CreateOrderGoodSerializer(serializers.Serializer):
    good_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)


class CreateOrderSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(min_value=1)
    goods = CreateOrderGoodSerializer(many=True, allow_empty=False)
    promo_code = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    def validate_promo_code(self, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        return value


class CreateOrderGoodLineResponseSerializer(serializers.Serializer):
    good_id = serializers.IntegerField()
    quantity = serializers.IntegerField()
    price = AmountField()
    discount = DiscountField()
    total = AmountField()


class CreateOrderResponseSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    order_id = serializers.IntegerField()
    goods = CreateOrderGoodLineResponseSerializer(many=True)
    price = AmountField()
    discount = DiscountField()
    total = AmountField()
