from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Eleve

OUI_NON = [("True", "Oui"), ("False", "Non")]

class ConnexionForm(AuthenticationForm):
    username = forms.CharField(label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={"class": "form-control", "autofocus": True}))
    password = forms.CharField(label="Mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"}))

class EleveForm(forms.ModelForm):
    parent_sait_lire = forms.TypedChoiceField(
        label="Le parent sait-il lire le français ?", choices=OUI_NON,
        coerce=lambda v: v == "True", widget=forms.Select(attrs={"class": "form-select"}))
    parent_sait_ecrire = forms.TypedChoiceField(
        label="Le parent sait-il écrire le français ?", choices=OUI_NON,
        coerce=lambda v: v == "True", widget=forms.Select(attrs={"class": "form-select"}))

    class Meta:
        model = Eleve
        fields = ["matricule", "nom", "prenom", "genre", "classe", "type_parent",
                  "parent_nom", "parent_prenom", "parent_telephone",
                  "parent_sait_lire", "parent_sait_ecrire"]
        widgets = {
            "matricule": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex. ELV-2026-001"}),
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "prenom": forms.TextInput(attrs={"class": "form-control"}),
            "genre": forms.Select(attrs={"class": "form-select"}),
            "classe": forms.Select(attrs={"class": "form-select"}),
            "type_parent": forms.Select(attrs={"class": "form-select"}),
            "parent_nom": forms.TextInput(attrs={"class": "form-control"}),
            "parent_prenom": forms.TextInput(attrs={"class": "form-control"}),
            "parent_telephone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex. 07 00 00 00 00"}),
        }

    def clean_matricule(self):
        return self.cleaned_data["matricule"].strip().upper()

    def clean_nom(self):
        return self.cleaned_data["nom"].strip()

    def clean_prenom(self):
        return self.cleaned_data["prenom"].strip()

    def clean_parent_nom(self):
        return self.cleaned_data["parent_nom"].strip()

    def clean_parent_prenom(self):
        return self.cleaned_data["parent_prenom"].strip()

    def clean_parent_telephone(self):
        value = self.cleaned_data["parent_telephone"].strip()
        if len(value) < 8:
            raise forms.ValidationError("Veuillez saisir un numéro de téléphone valide.")
        return value
