from django.urls import path
from . import views

urlpatterns = [
    # УБИРАЕМ: path('', views.services_home, name='services_home'),
    path('category/<int:category_id>/', views.category_services, name='category_services'),
    path('service/<int:service_id>/', views.service_detail, name='service_detail'),
]