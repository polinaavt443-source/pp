from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Inventory, Client, Employee, RentalContract, InventoryIssue, RepairRequest
from .forms import RegistrationForm


def home(request):
    """Главная страница"""
    inventory_count = Inventory.objects.count()
    active_contracts = RentalContract.objects.count()
    context = {
        'inventory_count': inventory_count,
        'active_contracts': active_contracts,
    }
    return render(request, 'home.html', context)


def register(request):
    """Регистрация клиента"""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}! Вы успешно зарегистрированы.')
            return redirect('home')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = RegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def user_login(request):
    """Вход на сайт"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'С возвращением, {user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')
    return render(request, 'registration/login.html')


def user_logout(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('home')


def inventory_list(request):
    """Список всего инвентаря"""
    items = Inventory.objects.all()
    return render(request, 'inventory/list.html', {'items': items})


def inventory_detail(request, pk):
    """Детали инвентаря"""
    item = get_object_or_404(Inventory, pk=pk)
    return render(request, 'inventory/detail.html', {'item': item})


@login_required
def create_contract(request):
    """Создание договора проката"""
    # Получаем или создаем профиль клиента
    client, created = Client.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': request.user.get_full_name() or request.user.username,
            'phone': '',
            'passport_data': ''
        }
    )

    if created:
        messages.info(request,
                      'Для вас автоматически создан профиль клиента. Пожалуйста, заполните данные в личном кабинете.')

    if request.method == 'POST':
        employee_name = request.POST.get('employee_name')
        inventory_ids = request.POST.getlist('inventory_ids')
        deposit = request.POST.get('deposit')

        if not inventory_ids:
            messages.error(request, 'Выберите хотя бы один предмет инвентаря.')
            inventory = Inventory.objects.all()
            return render(request, 'contracts/create.html', {'inventory': inventory, 'client': client})

        employee, _ = Employee.objects.get_or_create(
            full_name=employee_name,
            defaults={'position': 'Менеджер'}
        )

        contract = RentalContract.objects.create(
            client=client,
            employee=employee,
            contract_date=timezone.now().date(),
            deposit_amount=deposit
        )

        messages.success(request, f'Договор №{contract.uid} успешно создан!')
        return redirect('contract_detail', pk=contract.uid)

    inventory = Inventory.objects.all()
    return render(request, 'contracts/create.html', {'inventory': inventory, 'client': client})


@login_required
def contract_list(request):
    """Список договоров (клиент видит только свои)"""
    if request.user.is_staff:
        contracts = RentalContract.objects.all().order_by('-contract_date')
    else:
        # Получаем или создаем профиль клиента
        client, created = Client.objects.get_or_create(
            user=request.user,
            defaults={
                'full_name': request.user.get_full_name() or request.user.username,
                'phone': '',
                'passport_data': ''
            }
        )

        if created:
            messages.info(request, 'Для вас создан профиль клиента. Пожалуйста, заполните данные в личном кабинете.')

        contracts = RentalContract.objects.filter(client=client).order_by('-contract_date')

    return render(request, 'contracts/list.html', {'contracts': contracts})


@login_required
def contract_detail(request, pk):
    """Детали договора"""
    contract = get_object_or_404(RentalContract, pk=pk)

    if not request.user.is_staff:
        try:
            if contract.client.user != request.user:
                messages.error(request, 'У вас нет доступа к этому договору.')
                return redirect('contract_list')
        except AttributeError:
            messages.error(request, 'У вас нет доступа к этому договору.')
            return redirect('contract_list')

    repair_requests = RepairRequest.objects.filter(contract=contract)

    context = {
        'contract': contract,
        'repair_requests': repair_requests,
    }
    return render(request, 'contracts/detail.html', context)


@login_required
def return_inventory(request, contract_pk):
    """Возврат инвентаря (только для персонала)"""
    if not request.user.is_staff:
        messages.error(request, 'Только сотрудники могут оформлять возврат.')
        return redirect('contract_list')

    contract = get_object_or_404(RentalContract, pk=contract_pk)

    if request.method == 'POST':
        inventory_id = request.POST.get('inventory_id')
        defect_desc = request.POST.get('defect_description')
        return_deposit = request.POST.get('return_deposit') == 'on'

        inventory = get_object_or_404(Inventory, pk=inventory_id)

        InventoryIssue.objects.create(
            inventory=inventory,
            return_date=timezone.now().date(),
            defect_description=defect_desc,
            deposit_returned=return_deposit
        )

        messages.success(request, f'Инвентарь "{inventory.name}" возвращен')
        return redirect('contract_detail', pk=contract_pk)

    return render(request, 'contracts/return.html', {'contract': contract})


@login_required
def create_repair(request, contract_pk):
    """Заявка на ремонт"""
    contract = get_object_or_404(RentalContract, pk=contract_pk)

    if not request.user.is_staff:
        try:
            if contract.client.user != request.user:
                messages.error(request, 'У вас нет доступа к этому договору.')
                return redirect('contract_list')
        except AttributeError:
            messages.error(request, 'У вас нет доступа к этому договору.')
            return redirect('contract_list')

    if request.method == 'POST':
        inventory_id = request.POST.get('inventory_id')

        if not inventory_id:
            messages.error(request, 'Выберите инвентарь для ремонта.')
            inventory = Inventory.objects.all()
            return render(request, 'contracts/repair.html', {'contract': contract, 'inventory': inventory})

        RepairRequest.objects.create(
            inventory_id=inventory_id,
            contract=contract,
            request_date=timezone.now().date(),
            status='pending'
        )

        messages.success(request, 'Заявка на ремонт отправлена')
        return redirect('contract_detail', pk=contract_pk)

    inventory = Inventory.objects.all()
    return render(request, 'contracts/repair.html', {'contract': contract, 'inventory': inventory})


@login_required
def client_list(request):
    """Список клиентов (только для персонала)"""
    if not request.user.is_staff:
        messages.error(request, 'Доступ только для сотрудников.')
        return redirect('home')

    clients = Client.objects.all()
    return render(request, 'clients/list.html', {'clients': clients})


@login_required
def client_detail(request, pk):
    """Детали клиента"""
    client = get_object_or_404(Client, pk=pk)

    if not request.user.is_staff and client.user != request.user:
        messages.error(request, 'У вас нет доступа к этой информации.')
        return redirect('home')

    contracts = RentalContract.objects.filter(client=client)
    return render(request, 'clients/detail.html', {'client': client, 'contracts': contracts})


@login_required
def profile(request):
    """Личный кабинет"""
    client, created = Client.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': request.user.get_full_name() or request.user.username,
            'phone': '',
            'passport_data': ''
        }
    )

    if created:
        messages.info(request, 'Профиль создан! Заполните данные.')

    if request.method == 'POST':
        client.full_name = request.POST.get('full_name')
        client.phone = request.POST.get('phone')
        client.passport_data = request.POST.get('passport_data')
        client.save()
        messages.success(request, 'Профиль обновлен!')
        return redirect('profile')

    return render(request, 'profile.html', {'client': client})