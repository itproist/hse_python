from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Car, Expense, ExpenseCategory, Fueling, Maintenance

# Расширяем админку пользователей
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')

# Регистрируем модели
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model', 'year', 'user', 'fuel_type', 'purchase_date', 'purchase_price')
    list_filter = ('brand', 'fuel_type', 'year', 'user')
    search_fields = ('brand', 'model', 'license_plate', 'vin', 'user__username')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'brand', 'model', 'year', 'license_plate', 'vin')
        }),
        ('Технические характеристики', {
            'fields': ('fuel_type', 'fuel_consumption', 'initial_mileage')
        }),
        ('Покупка', {
            'fields': ('purchase_date', 'purchase_price', 'notes')
        }),
        ('Дополнительно', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('date', 'category', 'car', 'amount', 'user', 'payment_method')
    list_filter = ('category', 'car', 'payment_method', 'date', 'user')
    search_fields = ('description', 'car__brand', 'car__model', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'date'
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'car', 'category', 'date', 'amount')
        }),
        ('Детали', {
            'fields': ('mileage', 'description', 'payment_method', 'receipt')
        }),
        ('Повторение', {
            'fields': ('is_recurring', 'recurrence_period'),
            'classes': ('collapse',)
        }),
        ('Системные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name', 'description')

class FuelingAdmin(admin.ModelAdmin):
    list_display = ('expense', 'volume', 'price_per_liter', 'station_name', 'is_full_tank')
    list_filter = ('is_full_tank', 'station_name')
    search_fields = ('station_name', 'expense__description')

class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ('expense', 'service_type', 'next_service_date', 'next_service_mileage')
    list_filter = ('service_type', 'next_service_date')
    search_fields = ('service_type', 'expense__description')

# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Регистрируем наши модели
admin.site.register(Car, CarAdmin)
admin.site.register(Expense, ExpenseAdmin)
admin.site.register(ExpenseCategory, ExpenseCategoryAdmin)
admin.site.register(Fueling, FuelingAdmin)
admin.site.register(Maintenance, MaintenanceAdmin)

# Настройки админки
admin.site.site_header = 'АвтоБюджет - Администрирование'
admin.site.site_title = 'АвтоБюджет'
admin.site.index_title = 'Панель управления'