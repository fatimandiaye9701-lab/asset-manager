# ============================================================
# ÉTAPE 3 & 4 : Vues Django — Dashboard + API + Export CSV
# ============================================================
import csv
import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from .models import Investissement, Categorie
from .forms import InvestissementForm


# ── ÉTAPE 3 : Dashboard analytique ──────────────────────────

def dashboard(request):
    """
    Vue principale : tableau de bord avec tous les investissements,
    la valeur totale du portefeuille et les indicateurs de performance.
    """
    investissements = Investissement.objects.select_related("categorie").all()

    # Calcul de la valeur totale du portefeuille
    valeur_totale = sum(inv.valeur_totale() for inv in investissements)

    # Répartition par catégorie
    categories = Categorie.objects.all()
    repartition = []
    for cat in categories:
        invs = investissements.filter(categorie=cat)
        valeur_cat = sum(inv.valeur_totale() for inv in invs)
        pourcentage = (valeur_cat / valeur_totale * 100) if valeur_totale > 0 else 0
        repartition.append({
            "categorie": cat.nom,
            "valeur": valeur_cat,
            "pourcentage": round(pourcentage, 1),
        })

    context = {
        "investissements": investissements,
        "valeur_totale": valeur_totale,
        "nb_actifs": investissements.count(),
        "repartition": repartition,
    }
    return render(request, "portfolio/dashboard.html", context)


# ── CRUD ─────────────────────────────────────────────────────

def ajouter_investissement(request):
    if request.method == "POST":
        form = InvestissementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Actif ajouté avec succès !")
            return redirect("dashboard")
    else:
        form = InvestissementForm()
    return render(request, "portfolio/form_investissement.html", {"form": form, "titre": "Ajouter un actif"})


def modifier_investissement(request, pk):
    inv = get_object_or_404(Investissement, pk=pk)
    if request.method == "POST":
        form = InvestissementForm(request.POST, instance=inv)
        if form.is_valid():
            form.save()
            messages.success(request, "Actif modifié avec succès !")
            return redirect("dashboard")
    else:
        form = InvestissementForm(instance=inv)
    return render(request, "portfolio/form_investissement.html", {"form": form, "titre": "Modifier l'actif"})


def supprimer_investissement(request, pk):
    inv = get_object_or_404(Investissement, pk=pk)
    if request.method == "POST":
        inv.delete()
        messages.success(request, "Actif supprimé.")
        return redirect("dashboard")
    return render(request, "portfolio/confirm_suppression.html", {"objet": inv})


# ── ÉTAPE 4 : API JSON ───────────────────────────────────────

def api_actifs(request):
    """
    Retourne la liste de tous les investissements au format JSON.
    Principe d'une API REST : données structurées, lisibles par n'importe quel client.
    """
    investissements = Investissement.objects.select_related("categorie").all()
    data = []
    for inv in investissements:
        data.append({
            "id": inv.id,
            "nom": inv.nom,
            "categorie": inv.categorie.nom,
            "prix_achat": float(inv.prix_achat),
            "quantite": inv.quantite,
            "date_acquisition": inv.date_acquisition.isoformat(),
            "valeur_totale": inv.valeur_totale(),
            "performance_pct": round(inv.performance(), 2),
            "en_hausse": inv.est_en_hausse(),
        })
    return JsonResponse({"portefeuille": data, "valeur_totale": sum(i["valeur_totale"] for i in data)})


# ── ÉTAPE 4 : Export CSV ─────────────────────────────────────

def export_csv(request):
    """
    Génère et télécharge un fichier CSV de tous les actifs.
    Simule un vrai outil de reporting financier.
    """
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="portefeuille.csv"'
    response.write("\ufeff")  # BOM UTF-8 pour Excel

    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Nom", "Catégorie", "Prix Achat", "Quantité", "Date Acquisition", "Valeur Totale", "Performance %"])

    for inv in Investissement.objects.select_related("categorie").all():
        writer.writerow([
            inv.nom,
            inv.categorie.nom,
            inv.prix_achat,
            inv.quantite,
            inv.date_acquisition.strftime("%d/%m/%Y"),
            f"{inv.valeur_totale():.2f}",
            f"{inv.performance():.2f}%",
        ])

    return response
