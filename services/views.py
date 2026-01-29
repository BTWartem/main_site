from django.shortcuts import render
from .models import ServiceCategory

def services_list(request):
    categories = ServiceCategory.objects.all()
    return render(request, 'services/services.html', {'categories': categories})