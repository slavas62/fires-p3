# -*- coding: utf-8 -*-
from django.contrib.gis.db import models
from solo.models import SingletonModel


class Satellite(models.Model):
    satellite = models.CharField('спутник', max_length=32, unique=True)
    short_satellite_name = models.CharField('спутник сокращенно', max_length=8, unique=True)

    class Meta:
        verbose_name = 'Спутник'
        verbose_name_plural = 'Спутники'
        db_table = 'satellite'

    def __str__(self):
        return self.satellite


class FireModis(models.Model):
    date = models.DateTimeField('дата и время (UTC) получения данных о MODIS', null=True, db_index=True)
    cdate = models.DateField('дата получения данных о MODIS', null=True)
    ctime = models.TimeField('время (UTC) получения данных о MODIS', null=True)
    satellite = models.ForeignKey(Satellite, on_delete=models.CASCADE)
    confidence = models.DecimalField('достоверность (0-100%)', max_digits=3, decimal_places=0)
    frp = models.DecimalField('мощность пожара', max_digits=8, decimal_places=2)
    brightness21 = models.DecimalField('температура по каналу 21/22 (в Кельвинах)', max_digits=6, decimal_places=2)
    brightness31 = models.DecimalField('температура по каналу 31 (в Кельвинах)', max_digits=6, decimal_places=2)
    scan = models.DecimalField('размер пиксела в направлении сканирования', max_digits=4, decimal_places=2)
    track = models.DecimalField('размер пиксела в направлении траектории', max_digits=4, decimal_places=2)
    version = models.CharField('версия', max_length=12)
    night = models.BooleanField('Признак ночного снимка', default=False)
    geometry = models.PointField('Геоточка', srid=4326)

    class Meta:
        unique_together = ('geometry', 'date')
        verbose_name = 'MODIS данные о пожаре'
        verbose_name_plural = 'MODIS данные о пожарах'
        db_table = 'fireModis'

    def __str__(self):
        return str(self.date)


class FireViirs(models.Model):
    date = models.DateTimeField('дата и время (UTC) получения данных о VIIRS', null=True, db_index=True)
    cdate = models.DateField('дата получения данных о VIIRS', null=True)
    ctime = models.TimeField('время (UTC) получения данных о VIIRS', null=True)
    satellite = models.ForeignKey(Satellite, on_delete=models.CASCADE)
    confidence = models.DecimalField('достоверность (0-100%)', max_digits=3, decimal_places=0)
    frp = models.DecimalField('мощность пожара', max_digits=8, decimal_places=2)
    brightness_ti4 = models.DecimalField('температура по каналу I-4 (в Кельвинах)', max_digits=6, decimal_places=2)
    brightness_ti5 = models.DecimalField('температура по каналу I-5 (в Кельвинах)', max_digits=6, decimal_places=2)
    scan = models.DecimalField('размер пиксела в направлении сканирования', max_digits=4, decimal_places=2)
    track = models.DecimalField('размер пиксела в направлении траектории', max_digits=4, decimal_places=2)
    version = models.CharField('версия', max_length=12)
    night = models.BooleanField('Признак ночного снимка', default=False)
    geometry = models.PointField('Геоточка', srid=4326)

    class Meta:
        unique_together = ('geometry', 'date')
        verbose_name = 'VIIRS данные о пожаре'
        verbose_name_plural = 'VIIRS данные о пожарах'
        db_table = 'fireViirs'

    def __str__(self):
        return str(self.date)


class SiteConfiguration(SingletonModel):
    url_modis = models.URLField(
        'URL MODIS',
        default='https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/shapes/zips/MODIS_C6_1_Russia_Asia_24h.zip',
    )
    url_viirs = models.URLField(
        'URL VIIRS',
        default='https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-21-viirs-c2/shapes/zips/J2_VIIRS_C2_Russia_Asia_24h.zip',
    )

    class Meta:
        verbose_name = 'Настройки сайта'

    def __str__(self):
        return 'Настройки сайта'
