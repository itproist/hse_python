import django_tables2 as tables
from .models import Expense, Car
from django.utils.html import format_html
from django.contrib.humanize.templatetags.humanize import intcomma

# Таблица расходов
class ExpenseTable(tables.Table):
    actions = tables.Column(empty_values=(), orderable=False, verbose_name="Действия")
    
    class Meta:
        model = Expense
        template_name = "django_tables2/bootstrap5.html"
        fields = ('date', 'category', 'car', 'amount', 'mileage', 'description', 'payment_method')
        attrs = {
            'class': 'table table-striped table-hover',
            'thead': {
                'class': 'table-dark'
            }
        }
    
    def render_amount(self, value):
        return format_html('<span class="badge bg-primary">{:,} руб.</span>', value)
    
    def render_actions(self, record):
        return format_html(
            '''
            <div class="btn-group btn-group-sm">
                <a href="{}" class="btn btn-outline-info btn-sm">
                    <i class="fas fa-eye"></i>
                </a>
                <a href="{}" class="btn btn-outline-warning btn-sm">
                    <i class="fas fa-edit"></i>
                </a>
                <a href="{}" class="btn btn-outline-danger btn-sm"
                   onclick="return confirm('Удалить расход?');">
                    <i class="fas fa-trash"></i>
                </a>
            </div>
            ''',
            record.get_absolute_url(),
            f'/tracker/expenses/{record.pk}/update/',
            f'/tracker/expenses/{record.pk}/delete/'
        )

# Таблица автомобилей
class CarTable(tables.Table):
    total_expenses = tables.Column(verbose_name="Общие расходы")
    cost_per_km = tables.Column(verbose_name="₽/км")
    actions = tables.Column(empty_values=(), orderable=False, verbose_name="Действия")
    
    class Meta:
        model = Car
        template_name = "django_tables2/bootstrap5.html"
        fields = ('brand', 'model', 'year', 'license_plate', 'fuel_type', 'current_mileage')
        attrs = {
            'class': 'table table-striped table-hover',
            'thead': {
                'class': 'table-dark'
            }
        }
    
    def render_total_expenses(self, value, record):
        total = record.total_expenses()
        return format_html('<span class="badge bg-danger">{:,} руб.</span>', total)
    
    def render_cost_per_km(self, value, record):
        cost = record.cost_per_km()
        if cost:
            return format_html('<span class="badge bg-warning text-dark">{:.2f} руб.</span>', cost)
        return format_html('<span class="badge bg-secondary">-</span>')
    
    def render_actions(self, record):
        return format_html(
            '''
            <div class="btn-group btn-group-sm">
                <a href="{}" class="btn btn-outline-info btn-sm">
                    <i class="fas fa-eye"></i>
                </a>
                <a href="{}" class="btn btn-outline-warning btn-sm">
                    <i class="fas fa-edit"></i>
                </a>
                <a href="{}" class="btn btn-outline-danger btn-sm"
                   onclick="return confirm('Удалить автомобиль?');">
                    <i class="fas fa-trash"></i>
                </a>
            </div>
            ''',
            record.get_absolute_url(),
            f'/tracker/cars/{record.pk}/update/',
            f'/tracker/cars/{record.pk}/delete/'
        )

# Таблица для статистики по категориям
class CategoryStatsTable(tables.Table):
    category = tables.Column(verbose_name="Категория")
    total_amount = tables.Column(verbose_name="Общая сумма")
    count = tables.Column(verbose_name="Кол-во")
    percentage = tables.Column(verbose_name="Доля")
    
    class Meta:
        template_name = "django_tables2/bootstrap5.html"
        attrs = {
            'class': 'table table-striped',
            'thead': {
                'class': 'table-info'
            }
        }
    
    def render_total_amount(self, value):
        return format_html('<span class="badge bg-success">{:,} руб.</span>', value)
    
    def render_percentage(self, value):
        return format_html(
            '''<div class="progress" style="height: 20px;">
                <div class="progress-bar bg-info" role="progressbar" 
                     style="width: {}%" aria-valuenow="{}" aria-valuemin="0" aria-valuemax="100">
                    {}%
                </div>
            </div>''',
            value, value, value
        )