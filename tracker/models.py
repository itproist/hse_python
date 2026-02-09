from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.urls import reverse
from django.utils import timezone

# Модель для автомобиля
class Car(models.Model):
    FUEL_TYPES = [
        ('petrol_92', 'АИ-92'),
        ('petrol_95', 'АИ-95'),
        ('petrol_98', 'АИ-98'),
        ('diesel', 'Дизель'),
        ('gas', 'Газ'),
        ('electric', 'Электро'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cars')
    brand = models.CharField(max_length=50, verbose_name="Марка")
    model = models.CharField(max_length=50, verbose_name="Модель")
    year = models.IntegerField(verbose_name="Год выпуска")
    license_plate = models.CharField(max_length=15, verbose_name="Гос. номер", blank=True)
    vin = models.CharField(max_length=17, verbose_name="VIN-код", blank=True)
    fuel_type = models.CharField(max_length=20, choices=FUEL_TYPES, verbose_name="Тип топлива")
    fuel_consumption = models.FloatField(
        verbose_name="Расход (л/100км)",
        validators=[MinValueValidator(0)],
        default=10.0
    )
    initial_mileage = models.IntegerField(verbose_name="Начальный пробег", default=0)
    purchase_date = models.DateField(verbose_name="Дата покупки", null=True, blank=True)
    purchase_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Цена покупки",
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    notes = models.TextField(verbose_name="Примечания", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ['-purchase_date']
    
    def __str__(self):
        return f"{self.brand} {self.model} ({self.year})"
    
    def get_absolute_url(self):
        return reverse('car_detail', kwargs={'pk': self.pk})
    
    def total_expenses(self):
        """Общая сумма расходов на автомобиль"""
        return sum(exp.amount for exp in self.expenses.all())
    
    def current_mileage(self):
        """Текущий пробег (последняя запись)"""
        last_expense = self.expenses.filter(mileage__isnull=False).order_by('-date').first()
        return last_expense.mileage if last_expense else self.initial_mileage
    
    def cost_per_km(self):
        """Стоимость 1 км пробега"""
        expenses = self.expenses.all()
        if expenses.count() > 1 and self.current_mileage() > self.initial_mileage:
            total_expenses = self.total_expenses()
            distance = self.current_mileage() - self.initial_mileage
            if distance > 0:
                return total_expenses / distance
        return 0
    
    def total_expenses(self):
        """Общая сумма расходов на автомобиль"""
        return sum(exp.amount for exp in self.expenses.all()) or 0
    
    def current_mileage(self):
        """Текущий пробег (последняя запись)"""
        last_expense = self.expenses.filter(mileage__isnull=False).order_by('-date').first()
        return last_expense.mileage if last_expense else self.initial_mileage

# Модель для категорий расходов
class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    description = models.TextField(verbose_name="Описание", blank=True)
    icon = models.CharField(max_length=50, default='fa-tag', verbose_name="Иконка")
    color = models.CharField(max_length=7, default='#0d6efd', verbose_name="Цвет")
    
    class Meta:
        verbose_name = "Категория расходов"
        verbose_name_plural = "Категории расходов"
        ordering = ['name']
    
    def __str__(self):
        return self.name

# Основная модель для расходов
class Expense(models.Model):
    PAYMENT_METHODS = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('transfer', 'Безналичный перевод'),
        ('loan', 'Кредит/Рассрочка'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='expenses', verbose_name="Автомобиль")
    category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT, verbose_name="Категория")
    
    date = models.DateField(verbose_name="Дата расхода")
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма",
        validators=[MinValueValidator(0.01)]
    )
    mileage = models.IntegerField(verbose_name="Пробег на момент расхода", null=True, blank=True)
    description = models.TextField(verbose_name="Описание", blank=True)
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default='cash',
        verbose_name="Способ оплаты"
    )
    receipt = models.ImageField(
        upload_to='receipts/%Y/%m/%d/',
        verbose_name="Чек/фото",
        null=True,
        blank=True
    )
    is_recurring = models.BooleanField(default=False, verbose_name="Регулярный расход")
    recurrence_period = models.CharField(
        max_length=20,
        choices=[
            ('daily', 'Ежедневно'),
            ('weekly', 'Еженедельно'),
            ('monthly', 'Ежемесячно'),
            ('yearly', 'Ежегодно'),
        ],
        blank=True,
        verbose_name="Период повторения"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Расход"
        verbose_name_plural = "Расходы"
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.date}: {self.category} - {self.amount} руб."
    
    def get_absolute_url(self):
        return reverse('expense_detail', kwargs={'pk': self.pk})
    
    def cost_per_km(self):
        """Расчет стоимости 1 км пробега"""
        if self.mileage:
            # Найдем предыдущий расход по этому автомобилю с указанием пробега
            prev_expense = Expense.objects.filter(
                car=self.car,
                date__lt=self.date,
                mileage__isnull=False
            ).order_by('-date').first()
            
            if prev_expense and prev_expense.mileage and self.mileage > prev_expense.mileage:
                distance = self.mileage - prev_expense.mileage
                if distance > 0:
                    return self.amount / distance
        return None
    
    def is_fueling(self):
        """Проверка, является ли расход заправкой"""
        return self.category.name.lower() in ['топливо', 'заправка', 'бензин', 'дизель']

# Модель для заправок (дополнительные данные)
class Fueling(models.Model):
    expense = models.OneToOneField(Expense, on_delete=models.CASCADE, related_name='fueling_detail')
    volume = models.FloatField(verbose_name="Объем (л)", validators=[MinValueValidator(0.1)])
    price_per_liter = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name="Цена за литр",
        validators=[MinValueValidator(0.01)]
    )
    is_full_tank = models.BooleanField(default=False, verbose_name="Полный бак")
    station_name = models.CharField(max_length=100, verbose_name="АЗС", blank=True)
    
    class Meta:
        verbose_name = "Заправка"
        verbose_name_plural = "Заправки"
    
    def __str__(self):
        return f"{self.expense.date}: {self.volume}л по {self.price_per_liter} руб."

# Модель для техобслуживания
class Maintenance(models.Model):
    expense = models.OneToOneField(Expense, on_delete=models.CASCADE, related_name='maintenance_detail')
    service_type = models.CharField(max_length=100, verbose_name="Вид обслуживания")
    next_service_date = models.DateField(verbose_name="Дата следующего ТО", null=True, blank=True)
    next_service_mileage = models.IntegerField(verbose_name="Пробег следующего ТО", null=True, blank=True)
    
    class Meta:
        verbose_name = "Техобслуживание"
        verbose_name_plural = "Техобслуживание"
    
    def __str__(self):
        return f"{self.service_type} - {self.expense.date}"