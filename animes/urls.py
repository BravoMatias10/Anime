from django.urls import path

from . import views

urlpatterns = [
    path('', views.listar, name='listar'),
    path('agregar/', views.formulario_anime, name='agregar'),
    path('agregar/jikan/<int:mal_id>/', views.formulario_anime, name='agregar_jikan'),
    path('editar/<int:pk>/', views.formulario_anime, name='editar'),
    path('eliminar/<int:pk>/', views.eliminar_anime, name='eliminar'),
    path('referencia/', views.referencia, name='referencia'),
    path('api/animes/', views.api_animes, name='api_animes'),
    path('api/animes/<int:pk>/', views.api_anime, name='api_anime'),
]
