# accounts/backends.py
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Q


class EmailOrUsernameModelBackend(ModelBackend):
    """Аутентификация по email или username"""

    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # Ищем пользователя по email или username (без учета регистра)
            user = User.objects.get(
                Q(username__iexact=username) | Q(email__iexact=username)
            )

            # Проверяем пароль
            if user.check_password(password):
                return user
            return None
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            # Если есть несколько пользователей с одинаковым email
            # Возвращаем первого активного пользователя
            users = User.objects.filter(
                Q(username__iexact=username) | Q(email__iexact=username),
                is_active=True
            ).order_by('id')
            if users.exists():
                user = users.first()
                if user.check_password(password):
                    return user
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None