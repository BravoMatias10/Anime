from django.urls import include, path

urlpatterns = [
    path('', include('animes.urls')),
]
