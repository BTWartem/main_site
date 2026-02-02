from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.contrib.auth.forms import AuthenticationForm
from .forms import UserRegisterForm, ClientProfileForm, UserUpdateForm, CustomAuthenticationForm
from .models import ClientProfile


def register_view(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        user_form = UserRegisterForm(request.POST)
        profile_form = ClientProfileForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            try:
                # Используем транзакцию для атомарности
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
                # Обработка ошибок уникальности
                if 'unique constraint' in str(e).lower():
                    messages.error(request, 'Пользователь с таким email или логином уже существует.')
                else:
                    messages.error(request, f'Произошла ошибка при регистрации: {str(e)}')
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
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name or user.username}!')

            # Редирект на страницу, с которой пришли, или на дашборд
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Неверный логин или пароль.')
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
    try:
        profile = request.user.clientprofile
    except ClientProfile.DoesNotExist:
        # Если профиля нет - редирект на создание профиля
        messages.warning(request, 'Пожалуйста, заполните ваш профиль.')
        return redirect('profile_edit')

    context = {
        'profile': profile,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """Просмотр профиля"""
    try:
        profile = request.user.clientprofile
    except ClientProfile.DoesNotExist:
        # Если профиля нет - редирект на создание
        messages.warning(request, 'Пожалуйста, заполните ваш профиль.')
        return redirect('profile_edit')

    return render(request, 'accounts/profile_view.html', {'profile': profile})


@login_required
def profile_edit(request):
    """Редактирование профиля"""
    try:
        profile = request.user.clientprofile
        is_new = False
    except ClientProfile.DoesNotExist:
        # Создаем новый профиль
        profile = ClientProfile(user=request.user)
        is_new = True

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ClientProfileForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            if is_new:
                messages.success(request, 'Профиль успешно создан!')
            else:
                messages.success(request, 'Профиль успешно обновлен!')

            return redirect('profile_view')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ClientProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'is_new': is_new,
    })


@login_required
def my_offers(request):
    """Список КП пользователя"""
    try:
        profile = request.user.clientprofile
    except ClientProfile.DoesNotExist:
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