from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import ClientProfile


class ClientProfileInline(admin.StackedInline):
    """Инлайн для профиля клиента в админке пользователя"""
    model = ClientProfile
    can_delete = False
    verbose_name_plural = 'Профиль клиента'
    fk_name = 'user'
    extra = 1  # Показываем одну пустую форму для создания

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        # Делаем все поля необязательными в админке
        for form in formset.forms:
            form.fields['company_name'].required = False
            form.fields['phone'].required = False
            form.fields['position'].required = False
            form.fields['avatar'].required = False
        return formset


class CustomUserAdmin(UserAdmin):
    """Кастомная админка пользователя с профилем клиента"""
    inlines = (ClientProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_company_name', 'is_staff', 'date_joined')
    list_select_related = ('clientprofile',)
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'date_joined')

    def get_company_name(self, instance):
        if hasattr(instance, 'clientprofile') and instance.clientprofile.company_name:
            return instance.clientprofile.company_name
        return '-'

    get_company_name.short_description = 'Компания'

    def save_formset(self, request, form, formset, change):
        """Сохраняем связанные объекты"""
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, ClientProfile) and not instance.pk:
                # Если это новый профиль, убедимся что user установлен
                if not instance.user_id:
                    instance.user = form.instance
            instance.save()
        formset.save_m2m()

    def get_inline_instances(self, request, obj=None):
        # Показываем инлайн только если пользователь уже создан
        if not obj:
            return []
        return super().get_inline_instances(request, obj)


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    """Админка для профилей клиентов"""
    list_display = ('user', 'company_name', 'phone', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name',
                     'user__last_name', 'company_name', 'phone')
    list_filter = ('created_at', 'notification_email', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'company_name', 'phone', 'position')
        }),
        ('Медиа', {
            'fields': ('avatar',)
        }),
        ('Настройки', {
            'fields': ('notification_email',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)