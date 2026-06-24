from decimal import Decimal

from django.utils import timezone
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.create_order import CreateOrderItemInput, create_order
from orders.exceptions import (
    GoodNotFound,
    PromoCodeAlreadyUsedByUser,
    PromoCodeExpired,
    PromoCodeMaxUsesReached,
    PromoCodeNotFound,
    UserNotFound,
)
from orders.serializers import CreateOrderSerializer


class CreateOrderView(APIView):
    def post(self, request: Request) -> Response:
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            result = create_order(
                user_id=data["user_id"],
                items=[
                    CreateOrderItemInput(good_id=item["good_id"], quantity=item["quantity"])
                    for item in data["goods"]
                ],
                promo_code=data.get("promo_code"),
                now=timezone.now(),
            )
        except (UserNotFound, GoodNotFound, PromoCodeNotFound) as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_404_NOT_FOUND)
        # TODO: Объеденить три исключения?
        except PromoCodeExpired as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_400_BAD_REQUEST)
        except PromoCodeMaxUsesReached as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_400_BAD_REQUEST)
        except PromoCodeAlreadyUsedByUser as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "user_id": result.user_id,
                "order_id": result.order_id,
                "goods": [_serialize_good_line(line) for line in result.goods],
                "price": _serialize_amount(result.price),
                "discount": _serialize_discount(result.discount),
                "total": _serialize_amount(result.total),
            },
            status=status.HTTP_201_CREATED,
        )


def _serialize_good_line(line: dict[str, object]) -> dict[str, object]:
    return {
        "good_id": line["good_id"],
        "quantity": line["quantity"],
        "price": _serialize_amount(line["price"]),
        "discount": _serialize_discount(line["discount"]),
        "total": _serialize_amount(line["total"]),
    }


def _serialize_amount(value: object) -> int | str:
    amount = Decimal(str(value))
    if amount == amount.to_integral_value():
        return int(amount)
    return format(amount, "f")


def _serialize_discount(value: object) -> str:
    discount = Decimal(str(value)).normalize()
    text = format(discount, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text
