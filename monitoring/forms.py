from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import SearchQuery


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(max_length=30, required=True, label='Имя')
    last_name = forms.CharField(max_length=30, required=True, label='Фамилия')

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


class SearchQueryForm(forms.ModelForm):
    class Meta:
        model = SearchQuery
        fields = ['name', 'url', 'max_price', 'keywords', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: iPhone 13 в Москве'
            }),
            'url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.avito.ru/...'
            }),
            'max_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '50000'
            }),
            'keywords': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'новый, идеальное состояние'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'name': 'Название поиска',
            'url': 'URL поиска Avito',
            'max_price': 'Максимальная цена (руб.)',
            'keywords': 'Ключевые слова (через запятую)',
            'is_active': 'Активный поиск'
        }
