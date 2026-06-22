from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

class RegistracijaForma(UserCreationForm):
    # Definiramo novo pravilo: dopuštamo slova, brojke, kvačice i razmake
    username = forms.CharField(
        label="Korisničko ime",
        validators=[
            RegexValidator(
                regex=r'^[\w\sčćžšđŽĆČŠĐ]+$',
                message="Korisničko ime može sadržavati samo slova, brojke i razmake."
            )
        ]
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)