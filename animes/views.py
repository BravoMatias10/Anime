import json
import logging
from html import unescape
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import strip_tags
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
    contexto = {'animes': animes, **ranking_anilist()}
    return render(request, 'animes/listar.html', contexto)


@require_http_methods(['GET', 'POST'])
def formulario_anime(request, pk=None, anilist_id=None):
    anime = get_object_or_404(Anime, pk=pk) if pk is not None else None
    datos = request.POST if request.method == 'POST' else None
    inicial = {}
    aviso = ''

    if anilist_id is not None and request.method == 'GET':
        ranking = ranking_anilist()
        seleccionado = next(
            (ficha for ficha in ranking['ranking'] if ficha.get('id') == anilist_id),
            None,
        )
        if seleccionado:
            inicial = {
                'titulo': seleccionado['title']['romaji'],
                'sinopsis': unescape(strip_tags(seleccionado.get('description') or '')),
                'genero': ', '.join(seleccionado.get('genres') or []),
                'anio': (seleccionado.get('startDate') or {}).get('year'),
                'episodios': seleccionado.get('episodes'),
            }
        else:
            aviso = 'No se pudo recuperar ese anime de AniList. Puedes completar el formulario.'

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


def ranking_anilist():
    ranking = cache.get('ranking_anilist')
    if ranking is not None:
        return {'ranking': ranking}

    respaldo = cache.get('ultimo_ranking_anilist')
    if cache.get('pausa_anilist'):
        return {'ranking': respaldo or [], 'anilist_error': True}

    consulta = '''
        {
            Page(perPage: 48) {
                media(type: ANIME, sort: POPULARITY_DESC, isAdult: false) {
                    id
                    title { romaji }
                    description(asHtml: false)
                    genres
                    startDate { year }
                    episodes
                    format
                    averageScore
                    coverImage { large }
                }
            }
        }
    '''
    cuerpo = json.dumps({'query': ' '.join(consulta.split())}, separators=(',', ':'))
    peticion = Request(
        'https://graphql.anilist.co',
        data=cuerpo.encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'CatalogoAnime/1.0 (+https://github.com/BravoMatias10/Anime)',
        },
        method='POST',
    )
    try:
        with urlopen(peticion, timeout=10) as respuesta:
            resultado = json.load(respuesta)
        if resultado.get('errors'):
            raise ValueError('AniList rechazó la consulta GraphQL')
        ranking = resultado['data']['Page']['media']
        if not isinstance(ranking, list) or not all(isinstance(ficha, dict) for ficha in ranking):
            raise ValueError('Formato inesperado en el ranking de AniList')
    except (URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
        logger.warning('Falló la consulta del ranking de AniList: %s', error)
        cache.set('pausa_anilist', True, 30)
        return {'ranking': respaldo or [], 'anilist_error': True}

    ranking = ranking[:48]
    cache.set('ranking_anilist', ranking, 300)
    cache.set('ultimo_ranking_anilist', ranking, 86400)
    return {'ranking': ranking}


def referencia(request):
    return render(request, 'animes/referencia.html', ranking_anilist())
