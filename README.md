# orders-app

HTTP API для создания заказов с промокодами.

## Архитектурные решения.
1. 
## Запуск

```bash
make dev
```

Приложение будет доступно на http://127.0.0.1:8000

## Пример запроса

```bash
curl -X POST http://127.0.0.1:8000/orders/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "goods": [
      {"good_id": 1, "quantity": 2}
    ],
    "promo_code": "SUMMER2025"
  }'
```

Пример ответа:

```json
{
  "user_id": 1,
  "order_id": 1,
  "goods": [
    {
      "good_id": 1,
      "quantity": 2,
      "price": 100,
      "discount": "0.1",
      "total": 180
    }
  ],
  "price": 200,
  "discount": "0.1",
  "total": 180
}
```

Поле `promo_code` необязательно — его можно не передавать.
