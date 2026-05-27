from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Аутентификация
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),

    # Инвентарь
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/<int:pk>/', views.inventory_detail, name='inventory_detail'),

    # Договоры
    path('contracts/', views.contract_list, name='contract_list'),
    path('contracts/create/', views.create_contract, name='create_contract'),
    path('contracts/<int:pk>/', views.contract_detail, name='contract_detail'),
    path('contracts/<int:contract_pk>/return/', views.return_inventory, name='return_inventory'),
    path('contracts/<int:contract_pk>/repair/', views.create_repair, name='create_repair'),

    # Клиенты
    path('clients/', views.client_list, name='client_list'),
    path('clients/<int:pk>/', views.client_detail, name='client_detail'),
]