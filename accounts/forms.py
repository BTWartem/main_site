from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, PasswordResetForm
from .models import ClientProfile
from .backends import EmailOrUsernameModelBackend


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(required=True, label='Имя')
    last_name = forms.CharField(required=True, label='Фамилия')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Проверяем, что email уникален
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Этот email уже используется другим пользователем.')
        return email


class ClientProfileForm(forms.ModelForm):
    class Meta:
        model = ClientProfile
        fields = ['company_name', 'phone', 'position', 'avatar']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Делаем все поля необязательными
        for field in self.fields:
            self.fields[field].required = False


class UserUpdateForm(forms.ModelForm):
    current_password = forms.CharField(
        label='Текущий пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Введите текущий пароль'}),
        required=False,
        help_text='Для сохранения изменений введите текущий пароль'
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Проверяем, что email уникален, но пропускаем текущего пользователя
        if User.objects.filter(email=email).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError('Этот email уже используется другим пользователем.')
        return email

    def clean_current_password(self):
        current_password = self.cleaned_data.get('current_password')
        if current_password and not self.user.check_password(current_password):
            raise forms.ValidationError('Неверный текущий пароль.')
        return current_password

    def save(self, commit=True):
        # Сохраняем изменения только если введен правильный пароль
        if self.cleaned_data.get('current_password'):
            user = super().save(commit=False)
            if commit:
                user.save()
            return user
        else:
            # Если пароль не введен, не сохраняем изменения
            return self.user


# accounts/forms.py - обновляем CustomAuthenticationForm
class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин или Email',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите логин или email',
            'autocomplete': 'username',
            'autofocus': 'autofocus'
        })
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите пароль',
            'autocomplete': 'current-password'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Убираем стандартную валидацию username
        self.fields['username'].validators = []

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            # Используем наш кастомный бэкенд
            from .backends import EmailOrUsernameModelBackend
            backend = EmailOrUsernameModelBackend()
            user = backend.authenticate(
                request=self.request,
                username=username,
                password=password
            )

            if user is None:
                # Пробуем стандартный бэкенд на всякий случай
                from django.contrib.auth import authenticate
                user = authenticate(
                    request=self.request,
                    username=username,
                    password=password
                )

            if user is None:
                raise forms.ValidationError(
                    'Неверный логин/email или пароль. Проверьте правильность введенных данных.'
                )
            else:
                # Устанавливаем бэкенд для пользователя
                user.backend = 'accounts.backends.EmailOrUsernameModelBackend'
                self.user_cache = user

        return self.cleaned_data

    def get_user(self):
        """Переопределяем для возврата пользователя с указанным бэкендом"""
        user = super().get_user()
        if user:
            user.backend = 'accounts.backends.EmailOrUsernameModelBackend'
        return user


class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label='Текущий пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Введите текущий пароль'}),
        strip=False,
    )
    new_password1 = forms.CharField(
        label='Новый пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Введите новый пароль'}),
        strip=False,
    )
    new_password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={'placeholder': 'Повторите новый пароль'}),
        strip=False,
    )


class CustomPasswordResetForm(PasswordResetForm):
    def clean_email(self):
        email = self.cleaned_data['email']
        # Проверяем, существует ли пользователь с таким email
        if not User.objects.filter(email__iexact=email, is_active=True).exists():
            raise forms.ValidationError('Пользователь с таким email не найден.')
        return email