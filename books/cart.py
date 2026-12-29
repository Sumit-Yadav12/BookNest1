from .models import Book


def cart_counter(request):
    return {'cart_count': sum(request.session.get('cart', {}).values())}


def cart_summary(request):
    cart = request.session.get('cart', {})
    rows = []
    total = 0
    for book in Book.objects.filter(pk__in=cart).order_by('title'):
        qty = cart[str(book.pk)]
        subtotal = qty * book.price
        rows.append({'book': book, 'qty': qty, 'subtotal': subtotal})
        total += subtotal
    if len(rows) != len(cart):
        request.session['cart'] = {str(row['book'].pk): row['qty'] for row in rows}
    return rows, total
