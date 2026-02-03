from django.db import models
from django.contrib.auth.models import User


class ClientProfile(models.Model):
    """Расширенный профиль клиента"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,  # Удалит профиль при удалении пользователя
        related_name='clientprofile',
        verbose_name='Пользователь'
    )
    company_name = models.CharField(
        'Название компании',
        max_length=200,
        blank=True,
        null=True,
        default=''
    )
    phone = models.CharField(
        'Телефон',
        max_length=20,
        blank=True,
        null=True,
        default=''
    )
    position = models.CharField(
        'Должность',
        max_length=100,
        blank=True,
        null=True,
        default=''
    )
    avatar = models.ImageField(
        'Аватар',
        upload_to='accounts/avatars/',
        blank=True,
        null=True
    )

    # Дополнительные поля
    notification_email = models.BooleanField(
        'Уведомления по email',
        default=True
    )

    created_at = models.DateTimeField(
        'Дата создания',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        'Дата обновления',
        auto_now=True
    )

    class Meta:
        verbose_name = 'Профиль клиента'
        verbose_name_plural = 'Профили клиентов'
        db_table = 'accounts_clientprofile'

    def __str__(self):
        if self.company_name:
            return f"{self.user.get_full_name() or self.user.username} ({self.company_name})"
        return f"{self.user.get_full_name() or self.user.username}"

    def get_initials(self):
        """Получить инициалы для аватара"""
        full_name = self.user.get_full_name()
        if full_name:
            parts = full_name.split()
            if len(parts) >= 2:
                return f"{parts[0][0]}{parts[1][0]}".upper()
            elif len(parts) == 1:
                return parts[0][0].upper()
        return self.user.username[0].upper() if self.user.username else '?'

    def save(self, *args, **kwargs):
        """Переопределяем save для синхронизации данных"""
        # Убедимся, что user существует
        if self.user_id:
            # Можно добавить логику синхронизации при необходимости
            pass
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """Переопределяем delete - удаляем только профиль, не пользователя"""
        # Сохраняем ID пользователя перед удалением
        user_id = self.user_id
        super().delete(*args, **kwargs)

        # После удаления профиля можно выполнить дополнительные действия
        # Например, создать лог или отправить уведомление

        return user_id