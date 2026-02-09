from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Min, Max, Sum, Count
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from datetime import datetime, timedelta
from django.db.models import Q
import csv

from .models import Car, Expense, ExpenseCategory, Fueling
from .forms import (
    CarForm, ExpenseForm, ExpenseFilterForm, 
    ExpenseWithFuelingForm, CustomUserCreationForm
)

# ========== АВТОРИЗАЦИЯ И ПРОФИЛЬ ==========

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Регистрация успешна! Теперь вы можете войти.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile(request):
    user = request.user
    
    # Получаем статистику
    cars_count = Car.objects.filter(user=user).count()
    expenses_count = Expense.objects.filter(user=user).count()
    
    # Получаем общую сумму расходов
    total_spent_result = Expense.objects.filter(user=user).aggregate(
        total_sum=Sum('amount')
    )
    total_spent = total_spent_result['total_sum'] or 0
    
    context = {
        'user': user,
        'cars_count': cars_count,
        'expenses_count': expenses_count,
        'total_spent': total_spent,
    }
    return render(request, 'accounts/profile.html', context)

# ========== ГЛАВНАЯ ПАНЕЛЬ ==========

@login_required
def dashboard(request):
    """Панель управления с актуальными данными"""
    user = request.user
    today = datetime.now().date()
    
    # Получаем автомобили
    cars = Car.objects.filter(user=user)
    
    # Получаем последние 5 расходов
    recent_expenses = Expense.objects.filter(user=user).order_by('-date')[:5]
    
    # Рассчитываем общие расходы
    total_expenses = Expense.objects.filter(user=user).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    # Рассчитываем расходы за текущий месяц
    month_start = today.replace(day=1)
    month_expenses = Expense.objects.filter(
        user=user,
        date__gte=month_start,
        date__lte=today
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Рассчитываем среднемесячные расходы
    avg_monthly = calculate_avg_monthly(user)
    
    # Статистика по категориям за месяц
    category_stats = Expense.objects.filter(
        user=user,
        date__gte=month_start,
        date__lte=today
    ).values(
        'category__name'
    ).annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    context = {
        'cars': cars,
        'recent_expenses': recent_expenses,
        'total_expenses': total_expenses,
        'month_expenses': month_expenses,
        'avg_monthly': avg_monthly,
        'category_stats': category_stats,
        'today': today,
    }
    
    return render(request, 'tracker/dashboard.html', context)

# ========== АВТОМОБИЛИ ==========

@login_required
def car_list(request):
    """Список автомобилей пользователя"""
    user = request.user
    cars = Car.objects.filter(user=user)
    
    context = {
        'cars': cars,
    }
    return render(request, 'tracker/car_list.html', context)

@login_required
def car_create(request):
    """Добавление нового автомобиля"""
    if request.method == 'POST':
        try:
            car = Car.objects.create(
                user=request.user,
                brand=request.POST['brand'],
                model=request.POST['model'],
                year=request.POST.get('year'),
                license_plate=request.POST.get('license_plate', ''),
                vin=request.POST.get('vin', ''),
                fuel_type=request.POST['fuel_type'],
                fuel_consumption=request.POST.get('fuel_consumption', 10.0),
                initial_mileage=request.POST.get('initial_mileage', 0),
                purchase_date=request.POST.get('purchase_date'),
                notes=request.POST.get('notes', '')
            )
            
            messages.success(request, f'Автомобиль {car.brand} {car.model} добавлен!')
            return redirect('tracker:car_list')
            
        except Exception as e:
            messages.error(request, f'Ошибка при сохранении: {str(e)}')
    
    context = {
        'title': 'Добавить автомобиль',
    }
    return render(request, 'tracker/car_form.html', context)

@login_required
def car_update(request, pk):
    """Редактирование автомобиля"""
    car = get_object_or_404(Car, pk=pk, user=request.user)
    
    if request.method == 'POST':
        try:
            car.brand = request.POST['brand']
            car.model = request.POST['model']
            car.year = request.POST.get('year')
            car.license_plate = request.POST.get('license_plate', '')
            car.vin = request.POST.get('vin', '')
            car.fuel_type = request.POST['fuel_type']
            car.fuel_consumption = request.POST.get('fuel_consumption', 10.0)
            car.initial_mileage = request.POST.get('initial_mileage', 0)
            car.purchase_date = request.POST.get('purchase_date')
            car.notes = request.POST.get('notes', '')
            car.save()
            
            messages.success(request, 'Автомобиль обновлен!')
            return redirect('tracker:car_detail', pk=car.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении: {str(e)}')
    
    context = {
        'title': 'Редактировать автомобиль',
        'car': car,
    }
    return render(request, 'tracker/car_form.html', context)

@login_required
def car_delete(request, pk):
    """Удаление автомобиля"""
    car = get_object_or_404(Car, pk=pk, user=request.user)
    
    if request.method == 'POST':
        car.delete()
        messages.success(request, f'Автомобиль {car.brand} {car.model} удален!')
        return redirect('tracker:car_list')
    
    context = {
        'car': car,
    }
    return render(request, 'tracker/car_confirm_delete.html', context)

@login_required
def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk, user=request.user)
    expenses = car.expenses.all().order_by('-date')
    
    # Статистика по автомобилю
    stats = {
        'total_expenses': car.total_expenses(),
        'cost_per_km': car.cost_per_km(),
        'current_mileage': car.current_mileage(),
        'distance_traveled': car.current_mileage() - car.initial_mileage,
        'expenses_count': expenses.count(),
    }
    
    # Расходы по категориям для этого автомобиля
    category_stats = expenses.values(
        'category__name', 'category__icon'
    ).annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    # Последние 5 расходов
    recent_expenses = expenses[:5]
    
    context = {
        'car': car,
        'stats': stats,
        'category_stats': category_stats,
        'recent_expenses': recent_expenses,
        'expenses': expenses[:20],  # для таблицы
    }
    return render(request, 'tracker/car_detail.html', context)

# ========== РАСХОДЫ ==========

@login_required
def expense_list(request):
    """Список всех расходов с фильтрацией, сортировкой и поиском"""
    user = request.user
    expenses = Expense.objects.filter(user=user).select_related('car', 'category')
    
    # ========== ПОИСК ==========
    search_query = request.GET.get('search', '')
    if search_query:
        expenses = expenses.filter(
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query) |
            Q(car__brand__icontains=search_query) |
            Q(car__model__icontains=search_query)
        )
    
    # ========== ФИЛЬТРАЦИЯ ПО КАТЕГОРИЯМ ==========
    category_filter = request.GET.get('category', '')
    if category_filter:
        expenses = expenses.filter(category_id=category_filter)
    
    # ========== ФИЛЬТРАЦИЯ ПО АВТОМОБИЛЮ ==========
    car_filter = request.GET.get('car', '')
    if car_filter:
        expenses = expenses.filter(car_id=car_filter)
    
    # ========== ФИЛЬТРАЦИЯ ПО ДАТЕ ==========
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        expenses = expenses.filter(date__gte=date_from)
    if date_to:
        expenses = expenses.filter(date__lte=date_to)
    
    # ========== ФИЛЬТРАЦИЯ ПО СУММЕ ==========
    amount_min = request.GET.get('amount_min', '')
    amount_max = request.GET.get('amount_max', '')
    
    if amount_min:
        expenses = expenses.filter(amount__gte=amount_min)
    if amount_max:
        expenses = expenses.filter(amount__lte=amount_max)
    
    # ========== СОРТИРОВКА ==========
    sort_by = request.GET.get('sort', '-date')
    valid_sorts = ['date', '-date', 'amount', '-amount', 'category__name', '-category__name', 
                   'car__brand', '-car__brand', 'mileage', '-mileage']
    
    if sort_by in valid_sorts:
        expenses = expenses.order_by(sort_by)
    else:
        expenses = expenses.order_by('-date')
    
    # ========== ПАГИНАЦИЯ ==========
    paginator = Paginator(expenses, 15)  # 15 записей на страницу
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # ========== СТАТИСТИКА ==========
    stats = {
        'total': expenses.aggregate(total=Sum('amount'))['total'] or 0,
        'count': expenses.count(),
        'average': expenses.aggregate(avg=Avg('amount'))['avg'] or 0,
        'min_amount': expenses.aggregate(min_amount=Min('amount'))['min_amount'] or 0,
        'max_amount': expenses.aggregate(max_amount=Max('amount'))['max_amount'] or 0,
    }
    
    # Получаем данные для фильтров
    categories = ExpenseCategory.objects.all()
    user_cars = Car.objects.filter(user=user)
    
    # Формируем контекст
    context = {
        'expenses': page_obj,
        'page_obj': page_obj,
        'stats': stats,
        'categories': categories,
        'user_cars': user_cars,
        'search_query': search_query,
        'category_filter': category_filter,
        'car_filter': car_filter,
        'date_from': date_from,
        'date_to': date_to,
        'amount_min': amount_min,
        'amount_max': amount_max,
        'sort_by': sort_by,
        'filter_params': request.GET.copy(),
    }
    
    # Убираем параметры пагинации из фильтров
    if 'page' in context['filter_params']:
        del context['filter_params']['page']
    
    return render(request, 'tracker/expense_list.html', context)

@login_required
def expense_create(request):
    from .models import ExpenseCategory
    
    if request.method == 'POST':
        try:
            car = Car.objects.get(pk=request.POST['car'], user=request.user)
            category = ExpenseCategory.objects.get(pk=request.POST['category'])
            
            expense = Expense.objects.create(
                user=request.user,
                car=car,
                category=category,
                date=request.POST['date'],
                amount=request.POST['amount'],
                description=request.POST.get('description', '')
            )
            
            messages.success(request, f'Расход на {expense.amount} руб. добавлен!')
            return redirect('tracker:expense_list')
            
        except (Car.DoesNotExist, ExpenseCategory.DoesNotExist, ValueError) as e:
            messages.error(request, 'Ошибка при сохранении расхода. Проверьте данные.')
    
    # Получаем автомобили пользователя для выбора в форме
    user_cars = Car.objects.filter(user=request.user)
    
    context = {
        'title': 'Добавить расход',
        'categories': ExpenseCategory.objects.all(),
        'user_cars': user_cars,  # Добавляем автомобили в контекст
        'today': datetime.now().date()
    }
    return render(request, 'tracker/expense_form.html', context)

@login_required
def expense_create_with_fueling(request):
    user = request.user
    
    if request.method == 'POST':
        form = ExpenseWithFuelingForm(request.POST, request.FILES, user=user)
        
        if form.is_valid():
            # Создаем основной расход
            expense = form.save(commit=False)
            expense.user = user
            
            # Если выбрана категория "Топливо" и указаны данные заправки
            if form.cleaned_data.get('volume') and form.cleaned_data.get('price_per_liter'):
                expense.category = ExpenseCategory.objects.get(name='Топливо')
                expense.amount = form.cleaned_data['volume'] * form.cleaned_data['price_per_liter']
            
            expense.save()
            
            # Создаем запись о заправке
            if form.cleaned_data.get('volume'):
                Fueling.objects.create(
                    expense=expense,
                    volume=form.cleaned_data['volume'],
                    price_per_liter=form.cleaned_data['price_per_liter'],
                    is_full_tank=form.cleaned_data['is_full_tank'],
                    station_name=form.cleaned_data['station_name']
                )
            
            messages.success(request, f'Заправка на {expense.amount} руб. добавлена!')
            return redirect('tracker:expense_list')
    else:
        form = ExpenseWithFuelingForm(user=user)
    
    context = {
        'form': form,
        'title': 'Добавить заправку',
    }
    return render(request, 'tracker/expense_with_fueling.html', context)

@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, instance=expense, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Расход обновлен!')
            return redirect('tracker:expense_list')
    else:
        form = ExpenseForm(instance=expense, user=request.user)
    
    context = {
        'form': form,
        'title': 'Редактировать расход',
        'expense': expense,
    }
    return render(request, 'tracker/expense_form.html', context)

@login_required
def expense_delete(request, pk):
    """Удаление расхода"""
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        expense.delete()
        messages.success(request, f'Расход на {expense.amount} руб. удален!')
        return redirect('tracker:expense_list')
    
    context = {
        'expense': expense,
    }
    return render(request, 'tracker/expense_confirm_delete.html', context)

@login_required
def expense_detail(request, pk):
    """Просмотр деталей расхода"""
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    context = {
        'expense': expense,
    }
    return render(request, 'tracker/expense_detail.html', context)

# ========== АНАЛИТИКА ==========

@login_required
def analytics(request):
    """Аналитика расходов"""
    user = request.user
    
    # Основная статистика
    total_stats = {
        'total_spent': Expense.objects.filter(user=user).aggregate(total=Sum('amount'))['total'] or 0,
        'total_count': Expense.objects.filter(user=user).count(),
        'cars_count': Car.objects.filter(user=user).count(),
    }
    
    # Статистика по категориям
    category_stats = Expense.objects.filter(user=user).values(
        'category__name'
    ).annotate(
        total=Sum('amount'),
        count=Count('id'),
        avg=Avg('amount')
    ).order_by('-total')
    
    # Расчет процентов для категорий
    for stat in category_stats:
        if total_stats['total_spent'] > 0:
            stat['percentage'] = (stat['total'] / total_stats['total_spent']) * 100
        else:
            stat['percentage'] = 0
    
    # Статистика по автомобилям
    car_stats = []
    for car in Car.objects.filter(user=user):
        car_expenses = car.expenses.all()
        if car_expenses.exists():
            total = car_expenses.aggregate(total=Sum('amount'))['total'] or 0
            count = car_expenses.count()
            
            car_stats.append({
                'car': car,
                'total': total,
                'count': count,
                'percentage': (total / total_stats['total_spent']) * 100 if total_stats['total_spent'] > 0 else 0
            })
    
    # Самые крупные расходы (топ-3)
    top_expenses = Expense.objects.filter(user=user).order_by('-amount')[:3]
    
    # Средний чек
    avg_expense = Expense.objects.filter(user=user).aggregate(avg=Avg('amount'))['avg'] or 0
    
    context = {
        'total_stats': total_stats,
        'category_stats': category_stats,
        'car_stats': car_stats,
        'top_expenses': top_expenses,
        'avg_expense': avg_expense,
    }
    
    return render(request, 'tracker/analytics.html', context)

# ========== АПИ И ДОПОЛНИТЕЛЬНЫЕ ВОЗМОЖНОСТИ ==========

@login_required
def api_monthly_stats(request):
    """API для получения статистики по месяцам (для графиков)"""
    user = request.user
    months = int(request.GET.get('months', 6))
    
    monthly_data = get_monthly_expenses(user, months)
    
    data = {
        'labels': [item['month'] for item in monthly_data],
        'datasets': [{
            'label': 'Расходы (руб)',
            'data': [float(item['total']) for item in monthly_data],
            'backgroundColor': 'rgba(54, 162, 235, 0.2)',
            'borderColor': 'rgba(54, 162, 235, 1)',
            'borderWidth': 1
        }]
    }
    
    return JsonResponse(data)

@login_required
def export_expenses_csv(request):
    """Экспорт расходов в CSV с учетом фильтров"""
    user = request.user
    expenses = Expense.objects.filter(user=user)
    
    # Применяем те же фильтры, что и в списке
    search_query = request.GET.get('search', '')
    if search_query:
        expenses = expenses.filter(
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query) |
            Q(car__brand__icontains=search_query) |
            Q(car__model__icontains=search_query)
        )
    
    category_filter = request.GET.get('category', '')
    if category_filter:
        expenses = expenses.filter(category_id=category_filter)
    
    car_filter = request.GET.get('car', '')
    if car_filter:
        expenses = expenses.filter(car_id=car_filter)
    
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        expenses = expenses.filter(date__gte=date_from)
    if date_to:
        expenses = expenses.filter(date__lte=date_to)
    
    amount_min = request.GET.get('amount_min', '')
    amount_max = request.GET.get('amount_max', '')
    
    if amount_min:
        expenses = expenses.filter(amount__gte=amount_min)
    if amount_max:
        expenses = expenses.filter(amount__lte=amount_max)
    
    # Сортируем
    expenses = expenses.order_by('-date')
    
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'
    
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Дата', 'Автомобиль', 'Категория', 'Сумма (руб)', 'Пробег (км)', 
                     'Способ оплаты', 'Описание', 'Регулярный', 'Период'])
    
    for expense in expenses:
        writer.writerow([
            expense.date.strftime('%d.%m.%Y'),
            f"{expense.car.brand} {expense.car.model}",
            expense.category.name,
            str(expense.amount).replace('.', ','),
            expense.mileage or '',
            expense.get_payment_method_display(),
            expense.description or '',
            'Да' if expense.is_recurring else 'Нет',
            expense.get_recurrence_period_display() if expense.is_recurring else ''
        ])
    
    return response

@login_required
def upcoming_maintenance(request):
    """Предстоящее ТО"""
    user = request.user
    cars = Car.objects.filter(user=user)
    
    upcoming = []
    for car in cars:
        # Здесь можно добавить логику расчета следующего ТО
        # Например, на основе пробега или даты последнего ТО
        last_maintenance = car.expenses.filter(
            category__name__icontains='обслуживание'
        ).order_by('-date').first()
        
        if last_maintenance:
            upcoming.append({
                'car': car,
                'last_date': last_maintenance.date,
                'last_mileage': last_maintenance.mileage,
                'next_estimated': 'Скоро'  # Заглушка
            })
    
    context = {
        'upcoming': upcoming,
    }
    return render(request, 'tracker/upcoming_maintenance.html', context)

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def calculate_avg_monthly(user):
    """Расчет среднемесячных расходов"""
    expenses = Expense.objects.filter(user=user)
    
    if not expenses.exists():
        return 0
    
    # Находим первый и последний расход
    first_expense = expenses.order_by('date').first()
    last_expense = expenses.order_by('-date').first()
    
    if not first_expense or not last_expense:
        return 0
    
    # Вычисляем количество месяцев
    delta_months = (last_expense.date.year - first_expense.date.year) * 12 + \
                   (last_expense.date.month - first_expense.date.month) + 1
    
    total_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0
    
    if delta_months > 0:
        return total_amount / delta_months
    return total_amount

def get_monthly_expenses(user, months=6):
    """Получение расходов по месяцам"""
    from django.db.models.functions import TruncMonth
    
    today = datetime.now()
    start_date = today - timedelta(days=30*months)
    
    monthly_expenses = Expense.objects.filter(
        user=user,
        date__gte=start_date,
        date__lte=today
    ).annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('month')
    
    # Форматируем данные для графика
    result = []
    for i in range(months):
        month_date = today - timedelta(days=30*i)
        month_str = month_date.strftime('%b %Y')
        
        # Находим расходы за этот месяц
        month_expense = next(
            (item for item in monthly_expenses if 
             item['month'].month == month_date.month and 
             item['month'].year == month_date.year),
            None
        )
        
        result.append({
            'month': month_str,
            'total': month_expense['total'] if month_expense else 0,
            'count': month_expense['count'] if month_expense else 0,
        })
    
    return list(reversed(result))

# ========== НАСТРОЙКИ И КАТЕГОРИИ ==========

@login_required
def category_list(request):
    """Список категорий"""
    categories = ExpenseCategory.objects.all()
    
    context = {
        'categories': categories,
    }
    return render(request, 'tracker/category_list.html', context)