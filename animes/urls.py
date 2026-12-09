from django.urls import path

from . import views

urlpatterns = [
    path('', views.listar, name='listar'),
    path('referencia/', views.referencia, name='referencia'),
    path('api/animes/', views.api_animes, name='api_animes'),
    path('api/animes/<int:pk>/', views.api_anime, name='api_anime'),
]
