from django.urls import path, include
from . import views

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    path('', views.home, name='home'),
    path('autocomplete/', views.autocomplete, name='autocomplete'),
    path('tablet/<str:name>/', views.tablet_detail, name='tablet_detail'),
]