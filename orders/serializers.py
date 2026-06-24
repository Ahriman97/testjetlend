from rest_framework import serializers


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
