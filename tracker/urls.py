from django.urls import path
from . import views

app_name = 'tracker'

urlpatterns = [
    # Главная панель
    path('', views.dashboard, name='dashboard'),
    
    # Автомобили
    path('cars/', views.car_list, name='car_list'),
    path('cars/create/', views.car_create, name='car_create'),
    path('cars/<int:pk>/', views.car_detail, name='car_detail'),
    path('cars/<int:pk>/update/', views.car_update, name='car_update'),
    path('cars/<int:pk>/delete/', views.car_delete, name='car_delete'),
    
    # Расходы
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:pk>/', views.expense_detail, name='expense_detail'),
    path('expenses/<int:pk>/update/', views.expense_update, name='expense_update'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),
    
    # Аналитика и экспорт
    path('analytics/', views.analytics, name='analytics'),
    path('export/expenses/', views.export_expenses_csv, name='export_expenses'),
]