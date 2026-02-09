import django_filters
from .models import Expense, Car, ExpenseCategory
from django import forms

class ExpenseFilter(django_filters.FilterSet):
    date_range = django_filters.DateFromToRangeFilter(
        field_name='date',
        label='Период',
        widget=django_filters.widgets.RangeWidget(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    
    amount = django_filters.RangeFilter(
        field_name='amount',
        label='Сумма (руб)',
        widget=django_filters.widgets.RangeWidget(attrs={
            'class': 'form-control',
            'placeholder': 'От ... До ...'
        })
    )
    
    category = django_filters.ModelChoiceFilter(
        queryset=ExpenseCategory.objects.all(),
        label='Категория',
        empty_label='Все категории',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    car = django_filters.ModelChoiceFilter(
        queryset=Car.objects.none(),
        label='Автомобиль',
        empty_label='Все автомобили',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    payment_method = django_filters.ChoiceFilter(
        choices=Expense.PAYMENT_METHODS,
        label='Способ оплаты',
        empty_label='Все способы',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    class Meta:
        model = Expense
        fields = ['category', 'car', 'payment_method']
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.filters['car'].queryset = Car.objects.filter(user=user)
    
    @property
    def qs(self):
        queryset = super().qs
        # Сортировка по умолчанию
        return queryset.order_by('-date')

class CarFilter(django_filters.FilterSet):
    brand = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Марка',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите марку...'
        })
    )
    
    year = django_filters.RangeFilter(
        label='Год выпуска',
        widget=django_filters.widgets.RangeWidget(attrs={
            'class': 'form-control',
            'placeholder': 'От ... До ...'
        })
    )
    
    fuel_type = django_filters.ChoiceFilter(
        choices=Car.FUEL_TYPES,
        label='Тип топлива',
        empty_label='Все типы',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    class Meta:
        model = Car
        fields = ['brand', 'year', 'fuel_type']