from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import ClientProfile


class ClientProfileInline(admin.StackedInline):
    """Инлайн для профиля клиента в админке пользователя"""
    model = ClientProfile
    can_delete = True  # Разрешаем удаление
    verbose_name_plural = 'Профиль клиента'
    fk_name = 'user'
    extra = 0  # Не показывать пустые формы

    # Поля только для чтения при редактировании
    readonly_fields = ('created_at', 'updated_at', 'view_user_link')

    fieldsets = (
        (None, {
            'fields': ('user', 'view_user_link', 'company_name', 'phone', 'position')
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

    def view_user_link(self, obj):
        """Ссылка на пользователя"""
        if obj.user_id:
            url = reverse('admin:auth_user_change', args=[obj.user_id])
            return format_html('<a href="{}">👤 {} ({})</a>', url, obj.user.username, obj.user.email)
        return "-"

    view_user_link.short_description = "Пользователь (ссылка)"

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
    actions = ['delete_selected_with_profiles']

    # Добавляем поиск по полям профиля
    search_fields = ('username', 'email', 'first_name', 'last_name',
                     'clientprofile__company_name', 'clientprofile__phone')

    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        ('Персональная информация', {
            'fields': ('first_name', 'last_name', 'email')
        }),
        ('Права доступа', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Важные даты', {
            'fields': ('last_login', 'date_joined')
        }),
    )

    def get_company_name(self, instance):
        if hasattr(instance, 'clientprofile') and instance.clientprofile.company_name:
            return instance.clientprofile.company_name
        return '-'

    get_company_name.short_description = 'Компания'

    def get_inline_instances(self, request, obj=None):
        # Показываем инлайн только если пользователь уже создан
        if not obj:
            return []
        return super().get_inline_instances(request, obj)

    def delete_queryset(self, request, queryset):
        """Кастомное удаление queryset с профилями"""
        for user in queryset:
            # Django автоматически удалит связанный профиль из-за on_delete=models.CASCADE
            user.delete()

    def delete_model(self, request, obj):
        """Кастомное удаление модели"""
        # Django автоматически удалит связанный профиль
        obj.delete()

    def delete_selected_with_profiles(self, request, queryset):
        """Кастомное действие для удаления пользователей с профилями"""
        count = queryset.count()
        for user in queryset:
            user.delete()
        self.message_user(request, f'Удалено {count} пользователей и их профилей.')

    delete_selected_with_profiles.short_description = "Удалить выбранных пользователей с профилями"


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    """Админка для профилей клиентов"""
    list_display = ('user_link', 'company_name', 'phone', 'created_at', 'user_active')
    search_fields = ('user__username', 'user__email', 'user__first_name',
                     'user__last_name', 'company_name', 'phone')
    list_filter = ('created_at', 'notification_email', 'updated_at', 'user__is_active')
    readonly_fields = ('created_at', 'updated_at', 'user_link', 'user_active')
    raw_id_fields = ('user',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'user_link', 'company_name', 'phone', 'position')
        }),
        ('Медиа', {
            'fields': ('avatar',)
        }),
        ('Настройки', {
            'fields': ('notification_email', 'user_active')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ['delete_selected_profiles', 'deactivate_users']

    def user_link(self, obj):
        """Ссылка на пользователя"""
        if obj.user_id:
            url = reverse('admin:auth_user_change', args=[obj.user_id])
            return format_html('<a href="{}">👤 {} ({})</a>', url, obj.user.username, obj.user.email)
        return "-"

    user_link.short_description = "Пользователь"

    def user_active(self, obj):
        """Статус активности пользователя"""
        if obj.user_id:
            if obj.user.is_active:
                return format_html('<span style="color: green;">✓ Активен</span>')
            else:
                return format_html('<span style="color: red;">✗ Неактивен</span>')
        return "-"

    user_active.short_description = "Статус пользователя"

    def delete_selected_profiles(self, request, queryset):
        """Удалить выбранные профили (без удаления пользователей)"""
        count = queryset.count()
        for profile in queryset:
            # Сохраняем ссылку на пользователя
            user = profile.user
            profile.delete()
            # Не удаляем пользователя, только профиль
        self.message_user(request, f'Удалено {count} профилей (пользователи сохранены).')

    delete_selected_profiles.short_description = "Удалить выбранные профили (сохранить пользователей)"

    def deactivate_users(self, request, queryset):
        """Деактивировать пользователей выбранных профилей"""
        count = 0
        for profile in queryset:
            if profile.user_id:
                profile.user.is_active = False
                profile.user.save()
                count += 1
        self.message_user(request, f'Деактивировано {count} пользователей.')

    deactivate_users.short_description = "Деактивировать пользователей"

    def delete_model(self, request, obj):
        """Кастомное удаление модели профиля"""
        # Удаляем только профиль, не пользователя
        user_id = obj.user_id
        obj.delete()
        self.message_user(request, f'Профиль удален. Пользователь #{user_id} сохранен.')


# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)