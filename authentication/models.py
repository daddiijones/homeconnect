
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Additional fields
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField(max_length=100, blank=True)
    about_me = models.TextField(blank=True)
    email_is_verified = models.BooleanField(default=False)


    # Override the username field to use email as the unique identifier
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def save(self, *args, **kwargs):
        # Generate a unique UUID for the username field if it's not already set
        if not self.username:
            self.username = str(uuid.uuid4())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email
    


class Identification(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='identification')
    id_type = models.CharField(max_length=50, choices=[('Voters Card ID', 'Voters Card ID'), ('National Identity Card', 'National Identity Card')], blank=True, null=True)
    id_file = models.FileField(upload_to='identification_files/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.email}'s Identification"