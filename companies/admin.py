from django.contrib import admin
from django.utils.html import format_html
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'name', 'position', 'order')
    list_display_links = ('name',)
    list_editable = ('position', 'order')
    search_fields = ('name', 'position')
    list_filter = ()
    ordering = ('order', 'name')

    # Отображение фото в списке
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 50%; object-fit: cover;" />',
                               obj.photo.url)
        return "Нет фото"

    photo_preview.short_description = "Фото"

    # Группировка полей при редактировании
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'position')
        }),
        ('Фотография', {
            'fields': ('photo',),
            'description': 'Рекомендуемый размер: 400x400px'
        }),
        ('Порядок', {
            'fields': ('order',),
            'classes': ('collapse',)
        }),
    )