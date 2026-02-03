# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, \
    PasswordResetCompleteView

from .forms import (
    UserRegisterForm,
    ClientProfileForm,
    UserUpdateForm,
    CustomAuthenticationForm,
    CustomPasswordChangeForm,
    CustomPasswordResetForm
)
from .models import ClientProfile


# Custom views for password reset
class CustomPasswordResetView(PasswordResetView):
    form_class = CustomPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'


def register_view(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        user_form = UserRegisterForm(request.POST)
        profile_form = ClientProfileForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            try:
                with transaction.atomic():
                    # Сохраняем пользователя
                    user = user_form.save()

                    # Создаем профиль клиента
                    profile = profile_form.save(commit=False)
                    profile.user = user
                    profile.save()

                    # Автоматический логин после регистрации
                    login(request, user)
                    messages.success(request, 'Регистрация прошла успешно! Добро пожаловать в личный кабинет.')
                    return redirect('dashboard')

            except IntegrityError as e:
                messages.error(request, 'Пользователь с таким email или логином уже существует.')
                return redirect('register')

            except Exception as e:
                messages.error(request, f'Произошла ошибка: {str(e)}')
                return redirect('register')

    else:
        user_form = UserRegisterForm()
        profile_form = ClientProfileForm()

    return render(request, 'accounts/register.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


def login_view(request):
    """Авторизация пользователя"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Используем кастомный бэкенд для аутентификации
        from .backends import EmailOrUsernameModelBackend
        backend = EmailOrUsernameModelBackend()
        user = backend.authenticate(request, username=username, password=password)

        if user is not None:
            # Устанавливаем бэкенд и логиним
            user.backend = 'accounts.backends.EmailOrUsernameModelBackend'
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name or user.username}!')

            # Редирект на следующую страницу или дашборд
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Неверный логин/email или пароль.')
            form = CustomAuthenticationForm(request)
    else:
        form = CustomAuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('home')


@login_required
def dashboard(request):
    """Главная страница личного кабинета"""
    # Проверяем существование профиля безопасно
    try:
        profile = request.user.clientprofile
        has_profile = True
    except:
        profile = None
        has_profile = False

    context = {
        'profile': profile,
        'has_profile': has_profile,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """Просмотр профиля"""
    try:
        profile = request.user.clientprofile
    except:
        messages.warning(request, 'Пожалуйста, заполните ваш профиль.')
        return redirect('profile_edit')

    return render(request, 'accounts/profile_view.html', {'profile': profile})


@login_required
def profile_edit(request):
    """Редактирование профиля"""
    # Получаем или создаем профиль
    profile, created = ClientProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'company_name': '',
            'phone': '',
            'position': ''
        }
    )

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user, user=request.user)
        profile_form = ClientProfileForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            # Сохраняем профиль всегда
            profile_form.save()

            # Сохраняем пользователя только если введен правильный пароль
            if user_form.cleaned_data.get('current_password'):
                user = user_form.save()
                messages.success(request, 'Профиль успешно обновлен!')
                return redirect('profile_view')
            else:
                # Если пароль не введен, сохраняем только профиль
                messages.warning(request, 'Профиль обновлен, но личные данные не изменены (требуется пароль).')
                return redirect('profile_view')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        user_form = UserUpdateForm(instance=request.user, user=request.user)
        profile_form = ClientProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'is_new': created,
    })


@login_required
def my_offers(request):
    """Список КП пользователя"""
    try:
        profile = request.user.clientprofile
    except:
        messages.warning(request, 'Пожалуйста, заполните ваш профиль.')
        return redirect('profile_edit')

    # Заглушка - можно заменить на реальные данные
    offers = []

    return render(request, 'accounts/offers/list.html', {
        'offers': offers,
        'profile': profile,
    })


@login_required
def offer_detail(request, pk):
    """Детальная страница КП"""
    # Заглушка
    return render(request, 'accounts/offers/detail.html', {})


@login_required
def change_password(request):
    """Смена пароля"""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Обновляем сессию, чтобы пользователь не разлогинился
            update_session_auth_hash(request, user)
            messages.success(request, 'Пароль успешно изменен!')
            return redirect('profile_edit')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки.')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


# accounts/views.py - добавляем новые функции
@login_required
def delete_profile(request):
    """Удаление профиля пользователя (только профиль, не пользователя)"""
    if request.method == 'POST':
        try:
            profile = request.user.clientprofile
            user_id = request.user.id
            username = request.user.username

            # Удаляем профиль
            profile.delete()

            # Выходим из системы
            logout(request)

            messages.success(request, f'Ваш профиль успешно удален. Вы можете зарегистрироваться снова.')
            return redirect('home')
        except:
            messages.error(request, 'Ошибка при удалении профиля.')
            return redirect('profile_view')

    return render(request, 'accounts/delete_profile.html')


@login_required
def delete_account(request):
    """Полное удаление учетной записи (пользователь + профиль)"""
    if request.method == 'POST':
        try:
            user = request.user
            username = user.username

            # Выходим из системы
            logout(request)

            # Удаляем пользователя (профиль удалится автоматически из-за on_delete=CASCADE)
            user.delete()

            messages.success(request, f'Ваша учетная запись {username} полностью удалена.')
            return redirect('home')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении учетной записи: {str(e)}')
            return redirect('profile_view')

    return render(request, 'accounts/delete_account.html')