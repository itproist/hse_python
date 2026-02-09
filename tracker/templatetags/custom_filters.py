from django import template
from django.utils.http import urlencode

register = template.Library()

@register.simple_tag
def update_query_params(**kwargs):
    """Обновление параметров запроса"""
    query_dict = {}
    
    # Копируем текущие GET параметры
    from django.http import QueryDict
    import copy
    
    request = template.resolve_request()
    if request:
        query_dict = copy.deepcopy(request.GET)
    
    # Обновляем указанные параметры
    for key, value in kwargs.items():
        if value is None:
            if key in query_dict:
                del query_dict[key]
        else:
            query_dict[key] = str(value)
    
    return query_dict.urlencode()

@register.filter
def get_category_name(categories, category_id):
    """Получение названия категории по ID"""
    try:
        category_id = int(category_id)
        for category in categories:
            if category.id == category_id:
                return category.name
    except:
        pass
    return ""

@register.filter
def get_car_name(cars, car_id):
    """Получение названия автомобиля по ID"""
    try:
        car_id = int(car_id)
        for car in cars:
            if car.id == car_id:
                return f"{car.brand} {car.model}"
    except:
        pass
    return ""

@register.simple_tag(takes_context=True)
def param_replace(context, **kwargs):
    """
    Возвращает закодированные параметры URL, которые совпадают с текущим запросом,
    только с указанными параметрами, добавленными или измененными.
    """
    request = context['request']
    d = request.GET.copy()
    for k, v in kwargs.items():
        d[k] = v
    for k in [k for k, v in d.items() if not v]:
        del d[k]
    return d.urlencode()