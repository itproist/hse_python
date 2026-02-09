// Основные скрипты для проекта

document.addEventListener('DOMContentLoaded', function() {
    console.log('АвтоБюджет загружен');
    
    // Автоматическое скрытие алертов через 5 секунд
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
    
    // Подтверждение удаления
    var deleteButtons = document.querySelectorAll('[data-confirm-delete]');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirmDelete || 'Вы уверены, что хотите удалить?')) {
                e.preventDefault();
            }
        });
    });
    
    // Форматирование чисел при вводе
    var amountInputs = document.querySelectorAll('input[name="amount"]');
    amountInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            var value = parseFloat(this.value);
            if (!isNaN(value)) {
                this.value = value.toFixed(2);
            }
        });
    });
    
    // Расчет суммы для заправки
    var volumeInput = document.querySelector('input[name="volume"]');
    var priceInput = document.querySelector('input[name="price_per_liter"]');
    var amountInput = document.querySelector('input[name="amount"]');
    
    if (volumeInput && priceInput && amountInput) {
        function calculateAmount() {
            var volume = parseFloat(volumeInput.value) || 0;
            var price = parseFloat(priceInput.value) || 0;
            var amount = volume * price;
            
            if (!isNaN(amount) && amount > 0) {
                amountInput.value = amount.toFixed(2);
            }
        }
        
        volumeInput.addEventListener('input', calculateAmount);
        priceInput.addEventListener('input', calculateAmount);
    }
    
    // Переключение между типами расходов
    var categorySelect = document.querySelector('select[name="category"]');
    var fuelingFields = document.getElementById('fueling-fields');
    
    if (categorySelect && fuelingFields) {
        function toggleFuelingFields() {
            var selectedText = categorySelect.options[categorySelect.selectedIndex].text.toLowerCase();
            if (selectedText.includes('топливо') || selectedText.includes('заправка')) {
                fuelingFields.style.display = 'block';
            } else {
                fuelingFields.style.display = 'none';
            }
        }
        
        categorySelect.addEventListener('change', toggleFuelingFields);
        toggleFuelingFields(); // Initial check
    }
    
    // Копирование в буфер обмена
    var copyButtons = document.querySelectorAll('[data-copy]');
    copyButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            var text = this.dataset.copy;
            navigator.clipboard.writeText(text).then(function() {
                var originalText = button.innerHTML;
                button.innerHTML = '<i class="fas fa-check"></i> Скопировано';
                button.classList.add('btn-success');
                setTimeout(function() {
                    button.innerHTML = originalText;
                    button.classList.remove('btn-success');
                }, 2000);
            });
        });
    });
    
    // Подсветка строк таблицы при наведении
    var tableRows = document.querySelectorAll('.table tbody tr');
    tableRows.forEach(function(row) {
        row.addEventListener('mouseenter', function() {
            this.style.backgroundColor = 'rgba(13, 110, 253, 0.05)';
        });
        row.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
    });
});

// Вспомогательные функции
function formatCurrency(amount) {
    return new Intl.NumberFormat('ru-RU', {
        style: 'currency',
        currency: 'RUB',
        minimumFractionDigits: 2
    }).format(amount);
}

function formatNumber(num) {
    return new Intl.NumberFormat('ru-RU').format(num);
}

function calculateCostPerKm(total, distance) {
    if (distance > 0) {
        return (total / distance).toFixed(2);
    }
    return '0.00';
}