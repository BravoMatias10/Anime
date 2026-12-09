# Catálogo de anime

Evaluación práctica de una API REST con Python 3.11.0, Django 3.2.25, Django REST Framework 3.14.0 y SQLite. La interfaz usa plantillas HTML y CSS.

## Ejecutar

Con Python 3.11.0, abre una terminal en la carpeta de `manage.py` y crea un entorno virtual.

- Linux o macOS: `python3.11 -m venv .venv` y después `source .venv/bin/activate`.
- Windows (PowerShell): `py -3.11 -m venv .venv` y después `.\.venv\Scripts\Activate.ps1`.

```sh
python --version
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Abre [el catálogo](http://127.0.0.1:8000/). SQLite se crea al aplicar las migraciones. Desde la portada puedes agregar, editar o eliminar registros con los botones de la tabla. El botón Eliminar abre una página de confirmación.

## Cómo está organizado

- `catalogo/` configura Django y contiene las rutas generales.
- `animes/models.py` define el modelo `Anime` con cinco campos: `titulo`, `sinopsis`, `genero`, `anio` y `episodios`, además del ID automático.
- `animes/serializers.py` valida los datos de POST y PUT y prepara los datos para las respuestas JSON.
- `animes/views.py` contiene las vistas con funciones. Las vistas de la API usan `@api_view`. Para actualizar, el serializador recibe el anime existente y los datos nuevos.
- `animes/urls.py` conecta las rutas y las funciones. Las plantillas HTML heredan de `base.html` y el CSS se carga desde `static`.

La estructura sigue el proyecto anterior de productos: una aplicación, rutas con `path()`, vistas con funciones, una tabla y plantillas que heredan de una base. El serializador se parece al `ModelForm` anterior por su tarea de validar y guardar.

## API propia y consulta a AniList

| Método | Ruta | Resultado |
| --- | --- | --- |
| GET | `/api/animes/` | 200 y la lista de animes guardados. |
| POST | `/api/animes/` | 201 y el anime creado. |
| GET | `/api/animes/{id}/` | 200 y el anime solicitado. |
| PUT | `/api/animes/{id}/` | 200 y el anime actualizado. Envía los cinco campos. |
| DELETE | `/api/animes/{id}/` | 204 con cuerpo vacío. |

La API devuelve 400 en caso de datos inválidos y 404 cuando el ID no existe. El año es un entero entre 1900 y 9999 y la cantidad de episodios debe ser positiva.

La [portada](http://127.0.0.1:8000/) muestra hasta doce títulos del [catálogo de AniList](https://docs.anilist.co/) ordenados por popularidad. Django envía una consulta GraphQL por POST a `https://graphql.anilist.co` con `urllib.request`, incluido en Python, y reutiliza la respuesta durante cinco minutos. Si AniList falla, la aplicación muestra un aviso y puede mostrar los últimos resultados disponibles en la memoria del servidor. El panel **Mi catálogo** sigue disponible con sus registros de SQLite.

**Agregar a mi catálogo** abre un formulario con los datos del anime de AniList ya completados. Al pulsar **Guardar** se crea una copia en SQLite que puedes editar o eliminar. Puedes completar a mano cualquier campo que AniList haya dejado vacío. Las operaciones de la API propia se aplican a esos registros de SQLite.

## Demostración para la evaluación

Ejemplos para Linux, macOS o Git Bash. En Postman puedes importar cada comando curl o pegar el cuerpo en **Body → raw → JSON**.

1. **Crea** un anime y copia el `id` de la respuesta 201.
2. **Consulta** ese mismo ID. Sustituye `1` por el valor obtenido. Tras el GET puedes mostrar el anime también en la portada.
3. Para completar el CRUD, actualiza el género y elimina el registro.

```sh
curl -i -X POST http://127.0.0.1:8000/api/animes/ \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Cowboy Bebop","sinopsis":"Un equipo de cazarrecompensas viaja por el espacio.","genero":"Ciencia ficción","anio":1998,"episodios":26}'

curl -i http://127.0.0.1:8000/api/animes/1/

curl -i -X PUT http://127.0.0.1:8000/api/animes/1/ \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Cowboy Bebop","sinopsis":"Un equipo de cazarrecompensas viaja por el espacio.","genero":"Ciencia ficción y aventura","anio":1998,"episodios":26}'

curl -i -X DELETE http://127.0.0.1:8000/api/animes/1/
curl -i http://127.0.0.1:8000/api/animes/1/
```

El último GET devuelve 404. Para explicar el recorrido al docente, sigue la petición desde la ruta a la vista, muestra la validación del serializador y explica dónde se guarda el registro.
