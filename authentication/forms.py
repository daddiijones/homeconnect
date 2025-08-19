from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
import uuid

class CustomUserCreationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['readonly'] = True  # Make username field read-only
        self.fields['username'].widget.attrs['style'] = 'display:none'  # Hide username field
        self.fields['username'].required = False  # Make username field not required

    def clean_username(self):
        # Since the username field is not used, return a dummy value
        return str(uuid.uuid4())

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = str(uuid.uuid4())  # Generate UUID for username
        if commit:
            user.save()
        return user

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'first_name', 'last_name']