from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

class UploadFileForm(forms.Form):
    file = forms.FileField(
        label='Select CSV File',
        help_text='Upload a CSV file containing financial transaction data'
    )