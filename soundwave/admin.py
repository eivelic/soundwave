# Register your models here.
from django.contrib import admin
from .models import Izvodjac, Pjesma, Album

# Registracija modela kako bi ih vidio u /admin panelu
admin.site.register(Izvodjac)
admin.site.register(Pjesma)
admin.site.register(Album)