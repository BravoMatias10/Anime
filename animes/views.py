import json
import logging
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .forms import AnimeForm
from .models import Anime
from .serializers import AnimeSerializer


logger = logging.getLogger(__name__)


def listar(request):
    animes = Anime.objects.order_by('id')
    contexto = {'animes': animes, **ranking_jikan()}
    return render(request, 'animes/listar.html', contexto)


@require_http_methods(['GET', 'POST'])
def formulario_anime(request, pk=None, mal_id=None):
    anime = get_object_or_404(Anime, pk=pk) if pk is not None else None
    datos = request.POST if request.method == 'POST' else None
    inicial = {}
    aviso = ''

    if mal_id is not None and request.method == 'GET':
        ranking = ranking_jikan()
        seleccionado = next(
            (ficha for ficha in ranking['ranking'] if ficha.get('mal_id') == mal_id),
            None,
        )
        if seleccionado:
            fecha = (seleccionado.get('aired') or {}).get('from') or ''
            generos = [genero['name'] for genero in seleccionado.get('genres') or []]
            inicial = {
                'titulo': seleccionado.get('title'),
                'sinopsis': seleccionado.get('synopsis'),
                'genero': ', '.join(generos),
                'anio': seleccionado.get('year') or fecha[:4],
                'episodios': seleccionado.get('episodes'),
            }
        else:
            aviso = 'No se pudo recuperar ese anime de Jikan. Puedes completar el formulario.'

    form = AnimeForm(datos, instance=anime, initial=inicial)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar')

    titulo = 'Editar anime' if anime else 'Agregar anime'
    contexto = {'form': form, 'titulo': titulo, 'aviso': aviso}
    return render(request, 'animes/formulario.html', contexto)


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


def ranking_jikan():
    ranking = cache.get('ranking_jikan')
    if ranking is not None:
        return {'ranking': ranking}

    respaldo = cache.get('ultimo_ranking_jikan')
    if cache.get('pausa_jikan'):
        return {'ranking': respaldo or [], 'jikan_error': True}

    url = 'https://api.jikan.moe/v4/top/anime?limit=6'
    consulta = Request(url, headers={'User-Agent': 'CatalogoAnime/1.0', 'Accept': 'application/json'})
    try:
        with urlopen(consulta, timeout=5) as respuesta:
            ranking = json.load(respuesta)['data']
        if not isinstance(ranking, list) or not all(isinstance(ficha, dict) for ficha in ranking):
            raise ValueError('Formato inesperado en el ranking de Jikan')
    except (URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
        logger.warning('Falló la consulta del ranking de Jikan: %s', error)
        cache.set('pausa_jikan', True, 30)
        return {'ranking': respaldo or [], 'jikan_error': True}

    ranking = ranking[:6]
    cache.set('ranking_jikan', ranking, 300)
    cache.set('ultimo_ranking_jikan', ranking, 86400)
    return {'ranking': ranking}


def referencia(request):
    return render(request, 'animes/referencia.html', ranking_jikan())
