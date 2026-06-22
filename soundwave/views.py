# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from .models import Pjesma, Album, Izvodjac

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

# Na vrh datoteke views.py dodaj uvoz tvoje nove forme:
from .forms import RegistracijaForma

from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages

def registracija(request):
    if request.method == 'POST':
        # Ručno izvlačimo podatke iz HTML polja
        korisnicko_ime = request.POST.get('username_rucno', '').strip()
        lozinka = request.POST.get('password_rucno', '')
        lozinka_potvrda = request.POST.get('password_confirm_rucno', '')
        
        # 1. Provjera jesu li sva polja popunjena
        if not korisnicko_ime or not lozinka:
            messages.error(request, "Sva polja moraju biti popunjena!")
            return render(request, 'soundwave/registracija.html')
            
        # 2. Provjera podudaraju li se lozinke
        if lozinka != lozinka_potvrda:
            messages.error(request, "Lozinke se ne podudaraju!")
            return render(request, 'soundwave/registracija.html', {'trenutno_ime': korisnicko_ime})
            
        # 3. Provjera postoji li već korisnik s tim imenom
        if User.objects.filter(username=korisnicko_ime).exists():
            messages.error(request, "Korisničko ime je već zauzeto!")
            return render(request, 'soundwave/registracija.html')
            
        try:
            # Kreiramo korisnika izravno u bazi podataka (ovo dopušta razmake!)
            novi_korisnik = User.objects.create_user(username=korisnicko_ime, password=lozinka)
            login(request, novi_korisnik)
            messages.success(request, "Registracija uspješna!")
            return redirect('index')
        except Exception as e:
            messages.error(request, f"Greška pri kreiranju: {e}")
            return render(request, 'soundwave/registracija.html', {'trenutno_ime': korisnicko_ime})
            
    return render(request, 'soundwave/registracija.html')

@login_required
def index(request):
    return render(request, 'soundwave/index.html')

@login_required
def dohvati_pjesme_json(request):
    pjesma_id = request.GET.get('pjesma_id')
    
    if pjesma_id:
        pjesma = get_object_or_404(Pjesma, id=pjesma_id)
        return JsonResponse({
            'id': pjesma.id,
            'naslov': pjesma.naslov,
            'izvodjac': pjesma.izvodjac.ime,
            'trajanje': pjesma.trajanje,
            'slika_albuma': pjesma.slika_albuma,
            'putanja_audia': pjesma.putanja_audia,
        })
        
    pjesme = Pjesma.objects.all()
    podaci = []
    for p in pjesme:
        podaci.append({
            'id': p.id,
            'naslov': p.naslov,
            'izvodjac': p.izvodjac.ime,
            'trajanje': p.trajanje,
            'slika_albuma': p.slika_albuma,
            'putanja_audia': p.putanja_audia,
        })
    return JsonResponse(podaci, safe=False)

@login_required
def pretraga(request):
    korisnik = request.user
    pojam = request.GET.get('pojam', '').strip()
    
    if request.method == 'POST' and 'kreiraj_i_dodaj' in request.POST:
        naziv_albuma = request.POST.get('novi_album_naziv', '').strip()
        pjesma_id = request.POST.get('pjesma_id')
        if naziv_albuma and pjesma_id:
            pjesma = get_object_or_404(Pjesma, id=pjesma_id)
            novi_album = Album.objects.create(korisnik=korisnik, naziv=naziv_albuma)
            novi_album.pjesme.add(pjesma)
            messages.success(request, f"Uspješno kreiran album '{naziv_albuma}' i dodana pjesma!")
            return redirect(f'/pretraga/?pojam={pojam}' if pojam else '/pretraga/')

    if request.method == 'POST' and 'dodaj_u_album' in request.POST:
        pjesma_id = request.POST.get('pjesma_id')
        album_id = request.POST.get('album_id')
        if pjesma_id and album_id:
            pjesma = get_object_or_404(Pjesma, id=pjesma_id)
            album = get_object_or_404(Album, id=album_id, korisnik=korisnik)
            
            if album.pjesme.filter(id=pjesma.id).exists():
                messages.warning(request, "Pjesma se već nalazi u tom albumu!")
            else:
                album.pjesme.add(pjesma)
                messages.success(request, "Uspješno dodano u album!")
            return redirect(f'/pretraga/?pojam={pojam}' if pojam else '/pretraga/')

    korisnikovi_albumi = Album.objects.filter(korisnik=korisnik).exclude(naziv="Omiljene pjesme").order_by('id')
    omiljene_album = Album.objects.filter(korisnik=korisnik, naziv="Omiljene pjesme").first()
    lajkane_pjesme_ids = list(omiljene_album.pjesme.values_list('id', flat=True)) if omiljene_album else []

    if pojam:
        pjesme = Pjesma.objects.filter(naslov__icontains=pojam) | Pjesma.objects.filter(izvodjac__ime__icontains=pojam)
        pjesme = pjesme.order_by('naslov')
    else:
        pjesme = Pjesma.objects.all().order_by('-id')[:12]

    context = {
        'pojam': pojam,
        'pjesme': pjesme,
        'korisnikovi_albumi': korisnikovi_albumi,
        'lajkane_pjesme_ids': lajkane_pjesme_ids,
    }
    return render(request, 'soundwave/pretraga.html', context)

@login_required
def profil_izvodjaca(request, izvodjac_id):
    izvodjac = get_object_or_404(Izvodjac, id=izvodjac_id)
    pjesme_izvodjaca = izvodjac.pjesme.all()
    context = {
        'izvodjac': izvodjac,
        'pjesme': pjesme_izvodjaca,
    }
    return render(request, 'soundwave/profil_izvodjaca.html', context)

@login_required
def api_ukloni_iz_albuma(request):
    if request.method == 'POST':
        pjesma_id = request.POST.get('pjesma_id')
        album_id = request.POST.get('album_id')
        pjesma = get_object_or_404(Pjesma, id=pjesma_id)
        album = get_object_or_404(Album, id=album_id, korisnik=request.user)
        
        if album.naziv == "Omiljene pjesme":
            return JsonResponse({'uspjeh': False, 'poruka': 'Koristite srce za omiljene pjesme.'}, status=400)
        
        album.pjesme.remove(pjesma)
        return JsonResponse({'uspjeh': True, 'akcija': 'uklonjeno'})
    return JsonResponse({'uspjeh': False, 'poruka': 'Neispravan zahtjev'}, status=400)

@login_required
def api_omiljene(request):
    if request.method == 'POST':
        pjesma_id = request.POST.get('pjesma_id')
        pjesma = get_object_or_404(Pjesma, id=pjesma_id)
        omiljene_album, created = Album.objects.get_or_create(korisnik=request.user, naziv="Omiljene pjesme")
        
        if omiljene_album.pjesme.filter(id=pjesma.id).exists():
            omiljene_album.pjesme.remove(pjesma)
            return JsonResponse({'uspjeh': True, 'akcija': 'uklonjeno'})
        else:
            omiljene_album.pjesme.add(pjesma)
            return JsonResponse({'uspjeh': True, 'akcija': 'dodano'})
            
    return JsonResponse({'uspjeh': False, 'poruka': 'Neispravan zahtjev'}, status=400)

from django.shortcuts import render
from .models import Album

def popis_albuma(request):
    albumi = Album.objects.filter(korisnik=request.user)
    return render(request, 'soundwave/albumi.html', {'albumi': albumi})

def popis_literature(request):
    return render(request, 'soundwave/literatura.html')

from django.shortcuts import get_object_or_404

def detalji_albuma(request, album_id):
    album = get_object_or_404(Album, id=album_id)
    pjesme = album.pjesme.all()
    je_omiljeni = album.naziv == "Omiljene pjesme"
    return render(request, 'soundwave/album_detail.html', {
        'album': album,
        'pjesme': pjesme,
        'je_omiljeni': je_omiljeni,
    })