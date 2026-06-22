from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('dohvati-pjesme/', views.dohvati_pjesme_json, name='dohvati_pjesme_json'),
    path('pretraga/', views.pretraga, name='pretraga'),
    path('izvodjac/<int:izvodjac_id>/', views.profil_izvodjaca, name='profil_izvodjaca'),
    path('api/omiljene/', views.api_omiljene, name='api_omiljene'),
    path('api/ukloni-iz-albuma/', views.api_ukloni_iz_albuma, name='api_ukloni_iz_albuma'),
    path('albumi/', views.popis_albuma, name='popis_albuma'),
    path('literatura/', views.popis_literature, name='popis_literature'),
    path('album/<int:album_id>/', views.detalji_albuma, name='detalji_albuma'),
    path('prijava/', auth_views.LoginView.as_view(template_name='soundwave/prijava.html'), name='login'),
    path('odjava/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('registracija/', views.registracija, name='register'),
]