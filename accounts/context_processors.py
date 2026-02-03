# accounts/context_processors.py
def user_profile_context(request):
    """Добавляет профиль пользователя в контекст всех шаблонов"""
    context = {}

    if request.user.is_authenticated:
        try:
            context['user_profile'] = request.user.clientprofile
        except:
            # Не создавать автоматически, просто вернуть None
            context['user_profile'] = None

    return context