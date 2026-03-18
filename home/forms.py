from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Donation,User


class UserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'address', 'state', 'city', 'age', 'gender', 'password1', 'password2']


class ProfileEditForm(UserChangeForm):
    password = None  # Remove password field from profile edit

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'state', 'city', 'age', 'gender']


class donationform(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ["name", "email", "phone", "cause", "amount"]
