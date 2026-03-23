from django.urls import path
from . import views

urlpatterns = [
    # Dashboard principal
    path("", views.dashboard, name="dashboard"),

    # CRUD Investissements
    path("ajouter/", views.ajouter_investissement, name="ajouter_investissement"),
    path("modifier/<int:pk>/", views.modifier_investissement, name="modifier_investissement"),
    path("supprimer/<int:pk>/", views.supprimer_investissement, name="supprimer_investissement"),

    # Étape 4 : API & Export
    path("api/actifs/", views.api_actifs, name="api_actifs"),
    path("export/csv/", views.export_csv, name="export_csv"),
]

# Import séparé pour le rapport PDF
from .rapport_pdf import generer_rapport_pdf

urlpatterns += [
    path("export/pdf/", generer_rapport_pdf, name="export_pdf"),
]
