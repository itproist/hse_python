from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Car, Expense, ExpenseCategory, Fueling, Maintenance

# Форма регистрации пользователя
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

# Форма для автомобиля
class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = [
            'brand', 'model', 'year', 'license_plate', 'vin',
            'fuel_type', 'fuel_consumption', 'initial_mileage',
            'purchase_date', 'purchase_price', 'notes'
        ]
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'brand': 'Марка автомобиля',
            'model': 'Модель',
            'year': 'Год выпуска',
        }

# Форма для расхода
class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = [
            'car', 'category', 'date', 'amount', 'mileage',
            'description', 'payment_method', 'receipt',
            'is_recurring', 'recurrence_period'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Подробное описание расхода...'}),
            'car': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, user=None, **kwargs):
        super().__init__(**kwargs)
        if user:
            self.fields['car'].queryset = Car.objects.filter(user=user)
            self.fields['category'].queryset = ExpenseCategory.objects.all()

# Форма для заправки
class FuelingForm(forms.ModelForm):
    class Meta:
        model = Fueling
        fields = ['volume', 'price_per_liter', 'is_full_tank', 'station_name']
        widgets = {
            'station_name': forms.TextInput(attrs={'placeholder': 'Название АЗС'}),
        }

# Комбинированная форма для расхода с заправкой
class ExpenseWithFuelingForm(forms.ModelForm):
    volume = forms.FloatField(label="Объем (л)", min_value=0.1, required=False)
    price_per_liter = forms.DecimalField(label="Цена за литр (руб)", min_value=0.01, required=False)
    is_full_tank = forms.BooleanField(label="Полный бак", required=False)
    station_name = forms.CharField(label="АЗС", max_length=100, required=False)
    
    class Meta:
        model = Expense
        fields = [
            'car', 'category', 'date', 'amount', 'mileage',
            'description', 'payment_method', 'receipt'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, user=None, **kwargs):
        super().__init__(**kwargs)
        if user:
            self.fields['car'].queryset = Car.objects.filter(user=user)

# Форма фильтрации расходов
class ExpenseFilterForm(forms.Form):
    date_from = forms.DateField(
        label="С даты",
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_to = forms.DateField(
        label="По дату",
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    category = forms.ModelChoiceField(
        queryset=ExpenseCategory.objects.all(),
        label="Категория",
        required=False,
        empty_label="Все категории"
    )
    car = forms.ModelChoiceField(
        queryset=Car.objects.none(),
        label="Автомобиль",
        required=False,
        empty_label="Все автомобили"
    )
    amount_min = forms.DecimalField(
        label="Сумма от",
        required=False,
        min_value=0,
        decimal_places=2
    )
    amount_max = forms.DecimalField(
        label="Сумма до",
        required=False,
        min_value=0,
        decimal_places=2
    )
    
    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['car'].queryset = Car.objects.filter(user=user)