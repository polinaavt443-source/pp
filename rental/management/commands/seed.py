from django.core.management.base import BaseCommand
from rental.models import Inventory, Client, Employee, RentalContract
from datetime import date


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        # Очистка
        Inventory.objects.all().delete()
        Client.objects.all().delete()
        Employee.objects.all().delete()

        # Инвентарь
        items = [
            ("Горные лыжи Atomic", "Лыжи", 1500),
            ("Сноуборд Burton", "Сноуборд", 2000),
            ("Лыжные палки", "Аксессуары", 300),
            ("Ботинки Salomon", "Обувь", 800),
            ("Шлем", "Защита", 500),
        ]
        for name, type_, price in items:
            Inventory.objects.create(name=name, type=type_, price=price)

        # Сотрудник
        emp = Employee.objects.create(full_name="Иван Петров", position="Старший менеджер")

        # Клиенты
        client1 = Client.objects.create(
            full_name="Анна Смирнова",
            passport_data="1234 567890",
            phone="+7 (999) 123-45-67"
        )

        # Договоры
        RentalContract.objects.create(
            client=client1,
            employee=emp,
            contract_date=date.today(),
            deposit_amount=5000
        )

        print("Тестовые данные добавлены!")