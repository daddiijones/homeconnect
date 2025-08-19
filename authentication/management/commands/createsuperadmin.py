from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Create a superuser'

    def handle(self, *args, **options):
        User = get_user_model()
        username = input('Enter email: ')
        password = input('Enter password: ')

        User.objects.create_superuser(username=username, email=username, password=password)
        self.stdout.write(self.style.SUCCESS('Superuser created successfully'))


