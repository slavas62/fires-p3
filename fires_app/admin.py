from django.contrib.gis import admin
from .models import*
from solo.admin import SingletonModelAdmin
from fires_app.models import FireModis, FireViirs, Satellite, SiteConfiguration
from django.contrib.gis.forms.widgets import OpenLayersWidget

class GoogleMapWidget(OpenLayersWidget):
    template_name = 'gis/google_yandex.html'

@admin.register(FireModis)
class ModisFireAdmin(admin.GISModelAdmin):
    list_display = ('date', 'satellite', 'confidence', 'frp', 'brightness21', 'brightness31')
    ordering = ('-date',)

    gis_widget = GoogleMapWidget
    gis_widget_kwargs = {
        'attrs': {
            'default_lon': 37.6173,  # Москва (долгота)
            'default_lat': 55.7558,  # Москва (широта)
            'default_zoom': 10,
        },
    }

    class Media:
        css = {'all':('css/admin/fireadmin.css',)}


@admin.register(FireViirs)
class ViirsFireAdmin(admin.GISModelAdmin):
    list_display = ('date', 'satellite', 'confidence', 'frp', 'brightness_ti4', 'brightness_ti5')
    ordering = ('-date',)
 
    gis_widget = GoogleMapWidget
    gis_widget_kwargs = {
        'attrs': {
            'default_lon': 37.6173,  # Москва (долгота)
            'default_lat': 55.7558,  # Москва (широта)
            'default_zoom': 10,
        },
    }

    class Media:
        css = {'all':('css/admin/fireadmin.css',)}

#admin.site.register(FireModis, ModisFireAdmin)
#admin.site.register(FireViirs, ViirsFireAdmin)
admin.site.register(Satellite)
admin.site.register(SiteConfiguration, SingletonModelAdmin)