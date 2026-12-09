from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Anime(models.Model):
    titulo = models.CharField('título', max_length=200)
    sinopsis = models.TextField()
    genero = models.CharField('género', max_length=100)
    anio = models.PositiveIntegerField(
        'año', validators=[MinValueValidator(1900), MaxValueValidator(9999)],
    )
    episodios = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(2147483647)],
    )

    def __str__(self):
        return self.titulo
