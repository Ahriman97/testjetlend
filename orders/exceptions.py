class UserNotFound(Exception):
    def __init__(self, user_id: int) -> None:
        self.detail = f"user with id {user_id} not found"
        super().__init__(self.detail)


class GoodNotFound(Exception):
    def __init__(self, good_ids: list[int]) -> None:
        ids = ", ".join(str(good_id) for good_id in sorted(good_ids))
        self.detail = f"goods not found: {ids}"
        super().__init__(self.detail)


class PromoCodeNotFound(Exception):
    def __init__(self, code: str) -> None:
        self.detail = f"promo code not found: {code}"
        super().__init__(self.detail)


class PromoCodeExpired(Exception):
    def __init__(self, detail: str = "promo code expired") -> None:
        super().__init__(detail)
        self.detail = detail


class PromoCodeMaxUsesReached(Exception):
    def __init__(self, detail: str = "promo code max uses reached") -> None:
        super().__init__(detail)
        self.detail = detail


class PromoCodeAlreadyUsedByUser(Exception):
    def __init__(self, detail: str = "promo code already used by user") -> None:
        super().__init__(detail)
        self.detail = detail
