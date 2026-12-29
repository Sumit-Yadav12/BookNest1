from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage, get_connection
from django.shortcuts import render, redirect


class ContactForm(forms.Form):
    name = forms.CharField(max_length=80)
    email = forms.EmailField()
    message = forms.CharField(max_length=1500, widget=forms.Textarea(attrs={'rows': 5}))


def contact(request):
    form = ContactForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        inbox = get_connection('django.core.mail.backends.filebased.EmailBackend',
                               file_path=str(settings.BASE_DIR / 'demo_inbox'))
        EmailMessage('BookNest enquiry', data['name'] + '\n\n' + data['message'],
                     to=['support@booknest.invalid'], reply_to=[data['email']],
                     connection=inbox).send()
        messages.success(request, 'Message saved in the local demo inbox.')
        return redirect('contact')
    return render(request, 'contact.html', {'form': form})
