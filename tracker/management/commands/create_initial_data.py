from django.core.management.base import BaseCommand
from tracker.models import ExpenseCategory

class Command(BaseCommand):
    help = 'Создает начальные категории расходов'
    
    def handle(self, *args, **kwargs):
        categories = [
            {'name': 'Топливо', 'icon': 'fa-gas-pump', 'description': 'Заправка топливом'},
            {'name': 'Страховка', 'icon': 'fa-shield-alt', 'description': 'Страховые выплаты'},
            {'name': 'Техобслуживание', 'icon': 'fa-tools', 'description': 'Регламентное ТО, замена масла'},
            {'name': 'Ремонт', 'icon': 'fa-wrench', 'description': 'Ремонтные работы'},
            {'name': 'Мойка', 'icon': 'fa-car-wash', 'description': 'Мойка автомобиля'},
            {'name': 'Парковка', 'icon': 'fa-parking', 'description': 'Платные парковки'},
            {'name': 'Штрафы', 'icon': 'fa-exclamation-triangle', 'description': 'Штрафы ГИБДД'},
            {'name': 'Аксессуары', 'icon': 'fa-shopping-cart', 'description': 'Покупка аксессуаров'},
            {'name': 'Прочее', 'icon': 'fa-ellipsis-h', 'description': 'Прочие расходы'},
        ]
        
        created_count = 0
        for cat_data in categories:
            category, created = ExpenseCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon': cat_data['icon'],
                    'description': cat_data['description']
                }
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Создана категория: {category.name}'))
        
        self.stdout.write(self.style.SUCCESS(f'Создано {created_count} категорий'))