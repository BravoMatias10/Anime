import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .forms import AnimeForm
from .models import Anime
from .serializers import AnimeSerializer


def listar(request):
    animes = Anime.objects.order_by('id')
    return render(request, 'animes/listar.html', {'animes': animes})


@require_http_methods(['GET', 'POST'])
def formulario_anime(request, pk=None):
    anime = get_object_or_404(Anime, pk=pk) if pk is not None else None
    datos = request.POST if request.method == 'POST' else None
    form = AnimeForm(datos, instance=anime)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar')

    titulo = 'Editar anime' if anime else 'Agregar anime'
    return render(request, 'animes/formulario.html', {'form': form, 'titulo': titulo})


@require_http_methods(['GET', 'POST'])
def eliminar_anime(request, pk):
    anime = get_object_or_404(Anime, pk=pk)

    if request.method == 'POST':
        anime.delete()
        return redirect('listar')

    return render(request, 'animes/eliminar.html', {'anime': anime})


@api_view(['GET', 'POST'])
def api_animes(request):
    if request.method == 'GET':
        animes = Anime.objects.order_by('id')
        serializer = AnimeSerializer(animes, many=True)
        return Response(serializer.data)

    serializer = AnimeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def api_anime(request, pk):
    anime = get_object_or_404(Anime, pk=pk)

    if request.method == 'GET':
        serializer = AnimeSerializer(anime)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = AnimeSerializer(anime, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    anime.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


def referencia(request):
    url = 'https://api.jikan.moe/v4/top/anime'
    consulta = Request(url, headers={'User-Agent': 'CatalogoAnime/1.0', 'Accept': 'application/json'})
    animes = []
    error = ''
    try:
        with urlopen(consulta, timeout=5) as respuesta:
            animes = json.load(respuesta)['data'][:6]
    except (URLError, TimeoutError, ValueError, KeyError):
        error = 'No se pudo consultar Jikan. Intenta más tarde.'

    contexto = {'animes': animes, 'error': error}
    return render(request, 'animes/referencia.html', contexto)
