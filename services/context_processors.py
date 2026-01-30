from .models import ServiceCategory

def categories_context(request):
    """Добавляет категории услуг в контекст всех страниц"""
    return {
        'categories': ServiceCategory.objects.all().order_by('order')
    }