from django.shortcuts import render
from services.models import ServiceCategory


def home(request):
    """Главная страница"""
    categories = ServiceCategory.objects.all().order_by('order')

    return render(request, 'home.html', {
        'categories': categories
    })