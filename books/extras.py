from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.http import HttpResponse
from .models import Book, Order, WishlistItem


@login_required
def wishlist(request):
    items = request.user.wishlistitem_set.select_related('book').order_by('-saved_at')
    return render(request, 'wishlist.html', {'items': items})


@login_required
@require_POST
def save_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.POST.get('remove'):
        WishlistItem.objects.filter(user=request.user, book=book).delete()
    else:
        WishlistItem.objects.get_or_create(user=request.user, book=book)
    return redirect('wishlist')


@login_required
def invoice(request, pk):
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.pagesizes import A4
    from xml.sax.saxutils import escape
    order = get_object_or_404(Order, user=request.user, pk=pk)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="BookNest-BN-{pk}.pdf"'
    doc = SimpleDocTemplate(response, pagesize=A4, title=f'BookNest BN-{pk}')
    styles = getSampleStyleSheet()
    story = []

    def line(text, style='BodyText'):
        story.append(Paragraph(escape(text), styles[style]))

    line('BookNest', 'Title')
    line(f'Order invoice   /   BN-{pk}', 'Heading1')
    line(f'{order.created:%d %b %Y}    |    Cash on Delivery    |    {order.status}')
    line('Deliver to', 'Heading2')
    line(f'{order.name}   |   {order.phone}')
    line(f'{order.address}, {order.city}, {order.state} {order.pin}')
    line('Books', 'Heading2')
    for item in order.items.all():
        line(f'{item.title}   |   {item.quantity} x INR {item.price:.2f}   =   INR {item.subtotal:.2f}')
    story.append(Spacer(1, 16))
    line(f'Total   INR {order.total:.2f}', 'Heading1')
    line('Course demonstration only. This document is not a tax invoice or proof of payment.')
    doc.build(story)
    return response
