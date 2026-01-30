# services/admin.py - базовая версия
from django.contrib import admin
from .models import ServiceCategory, Service


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order')
    list_editable = ('order',)
    search_fields = ('name', 'description')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'parent_service', 'order')
    list_editable = ('order',)
    list_filter = ('category', 'parent_service')
    search_fields = ('name', 'description')

    fieldsets = (
        ('Основная информация', {
            'fields': ('category', 'name', 'description')
        }),
        ('Родительская услуга', {
            'fields': ('parent_service',),
            'description': 'Оставьте пустым, если это основная услуга',
            'classes': ('collapse',)
        }),
        ('Настройки', {
            'fields': ('order',),
            'classes': ('collapse',)
        }),
    )