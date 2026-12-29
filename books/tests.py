from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from .models import Book, Category


class StoreTests(TestCase):
    def setUp(self):
        genre = Category.objects.create(name='History')
        self.book = Book.objects.create(title='Old Town', author='Roy', stock=3,
                                        category=genre, is_bestseller=True,
                                        description='A story', price='99.50')
        self.url = reverse('change_cart', args=[self.book.pk])

    def test_filters(self):
        Book.objects.create(title='Other title', author='Jones', price=12)
        for params in [{'best':1}, {'q':'roy'}, {'q':'old'}, {'genre':'History'}, {'author':'Roy'}]:
            page = self.client.get('/', params)
            self.assertContains(page, 'Old Town')
            self.assertNotContains(page, 'Other title')

    def test_detail(self):
        self.assertContains(self.client.get(reverse('detail', args=[self.book.pk])), 'Add to Cart')
        self.assertEqual(self.client.get('/books/9999/').status_code, 404)

    def test_cart(self):
        for _ in range(2):
            self.client.post(self.url, {'action':'add'})
        self.assertContains(self.client.get('/cart/'), '₹199.00')
        self.client.post(self.url, {'action':'update', 'qty':3})
        self.assertContains(self.client.get('/'), 'Shopping bag, 3 items')
        self.client.post(self.url, {'action':'remove'})
        self.assertContains(self.client.get('/cart/'), 'bag is empty')

    def test_stock(self):
        for qty in ['0','-1','4','x']:
            self.client.post(self.url, {'action':'add', 'qty':qty})
            self.assertFalse(self.client.session.get('cart'))
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_login_and_cart(self):
        self.client.post(self.url, {'action':'add'})
        password = '  Spaces43!river  '
        self.client.post('/signup/', dict(username='reader', email='r@example.org',
                                          password1=password, password2=password))
        self.assertContains(self.client.get('/account/'), 'Shopping bag, 1 item')
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        self.client.post('/logout/')
        self.client.post(self.url, {'action':'add'})
        self.client.post('/login/', dict(username='reader', password=password))
        self.assertContains(self.client.get('/account/'), 'Shopping bag, 1 item')

    def test_price(self):
        self.book.price = -1
        with self.assertRaises(ValidationError):
            self.book.full_clean()


from django.contrib.auth.models import User
from .models import Order


class CheckoutTests(TestCase):
    def setUp(self):
        self.reader = User.objects.create_user('buyer')
        self.book = Book.objects.create(title='River', price='125.50', stock=3)
        self.client.post(reverse('change_cart', args=[self.book.pk]), {'action':'add', 'qty':2})
        self.data = dict(name='Test User', phone='9876543210', address='Demo Road',
                         city='Delhi', state='Delhi', pin='110001', total='1')

    def start(self):
        self.client.force_login(self.reader)
        self.data['token'] = self.client.get('/checkout/').context['token']

    def test_guest(self):
        self.assertRedirects(self.client.get('/checkout/'), '/login/?next=/checkout/')

    def test_purchase(self):
        self.start()
        result = self.client.post('/checkout/', self.data, follow=True)
        self.assertContains(result, 'Order confirmed')
        self.assertContains(result, '₹251.00')
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 1)
        self.assertFalse(self.client.session['cart'])
        self.client.post('/checkout/', self.data)
        order = Order.objects.get()
        self.assertEqual(order.items.get().quantity, 2)
        self.assertContains(self.client.get('/orders/'), f'BN-{order.pk}')
        self.assertContains(self.client.get('/account/'), f'BN-{order.pk}')
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.get(reverse('receipt', args=[order.pk])).status_code, 404)
        self.assertNotContains(self.client.get('/orders/'), f'BN-{order.pk}')

    def test_bad_address(self):
        self.start()
        result = self.client.post('/checkout/', dict(self.data, pin='12', phone='x'))
        self.assertEqual(len(result.context['form'].errors), 2)
        self.assertFalse(Order.objects.exists())

    def test_rollback(self):
        second = Book.objects.create(title='Zoo', price=40, stock=1)
        self.client.post(reverse('change_cart', args=[second.pk]), {'action':'add'})
        self.start()
        second.stock = 0
        second.save()
        self.client.post('/checkout/', self.data)
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 3)
        self.assertFalse(Order.objects.exists())
        self.assertTrue(self.client.session['cart'])

    def test_price_change(self):
        self.start()
        self.book.price = 200
        self.book.save()
        self.assertRedirects(self.client.post('/checkout/', self.data), '/cart/')
        self.assertFalse(Order.objects.exists())


    def test_wishlist(self):
        self.client.force_login(self.reader)
        url = reverse('save_book', args=[self.book.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(self.reader.wishlistitem_set.count(), 1)
        self.client.force_login(User.objects.create_user('visitor'))
        self.assertNotContains(self.client.get('/wishlist/'), 'River')
        self.client.post(url, {'remove':'1'})
        self.client.force_login(self.reader)
        self.assertContains(self.client.get('/wishlist/'), 'River')
        self.client.post(url, {'remove':'1'})
        self.assertFalse(self.reader.wishlistitem_set.exists())

    def test_invoice(self):
        self.start()
        self.client.post('/checkout/', self.data)
        url = reverse('invoice', args=[Order.objects.get().pk])
        self.assertTrue(self.client.get(url).content.startswith(b'%PDF'))
        self.client.force_login(User.objects.create_user('visitor'))
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_notifications(self):
        response = self.client.post(reverse('change_cart', args=[self.book.pk]),
                                    {'action':'update','qty':1}, follow=True)
        self.assertContains(response, 'Quantity updated.')
