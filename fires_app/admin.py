from django.contrib.gis import admin
from django.contrib.gis.forms.widgets import OpenLayersWidget
from solo.admin import SingletonModelAdmin

from .models import FireModis, FireViirs, Satellite, SiteConfiguration


class GoogleMapWidget(OpenLayersWidget):
    template_name = 'gis/google_yandex.html'


class BaseFireAdmin(admin.GISModelAdmin):
    ordering = ('-date',)
    list_select_related = ('satellite',)
    list_filter = ('satellite', 'night', 'cdate')

    gis_widget = GoogleMapWidget
    gis_widget_kwargs = {
        'attrs': {
            'default_lon': 37.6173,  # Москва (долгота)
            'default_lat': 55.7558,  # Москва (широта)
            'default_zoom': 10,
        },
    }

    class Media:
        css = {'all': ('css/admin/fireadmin.css',)}


@admin.register(FireModis)
class ModisFireAdmin(BaseFireAdmin):
    list_display = ('date', 'satellite', 'confidence', 'frp', 'brightness21', 'brightness31')


@admin.register(FireViirs)
class ViirsFireAdmin(BaseFireAdmin):
    list_display = ('date', 'satellite', 'confidence', 'frp', 'brightness_ti4', 'brightness_ti5')


admin.site.register(Satellite)
admin.site.register(SiteConfiguration, SingletonModelAdmin)
