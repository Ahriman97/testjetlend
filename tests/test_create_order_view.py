from orders.models import Good, Order, PromoCodeUsage, User


def test_create_order_returns_expected_payload(client, user, good, promo_code) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 2}],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.json() == {
        "user_id": user.id,
        "order_id": Order.objects.get().id,
        "goods": [
            {
                "good_id": good.id,
                "quantity": 2,
                "price": 100,
                "discount": "0.1",
                "total": 180,
            }
        ],
        "price": 200,
        "discount": "0.1",
        "total": 180,
    }


def test_create_order_without_promo_code(client, user, good) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 2}],
        },
        format="json",
    )

    assert response.status_code == 201
    body = response.json()
    assert body["price"] == 200
    assert body["total"] == 200
    assert body["discount"] == "0"
    assert body["goods"][0]["discount"] == "0"


def test_create_order_returns_404_when_user_not_found(client, good) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": 999,
            "goods": [{"good_id": good.id, "quantity": 1}],
        },
        format="json",
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "user with id 999 not found"}


def test_create_order_returns_404_when_good_not_found(client, user) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": 999, "quantity": 1}],
        },
        format="json",
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "goods not found: 999"}


def test_create_order_returns_404_when_promo_code_not_found(client, user, good) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 1}],
            "promo_code": "UNKNOWN",
        },
        format="json",
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "promo code not found: UNKNOWN"}


def test_create_order_rejects_expired_promo_code(client, user, good, promo_code) -> None:
    promo_code.expires_at = "2020-01-01T00:00:00Z"
    promo_code.save(update_fields=["expires_at"])

    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 1}],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "promo code expired"}


def test_create_order_rejects_reused_promo_code(client, user, good, promo_code) -> None:
    PromoCodeUsage.objects.create(user_id=user.id, promo_code_id=promo_code.id)

    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 1}],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "promo code already used by user"}


def test_create_order_rejects_promo_code_with_max_uses_reached(client, user, good, promo_code) -> None:
    promo_code.max_uses = 1
    promo_code.save(update_fields=["max_uses"])
    other_user = User.objects.create()
    PromoCodeUsage.objects.create(user_id=other_user.id, promo_code_id=promo_code.id)

    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 1}],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "promo code max uses reached"}


def test_create_order_skips_discount_for_excluded_good(client, user, good, excluded_good, promo_code) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [
                {"good_id": good.id, "quantity": 1},
                {"good_id": excluded_good.id, "quantity": 1},
            ],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert response.status_code == 201
    body = response.json()
    assert body["total"] == 140
    assert body["goods"][0]["discount"] == "0.1"
    assert body["goods"][1]["discount"] == "0"


def test_create_order_applies_category_promo_only_to_matching_goods(
    client, user, good, category_promo_code, other_category
) -> None:
    other_good = Good.objects.create(
        name="book",
        price="50.00",
        category_id=other_category.id,
        exclude_from_promotions=False,
    )

    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [
                {"good_id": good.id, "quantity": 1},
                {"good_id": other_good.id, "quantity": 1},
            ],
            "promo_code": "ELECTRONICS10",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.json()["total"] == 140


def test_create_order_records_promo_usage(client, user, good, promo_code) -> None:
    client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 1}],
            "promo_code": "SUMMER2025",
        },
        format="json",
    )

    assert PromoCodeUsage.objects.filter(user_id=user.id, promo_code_id=promo_code.id).count() == 1


def test_create_order_persists_order_items(client, user, good) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": user.id,
            "goods": [{"good_id": good.id, "quantity": 2}],
        },
        format="json",
    )

    order = Order.objects.get(id=response.json()["order_id"])
    items = list(order.items.all())
    assert len(items) == 1
    assert items[0].good_id == good.id
    assert items[0].quantity == 2


def test_create_order_rejects_invalid_payload(client) -> None:
    response = client.post(
        "/orders/",
        {
            "user_id": 1,
            "goods": [],
        },
        format="json",
    )

    assert response.status_code == 400
