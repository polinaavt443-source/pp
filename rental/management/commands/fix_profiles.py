from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from rental.models import Client


class Command(BaseCommand):
    help = 'Создает профили клиентов для существующих пользователей'

    def handle(self, *args, **kwargs):
        users = User.objects.all()
        created_count = 0
        updated_count = 0

        for user in users:
            client, created = Client.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': user.get_full_name() or user.username,
                    'phone': '',
                    'passport_data': ''
                }
            )
            if created:
                created_count += 1
                self.stdout.write(f"Создан профиль для {user.username}")
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(f"Создано профилей: {created_count}"))
        self.stdout.write(self.style.SUCCESS(f"Существующих профилей: {updated_count}"))