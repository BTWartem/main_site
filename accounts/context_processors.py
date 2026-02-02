# accounts/context_processors.py
from .models import ClientProfile


def user_profile_context(request):
    """Добавляет профиль пользователя в контекст всех шаблонов"""
    context = {}

    if request.user.is_authenticated:
        try:
            context['user_profile'] = request.user.clientprofile
        except ClientProfile.DoesNotExist:
            # Создаем профиль, если его нет (для старых пользователей)
            ClientProfile.objects.create(user=request.user)
            context['user_profile'] = request.user.clientprofile

    return context