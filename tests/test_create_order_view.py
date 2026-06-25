from decimal import Decimal

from orders.models import Good, Order, PromoCodeUsage
from orders.serializers import DiscountField
from tests.factories import make_create_order_request


def test_create_order_returns_expected_payload(client, user, good, promo_code) -> None:
    response = client.post(
        "/orders/",
        make_create_order_request(user_id=user.id, good_id=good.id, quantity=2, promo_code="SUMMER2025"),
        format="json",
    )

    assert response.status_code == 201
    assert response.json() == {
        "user_id": user.id,
        "order_id": Order.objects.get().id,
        "goods": [{"good_id": good.id, "quantity": 2, "price": 100, "discount": "0.1", "total": 180}],
        "price": 200,
        "discount": "0.1",
        "total": 180,
    }


def test_create_order_returns_404_when_user_not_found(client, good) -> None:
    response = client.post(
        "/orders/", make_create_order_request(user_id=999, good_id=good.id), format="json"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "user with id 999 not found"}


def test_create_order_returns_404_when_good_not_found(client, user) -> None:
    response = client.post(
        "/orders/", make_create_order_request(user_id=user.id, good_id=999), format="json"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "goods not found: 999"}


def test_create_order_returns_404_when_promo_code_not_found(client, user, good) -> None:
    response = client.post(
        "/orders/",
        make_create_order_request(user_id=user.id, good_id=good.id, promo_code="UNKNOWN"),
        format="json",
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "promo code not found: UNKNOWN"}


def test_create_order_returns_400_for_promo_validation_error(client, user, good, promo_code) -> None:
    promo_code.expires_at = "2020-01-01T00:00:00Z"
    promo_code.save(update_fields=["expires_at"])

    response = client.post(
        "/orders/",
        make_create_order_request(user_id=user.id, good_id=good.id, promo_code="SUMMER2025"),
        format="json",
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "promo code expired"}


def test_create_order_persists_order_and_promo_usage(client, user, good, promo_code) -> None:
    response = client.post(
        "/orders/",
        make_create_order_request(user_id=user.id, good_id=good.id, quantity=2, promo_code="SUMMER2025"),
        format="json",
    )

    assert response.status_code == 201
    assert response.json() == {
        "user_id": user.id,
        "order_id": Order.objects.get().id,
        "goods": [{"good_id": good.id, "quantity": 2, "price": 100, "discount": "0.1", "total": 180}],
        "price": 200,
        "discount": "0.1",
        "total": 180,
    }
    assert list(PromoCodeUsage.objects.values("user_id", "promo_code_id")) == [
        {"user_id": user.id, "promo_code_id": promo_code.id}
    ]


def test_create_order_applies_category_promo_only_to_matching_good(
    client, user, category, other_category, category_promo_code
) -> None:
    electronics_good = Good.objects.create(
        name="phone", price="100.00", category=category, exclude_from_promotions=False
    )
    books_good = Good.objects.create(
        name="novel", price="50.00", category=other_category, exclude_from_promotions=False
    )

    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [
                {"good_id": electronics_good.id, "quantity": 1},
                {"good_id": books_good.id, "quantity": 1},
            ],
            "promo_code": "ELECTRONICS10",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.json() == {
        "user_id": user.id,
        "order_id": Order.objects.get().id,
        "goods": [
            {"good_id": electronics_good.id, "quantity": 1, "price": 100, "discount": "0.1", "total": 90},
            {"good_id": books_good.id, "quantity": 1, "price": 50, "discount": "0", "total": 50},
        ],
        "price": 150,
        "discount": DiscountField().to_representation(Decimal("10") / Decimal("150")),
        "total": 140,
    }


def test_create_order_rejects_invalid_payload(client) -> None:
    response = client.post("/orders/", {"user_id": 1, "goods": []}, format="json")

    assert response.status_code == 400
