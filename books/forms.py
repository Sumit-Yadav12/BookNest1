from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

#create a signup class
class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username','email','password1','password2']


class LoginForm(forms.Form):

    username = forms.CharField(
        max_length=150,
        label="Username"
    )

    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput,
        label="Password"
    )

from .models import Order


class CheckoutForm(forms.ModelForm):
    phone = forms.RegexField(r'^[6-9][0-9]{9}$', label='Mobile number',
                             error_messages={'invalid': 'Enter a 10-digit Indian mobile number.'})
    pin = forms.RegexField(r'^[1-9][0-9]{5}$', label='PIN code',
                           error_messages={'invalid': 'Enter a valid 6-digit PIN code.'})

    class Meta:
        model = Order
        fields = ['name', 'phone', 'address', 'city', 'state', 'pin']
        widgets = {'address': forms.Textarea(attrs={'rows': 3})}
