from django import forms
from .models import Investissement, Categorie


class InvestissementForm(forms.ModelForm):
    class Meta:
        model = Investissement
        fields = ["nom", "categorie", "prix_achat", "quantite", "date_acquisition", "prix_marche_actuel"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Bitcoin, Orange SA..."}),
            "categorie": forms.Select(attrs={"class": "form-select"}),
            "prix_achat": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "quantite": forms.NumberInput(attrs={"class": "form-control", "step": "0.0001"}),
            "date_acquisition": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "prix_marche_actuel": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }


class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ["nom"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Crypto, Bourse..."})
        }
