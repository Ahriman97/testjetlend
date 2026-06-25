from django.utils import timezone
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.domain.entities.order import OrderItemInput
from orders.domain.services.order_pricing import OrderPricingService
from orders.domain.services.promo_code import PromoCodeValidator
from orders.exceptions import (
    GoodNotFound,
    PromoCodeAlreadyUsedByUser,
    PromoCodeExpired,
    PromoCodeMaxUsesReached,
    PromoCodeNotFound,
    UserNotFound,
)
from orders.repositories import (
    DjangoGoodRepository,
    DjangoOrderRepository,
    DjangoPromoCodeRepository,
    DjangoPromoCodeUsageRepository,
    DjangoUserRepository,
)
from orders.serializers import CreateOrderResponseSerializer, CreateOrderSerializer
from orders.unit_of_work import DjangoUnitOfWork
from orders.use_cases.create_order import CreateOrderUseCase


class CreateOrderView(APIView):
    def post(self, request: Request) -> Response:
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        items = [OrderItemInput(good_id=item["good_id"], quantity=item["quantity"]) for item in data["goods"]]

        use_case = CreateOrderUseCase(
            user_repository=DjangoUserRepository(),
            good_repository=DjangoGoodRepository(),
            promo_code_repository=DjangoPromoCodeRepository(),
            promo_code_usage_repository=DjangoPromoCodeUsageRepository(),
            order_repository=DjangoOrderRepository(),
            unit_of_work=DjangoUnitOfWork(),
            pricing_service=OrderPricingService(),
            promo_validator=PromoCodeValidator(),
        )

        try:
            result = use_case.execute(
                user_id=data["user_id"], items=items, promo_code=data.get("promo_code"), now=timezone.now()
            )
        except (UserNotFound, GoodNotFound, PromoCodeNotFound) as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_404_NOT_FOUND)
        except (PromoCodeExpired, PromoCodeMaxUsesReached, PromoCodeAlreadyUsedByUser) as exc:
            return Response({"detail": exc.detail}, status=status.HTTP_400_BAD_REQUEST)

        return Response(CreateOrderResponseSerializer(result).data, status=status.HTTP_201_CREATED)
