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
from orders.serializers import CreateOrderResponseSerializer, CreateOrderSerializer


class CreateOrderView(APIView):
    def post(self, request: Request) -> Response:
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        items = [CreateOrderItemInput(good_id=item["good_id"], quantity=item["quantity"]) for item in data["goods"]]

        try:
            result = create_order(
                user_id=data["user_id"],
                items=items,
                promo_code=data.get("promo_code"),
                now=timezone.now(),
            )
        except (UserNotFound, GoodNotFound, PromoCodeNotFound) as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_404_NOT_FOUND)
        except (PromoCodeExpired, PromoCodeMaxUsesReached, PromoCodeAlreadyUsedByUser) as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_400_BAD_REQUEST)

        return Response(CreateOrderResponseSerializer(result).data, status=status.HTTP_201_CREATED)
