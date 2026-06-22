from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Izvodjac(models.Model):
    ime = models.CharField(max_length=255)
    biografija = models.TextField(blank=True, null=True)
    slika = models.URLField(max_length=500, blank=True, null=True)
    broj_slusatelja = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Izvođači"

    def __str__(self):
        return self.ime

class Pjesma(models.Model):
    naslov = models.CharField(max_length=255)
    izvodjac = models.ForeignKey(Izvodjac, on_delete=models.CASCADE, related_name='pjesme')
    trajanje = models.CharField(max_length=10)
    slika_albuma = models.URLField(max_length=500)
    putanja_audia = models.URLField(max_length=500)

    class Meta:
        verbose_name_plural = "Pjesme"

    def __str__(self):
        return f"{self.naslov} - {self.izvodjac.ime}"

class Album(models.Model):
    korisnik = models.ForeignKey(User, on_delete=models.CASCADE, related_name='albumi')
    naziv = models.CharField(max_length=255)
    pjesme = models.ManyToManyField(Pjesma, related_name='albumi', blank=True)
    kreirano = models.DateTimeField(auto_now_add=True)

    @property
    def slika(self):
        prva = self.pjesme.first()
        if prva:
            return prva.slika_albuma
        return None

    def __str__(self):
        return self.naziv

@receiver(post_save, sender=User)
def kreiraj_omiljene_pjesme(sender, instance, created, **kwargs):
    if created:
        Album.objects.create(korisnik=instance, naziv="Omiljene pjesme")