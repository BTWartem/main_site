from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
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
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name or user.username}!')
            return redirect('dashboard')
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
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ClientProfileForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            if created:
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