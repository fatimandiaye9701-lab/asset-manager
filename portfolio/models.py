
from django.db import models


class Categorie(models.Model):
    """
    Catégorie d'investissement : Bourse, Crypto, Immobilier, etc.
    """
    nom = models.CharField(max_length=100, unique=True, verbose_name="Catégorie")

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Investissement(models.Model):
    """
    Représente un actif financier détenu dans le portefeuille.
    """
    nom = models.CharField(max_length=200, verbose_name="Nom de l'actif")

    # DecimalField pour la précision financière (évite les erreurs d'arrondi float)
    prix_achat = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Prix d'achat unitaire"
    )
    quantite = models.FloatField(verbose_name="Quantité")
    date_acquisition = models.DateField(verbose_name="Date d'acquisition")

    # Clé étrangère vers Categorie — CASCADE = si la catégorie est supprimée,
    # les investissements liés le sont aussi
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name="investissements",
        verbose_name="Catégorie"
    )

    # Prix actuel du marché (pour calculer la performance)
    prix_marche_actuel = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix marché actuel"
    )

    class Meta:
        verbose_name = "Investissement"
        verbose_name_plural = "Investissements"
        ordering = ["-date_acquisition"]

    def valeur_totale(self):
        """Calcule la valeur totale de cet investissement."""
        return float(self.prix_achat) * self.quantite

    def performance(self):
        """
        Compare le prix d'achat au prix marché actuel.
        Retourne le pourcentage de variation.
        """
        if not self.prix_marche_actuel or self.prix_achat == 0:
            return 0
        return ((float(self.prix_marche_actuel) - float(self.prix_achat)) / float(self.prix_achat)) * 100

    def est_en_hausse(self):
        """Retourne True si la performance dépasse +10%."""
        return self.performance() > 10

    def __str__(self):
        return f"{self.nom} ({self.categorie})"
