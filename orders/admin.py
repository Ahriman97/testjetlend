from django.contrib import admin

from orders.models import (
    Category,
    Good,
    Order,
    OrderItem,
    PromoCode,
    PromoCodeUsage,
    User,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    pass


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(Good)
class GoodAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "category", "exclude_from_promotions")
    list_filter = ("category", "exclude_from_promotions")


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount", "expires_at", "max_uses", "category")
    list_filter = ("category",)


@admin.register(PromoCodeUsage)
class PromoCodeUsageAdmin(admin.ModelAdmin):
    list_display = ("user", "promo_code")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "price", "discount", "total", "created_at")
    inlines = (OrderItemInline,)
