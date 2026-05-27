from django.contrib import admin
from .models import Inventory, Client, Employee, RentalContract, InventoryIssue, RepairRequest

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['uid', 'name', 'type', 'price']
    search_fields = ['name', 'type']

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['uid', 'full_name', 'phone']
    search_fields = ['full_name', 'phone']

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['uid', 'full_name', 'position']

@admin.register(RentalContract)
class RentalContractAdmin(admin.ModelAdmin):
    list_display = ['uid', 'client', 'employee', 'contract_date', 'deposit_amount']
    list_filter = ['contract_date']

@admin.register(InventoryIssue)
class InventoryIssueAdmin(admin.ModelAdmin):
    list_display = ['uid', 'inventory', 'return_date', 'deposit_returned']
    list_filter = ['deposit_returned']

@admin.register(RepairRequest)
class RepairRequestAdmin(admin.ModelAdmin):
    list_display = ['uid', 'inventory', 'contract', 'request_date', 'status']
    list_filter = ['status']