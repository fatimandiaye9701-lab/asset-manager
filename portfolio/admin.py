from django.contrib import admin
from .models import Categorie, Investissement


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ["nom"]
    search_fields = ["nom"]


@admin.register(Investissement)
class InvestissementAdmin(admin.ModelAdmin):
    list_display = ["nom", "categorie", "prix_achat", "quantite", "valeur_totale_affichage", "date_acquisition"]
    list_filter = ["categorie"]
    search_fields = ["nom"]
    date_hierarchy = "date_acquisition"

    @admin.display(description="Valeur Totale")
    def valeur_totale_affichage(self, obj):
        return f"{obj.valeur_totale():,.2f} FCFA"
