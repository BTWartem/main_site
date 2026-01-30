from django.shortcuts import render, get_object_or_404, redirect
from .models import ServiceCategory, Service  # ← ДОБАВЬ ЭТУ СТРОКУ!


def services_redirect(request):
    """Перенаправление со старого URL /services/ на главную"""
    return redirect('/')


def category_services(request, category_id):
    """Страница категории с основными услугами"""
    category = get_object_or_404(ServiceCategory, id=category_id)
    main_services = category.services.filter(parent_service__isnull=True).order_by('order')

    # Все категории для бокового меню
    categories = ServiceCategory.objects.all().order_by('order')

    return render(request, 'services/category_detail.html', {
        'category': category,
        'main_services': main_services,
        'categories': categories
    })


def service_detail(request, service_id):
    """Страница отдельной услуги"""
    service = get_object_or_404(Service, id=service_id)
    child_services = service.child_services.all().order_by('order') if service.is_main_service else []
    parent_service = service.parent_service if service.is_subservice else None

    # Все категории для бокового меню
    categories = ServiceCategory.objects.all().order_by('order')

    return render(request, 'services/service_detail.html', {
        'service': service,
        'child_services': child_services,
        'parent_service': parent_service,
        'category': service.category,
        'categories': categories
    })