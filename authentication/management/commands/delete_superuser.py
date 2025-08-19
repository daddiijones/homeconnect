from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Delete a superuser'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username of the superuser to delete')

    def handle(self, *args, **options):
        User = get_user_model()
        username = options['username']

        try:
            user = User.objects.get(username=username, is_superuser=True)
            user.delete()
            self.stdout.write(self.style.SUCCESS(f'Superuser "{username}" deleted successfully'))
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Superuser "{username}" not found'))
