from django.shortcuts import render,redirect
from django.contrib.auth import login,authenticate,logout
from .forms import SignupForm,LoginForm
from .models import Book
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme


from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .models import Category
from .cart import cart_summary


def home(request):
    books = Book.objects.select_related('category').order_by('-created_at')
    q = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '')
    author = request.GET.get('author', '')
    best = request.GET.get('best') == '1'
    if q:
        books = books.filter(Q(title__icontains=q) | Q(author__icontains=q))
    if genre:
        books = books.filter(category__name=genre)
    if author:
        books = books.filter(author=author)
    if best:
        books = books.filter(is_bestseller=True)
    return render(request, 'home.html', {
        'books': books, 'q': q, 'genre': genre, 'author': author, 'best': best,
        'genres': Category.objects.order_by('name'),
        'authors': Book.objects.order_by('author').values_list('author', flat=True).distinct(),
    })


def detail(request, pk):
    return render(request, 'detail.html', {'book': get_object_or_404(Book, pk=pk)})


def cart(request):
    rows, total = cart_summary(request)
    return render(request, 'cart.html', {'rows': rows, 'total': total})


@require_POST
def change_cart(request, pk):
    items = request.session.get('cart', {})
    key = str(pk)
    action = request.POST.get('action')
    if action == 'remove':
        items.pop(key, None)
    else:
        book = get_object_or_404(Book, pk=pk)
        try:
            qty = int(request.POST.get('qty', '1'))
        except ValueError:
            qty = 0
        if action not in ('add', 'update') or qty < 1:
            messages.error(request, 'Enter a positive whole number.')
            return redirect('cart')
        if action == 'add':
            qty += items.get(key, 0)
        if qty > book.stock:
            messages.error(request, f'{book.title} has only {book.stock} available.')
            return redirect('cart')
        items[key] = qty
    request.session['cart'] = items
    messages.success(request, {"add": "Book added to your bag.", "update": "Quantity updated.", "remove": "Book removed."}[action])
    return redirect('cart')


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)  

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request,username=username,password=password)

            if user is not None:
                login(request,user)
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()}
                ):
                     return redirect(next_url)

                return redirect('home')

            else:
                form.add_error(None,"Invalid username or password")

    else:
            form = LoginForm()

    return render(request,'login.html',{
        'form':form
    })        


def signup_view(request):
    if request.method == 'POST':
      form = SignupForm(request.POST)

      if form.is_valid():
         user = form.save()
         login(request,user)
         return redirect('home')

    else:
         form = SignupForm()   

    return render(request,'signup.html',{
        'form':form
    })


@require_POST
def logout_view(request):

    logout(request)

    return redirect('home')


@login_required
def my_account(request):
    return render(request, 'account.html', {'orders': request.user.order_set.order_by('-pk')[:3]})


from uuid import uuid4
from django.db import transaction, IntegrityError
from django.db.models import F
from .forms import CheckoutForm
from .models import Order, OrderItem


@login_required
def checkout(request):
    rows, total = cart_summary(request)
    if not rows:
        return redirect('cart')
    snapshot = [[r['book'].pk, r['qty'], str(r['book'].price)] for r in rows]
    form = CheckoutForm(request.POST if request.method == 'POST' else None,
                        initial={'name': request.user.get_full_name()})
    if request.method == 'GET':
        request.session['checkout'] = [uuid4().hex, snapshot]
    token = request.session.get('checkout', [None])[0]
    if request.method == 'POST':
        if not token or request.session['checkout'] != [request.POST.get('token'), snapshot]:
            messages.error(request, 'Please review your latest cart and start checkout again.')
            return redirect('cart')
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.user = request.user
                    order.total = total
                    order.token = token
                    order.save()
                    for row in rows:
                        book, qty = row['book'], row['qty']
                        updated = Book.objects.filter(pk=book.pk, stock__gte=qty,
                                                      price=book.price).update(stock=F('stock') - qty)
                        if not updated:
                            raise ValueError('Stock or price changed. Review your bag.')
                        OrderItem.objects.create(order=order, book=book, title=book.title,
                                                 price=book.price, quantity=qty)
            except ValueError as error:
                messages.error(request, str(error))
                return redirect('cart')
            except IntegrityError:
                order = get_object_or_404(Order, user=request.user, token=token)
            request.session.pop('checkout', None)
            request.session['cart'] = {}
            return redirect('receipt', pk=order.pk)
    return render(request, 'checkout.html', dict(form=form, rows=rows, total=total, token=token))


@login_required
def orders(request):
    return render(request, 'orders.html', {'orders': request.user.order_set.order_by('-pk')})


@login_required
def receipt(request, pk):
    order = get_object_or_404(Order, user=request.user, pk=pk)
    return render(request, 'receipt.html', {'order': order})
