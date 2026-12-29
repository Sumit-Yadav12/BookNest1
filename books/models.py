from django.db import models

from django.core.validators import MinValueValidator


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Book(models.Model):

    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    is_bestseller = models.BooleanField(default=False)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(price__gte=0), name='book_price_nonnegative')]

    title = models.CharField(max_length=200)

    author = models.CharField(max_length=100)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2, validators=[MinValueValidator(0)]
    )

    description = models.TextField()

    images = models.ImageField(upload_to='books/',null=True,blank=True)

    stock = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Order(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    address = models.TextField(max_length=400)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    pin = models.CharField(max_length=6)
    total = models.DecimalField(max_digits=18, decimal_places=2)
    token = models.CharField(max_length=32, unique=True)
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Placed',
                              choices=[(s, s) for s in ('Placed', 'Shipped', 'Delivered')])

    def __str__(self):
        return f'BN-{self.pk} • {self.name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, null=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()

    @property
    def subtotal(self):
        return self.price * self.quantity


class WishlistItem(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'book'], name='unique_saved_book')]
