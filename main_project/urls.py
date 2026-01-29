from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('companies/', include('companies.urls')),
    path('services/', include('services.urls')),
    path('offers/', include('commercial_offers.urls')),
]

# Только для разработки! В продакшене используй nginx/apache
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)