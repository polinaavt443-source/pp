from django.db import models
from django.contrib.auth.models import User

class Inventory(models.Model):
    uid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name

class Client(models.Model):
    uid = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='client_profile')
    full_name = models.CharField(max_length=200)
    passport_data = models.TextField()
    phone = models.CharField(max_length=20)

    def __str__(self):
        return self.full_name

class Employee(models.Model):
    uid = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=200)
    position = models.CharField(max_length=100)

    def __str__(self):
        return self.full_name

class RentalContract(models.Model):
    uid = models.AutoField(primary_key=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contracts')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='contracts')
    contract_date = models.DateField()
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Contract {self.uid} - {self.client.full_name}"

class InventoryIssue(models.Model):
    uid = models.AutoField(primary_key=True)
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='issues')
    return_date = models.DateField()
    defect_description = models.TextField(blank=True)
    deposit_returned = models.BooleanField(default=False)

    def __str__(self):
        return f"Issue {self.uid} - {self.inventory.name}"

class RepairRequest(models.Model):
    uid = models.AutoField(primary_key=True)
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='repairs')
    contract = models.ForeignKey(RentalContract, on_delete=models.CASCADE, related_name='repairs')
    request_date = models.DateField()
    status = models.CharField(max_length=50, default='pending')

    def __str__(self):
        return f"Repair {self.uid} - {self.inventory.name}"