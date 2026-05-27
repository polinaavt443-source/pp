from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Client

class RegistrationForm(UserCreationForm):
    phone = forms.CharField(max_length=20, required=True, label='Телефон')
    passport_data = forms.CharField(widget=forms.Textarea, required=True, label='Паспортные данные')
    full_name = forms.CharField(max_length=200, required=True, label='ФИО')

    class Meta:
        model = User
        fields = ['username', 'full_name', 'phone', 'passport_data', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Создаем профиль клиента
            Client.objects.create(
                user=user,
                full_name=self.cleaned_data['full_name'],
                phone=self.cleaned_data['phone'],
                passport_data=self.cleaned_data['passport_data']
            )
        return user