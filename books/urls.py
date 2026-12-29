from . import extras
from django.views.generic import TemplateView
from .pages import contact
from django.urls import path
from . import views

urlpatterns = [
    path("wishlist/", extras.wishlist, name="wishlist"),
    path("wishlist/<int:pk>/", extras.save_book, name="save_book"),
    path("orders/<int:pk>/invoice/", extras.invoice, name="invoice"),
    path("about/", TemplateView.as_view(template_name="about.html"), name="about"),
    path("contact/", contact, name="contact"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.orders, name="orders"),
    path("orders/<int:pk>/", views.receipt, name="receipt"),
    path("books/<int:pk>/", views.detail, name="detail"),
    path("cart/", views.cart, name="cart"),
    path("cart/<int:pk>/", views.change_cart, name="change_cart"),
    path('', views.home, name='home'),
    path('signup/',views.signup_view,name='signup'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('account/', views.my_account, name='account'),
]