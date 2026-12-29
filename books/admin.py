from django.contrib import admin
from .models import Book, Category
admin.site.register(Category)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'author',
        'price',
        'stock',
        "category", "is_bestseller",
        'images',
    )

    search_fields = ('title', 'author')

    list_filter = ("category", "is_bestseller", 'created_at',)

from .models import Order, OrderItem


class Items(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('book', 'title', 'price', 'quantity')
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total', 'created', 'status')
    list_filter = ('status',)
    inlines = [Items]
    readonly_fields = ('user', 'name', 'phone', 'address', 'city', 'state', 'pin', 'total', 'created')
    exclude = ('token',)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
