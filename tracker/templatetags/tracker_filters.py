from django import template
from django.utils.http import urlencode

register = template.Library()

@register.filter
def get_category_name(categories, category_id):
    """Получить имя категории по ID из списка категорий"""
    try:
        category_id = int(category_id)
        for cat in categories:
            if cat.id == category_id:
                return cat.name
    except (ValueError, TypeError):
        pass
    return 'Неизвестная категория'

@register.filter
def get_car_name(cars, car_id):
    """Получить имя автомобиля по ID из списка автомобилей"""
    try:
        car_id = int(car_id)
        for car in cars:
            if car.id == car_id:
                return f"{car.brand} {car.model}"
    except (ValueError, TypeError):
        pass
    return 'Неизвестный автомобиль'

@register.simple_tag
def update_query_params(**kwargs):
    """Обновить параметры GET запроса"""
    from django.http import QueryDict
    import copy
    
    # В реальном коде это должно приходить из request.GET
    # Пока вернем простую строку для демонстрации
    return urlencode(kwargs)