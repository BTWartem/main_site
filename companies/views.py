from django.shortcuts import render
from .models import Employee

def employees_list(request):
    employees = Employee.objects.all()
    return render(request, 'companies/employees.html', {'employees': employees})