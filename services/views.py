from django.shortcuts import render
from .models import ServiceCategory, Service


def services_home(request):
    """Главная страница услуг"""
    categories = ServiceCategory.objects.all()
    return render(request, 'services/home.html', {
        'categories': categories,
        'active_category': 'all'
    })


def get_category_by_keyword(keyword):
    """Гибкий поиск категории по ключевым словам"""
    categories = ServiceCategory.objects.all()

    keywords = {
        'transport': ['перевозки', 'транспорт'],
        'consulting': ['консалтинг', 'консультация'],
        'customs': ['таможен', 'таможня']
    }

    if keyword in keywords:
        for cat in categories:
            for kw in keywords[keyword]:
                if kw in cat.name.lower():
                    return cat

    return categories.first() if categories else None


def transport_services(request):
    """Страница Перевозок"""
    category = get_category_by_keyword('transport')
    return category_services(request, category.id) if category else services_home(request)


def consulting_services(request):
    """Страница Консалтинга"""
    category = get_category_by_keyword('consulting')
    return category_services(request, category.id) if category else services_home(request)


def customs_services(request):
    """Страница Таможенного оформления"""
    category = get_category_by_keyword('customs')
    return category_services(request, category.id) if category else services_home(request)


def category_services(request, category_id):
    """Страница категории с развёрнутыми услугами"""
    category = ServiceCategory.objects.get(id=category_id)
    services = category.services.all()

    return render(request, 'services/category_detail.html', {
        'category': category,
        'services': services
    })


def service_detail(request, service_id):
    """Страница отдельной услуги"""
    service = Service.objects.get(id=service_id)
    child_services = service.get_all_children() if service.is_main_service else []

    # Если это подуслуга, покажем её родителя
    parent_service = service.parent_service if service.is_subservice else None

    return render(request, 'services/service_detail.html', {
        'service': service,
        'child_services': child_services,
        'parent_service': parent_service,
        'category': service.category
    })


def category_services(request, category_id):
    """Страница категории с основными услугами"""
    category = ServiceCategory.objects.get(id=category_id)
    # Берем только основные услуги (без родителей)
    main_services = category.services.filter(parent_service__isnull=True).order_by('order')

    return render(request, 'services/category_detail.html', {
        'category': category,
        'main_services': main_services
    })