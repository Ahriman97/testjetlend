from django.contrib import admin

from orders.models import (
    CategoryModel,
    GoodModel,
    OrderItemModel,
    OrderModel,
    PromoCodeModel,
    PromoCodeUsageModel,
    UserModel,
)


@admin.register(UserModel)
class UserAdmin(admin.ModelAdmin):
    pass


@admin.register(CategoryModel)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(GoodModel)
class GoodAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "category", "exclude_from_promotions")
    list_filter = ("category", "exclude_from_promotions")


@admin.register(PromoCodeModel)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount", "expires_at", "max_uses", "category")
    list_filter = ("category",)


@admin.register(PromoCodeUsageModel)
class PromoCodeUsageAdmin(admin.ModelAdmin):
    list_display = ("user", "promo_code")


class OrderItemInline(admin.TabularInline):
    model = OrderItemModel
    extra = 0


@admin.register(OrderModel)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "price", "discount", "total", "created_at")
    inlines = (OrderItemInline,)
